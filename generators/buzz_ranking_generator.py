"""
buzz_ranking_generator.py
芸能界バズりスコアランキング (Premium版)
"""
import sys
import os
import re
import feedparser
from datetime import datetime

# プロジェクトルートをパスに追加
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from news_fetcher import extract_names_from_title, _strip_media_suffix
from wiki_fetcher import WikiFetcher
from dmm_fetcher import DMMCelebFetcher
from article_builder import build_article_html, get_article_styles

GNEWS_ENTAME_URL = "https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=ja&gl=JP&ceid=JP:ja"

HOT_KEYWORDS = {
    "熱愛": 25, "交際": 20, "結婚": 20, "離婚": 20,
    "炎上": 25, "謝罪": 20, "批判": 15, "問題": 10,
    "主演": 15, "出演決定": 15, "受賞": 15, "デビュー": 15,
    "引退": 20, "復帰": 18, "妊娠": 22, "破局": 18,
}

class BuzzRankingGenerator:
    def __init__(self):
        self.wiki_fetcher = WikiFetcher()
        self.dmm_fetcher = DMMCelebFetcher()

    def _calc_buzz_score(self, name, titles):
        score = 0
        sources = set()
        for title, source in titles:
            if name in title:
                score += 10
                for kw, pts in HOT_KEYWORDS.items():
                    if kw in title:
                        score += pts
                if source:
                    sources.add(source)
        score += (len(sources) - 1) * 8
        return score, list(sources)

    def run(self):
        print("[buzz] Analyzing news feed...")
        feed = feedparser.parse(GNEWS_ENTAME_URL)
        all_titles = []
        candidate_counts = {}

        for entry in feed.entries[:80]:
            raw = entry.get("title", "")
            src = entry.get("source", {})
            source = src.get("title", "") if isinstance(src, dict) else ""
            clean = _strip_media_suffix(raw)
            all_titles.append((clean, source))
            
            names = extract_names_from_title(clean)
            for name in names:
                candidate_counts[name] = candidate_counts.get(name, 0) + 1

        ranked = []
        for name in candidate_counts:
            score, sources = self._calc_buzz_score(name, all_titles)
            if score > 0:
                ranked.append({"name": name, "score": score, "sources": sources})

        ranked.sort(key=lambda x: x["score"], reverse=True)
        top5 = ranked[:5]

        if not top5:
            print("[buzz] No data to rank")
            return None

        # 詳細データ収集
        results = []
        for i, item in enumerate(top5):
            name = item["name"]
            print(f"[buzz] Collecting Rank {i+1}: {name}")
            profile = self.wiki_fetcher.get_wiki_profile(name)
            products = self.dmm_fetcher.search_celebrity_products(name, max_items=5)
            results.append({
                "rank": i + 1,
                "name": name,
                "score": item["score"],
                "sources": item["sources"],
                "profile": profile,
                "products": products
            })

        today = datetime.now().strftime("%Y年%m月%d日")
        title = f"【{today}】芸能務バズりスコアランキングTOP5｜今最も話題の有名人を徹底調査"
        
        html = self._build_ranking_html(results, today)
        
        tags = ["バズりランキング", "芸能ニュース", "トレンド", "注目", today]
        for r in results[:3]:
            tags.append(r["name"])

        return {
            "title": title,
            "html": html,
            "tags": list(dict.fromkeys(tags))[:10],
            "celebrity_name": results[0]["name"]
        }

    def _build_ranking_html(self, results, today):
        # プレミアムスタイルのためのCSS注入
        intro = f"<div style='text-align:center; padding:25px; background:linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); color:#fff; border-radius:10px; margin-bottom:25px; box-shadow:0 4px 10px rgba(0,0,0,0.2);'><h2 style='margin:0; font-size:150%; color:#00d2ff; letter-spacing:1px;'>🔥 BUZZ SCORE RANKING 🔥</h2><p style='font-size:95%; opacity:0.8; margin:8px 0;'>Google News エンタメセクションから算出</p><div style='display:inline-block; border-top:1px solid rgba(255,255,255,0.2); padding-top:6px; font-size:0.8em;'>集計日: {today}</div></div>"
        parts = [get_article_styles()]
        medals = {1: "🥇", 2: "🥈", 3: "🥉", 4: "4位", 5: "5位"}
        
        for r in results:
            rank_label = medals.get(r["rank"], f"{r['rank']}位")
            rank_header = f"<div style='margin:40px 0 15px 0; display:flex; align-items:center; gap:12px;'><span style='font-size:2em;'>{rank_label}</span><div style='flex:1;'><div style='height:6px; background:#eee; border-radius:3px; overflow:hidden;'><div style='width:{min(100, r['score'])}%; height:100%; background:linear-gradient(to right, #00d2ff, #3a7bd5);'></div></div><div style='font-size:0.85em; color:#ff6b35; font-weight:700; margin-top:4px;'>Score: {r['score']}pt</div></div></div>"
            # 1人ずつの詳細HTML（article_builderを使用、スタイルは除外）
            profile_html = build_article_html(r["name"], r["profile"], [], r["products"], include_styles=False)
            parts.append(rank_header + profile_html)
        
        method_note = f"<div style='background:#f8f9fa; padding:15px; border-radius:8px; margin-top:30px; font-size:0.8em; color:#666; border-left:5px solid #00d2ff;'><strong>スコア算出：</strong>ニュース露出数、注目キーワード（結婚・出演等）、複数媒体での報道状況に基づき独自計算</div>"
        return intro + "".join(parts) + method_note

def run():
    return BuzzRankingGenerator().run()

if __name__ == "__main__":
    res = run()
    if res:
        print(f"Title: {res['title']}")
