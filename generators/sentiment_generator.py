"""
sentiment_generator.py
ニュース感情分類 (Premium版)
"""
import sys
import os
import feedparser
import re
from datetime import datetime

# プロジェクトルートをパスに追加
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from news_fetcher import _strip_media_suffix, extract_names_from_title
from wiki_fetcher import WikiFetcher
from dmm_fetcher import DMMCelebFetcher
from article_builder import build_article_html

GNEWS_ENTAME_URL = "https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=ja&gl=JP&ceid=JP:ja"

POSITIVE_KEYS = ["結婚", "復帰", "受賞", "主演決定", "デビュー", "感謝", "祝福", "記念", "話題"]
NEGATIVE_KEYS = ["炎上", "謝罪", "離婚", "批判", "失言", "逮捕", "問題", "訴訟", "休止", "降板"]
HOT_KEYS = ["熱愛", "交際", "破局", "不倫", "スキャンダル", "激変", "衝撃"]

class SentimentGenerator:
    def __init__(self):
        self.wiki_fetcher = WikiFetcher()
        self.dmm_fetcher = DMMCelebFetcher()

    def _classify(self, title):
        for kw in NEGATIVE_KEYS:
            if kw in title: return "negative"
        for kw in POSITIVE_KEYS:
            if kw in title: return "positive"
        for kw in HOT_KEYS:
            if kw in title: return "hot"
        return "neutral"

    def run(self):
        today = datetime.now().strftime("%Y年%m月%d日")
        print("[sentiment] Fetching entertainment news...")
        feed = feedparser.parse(GNEWS_ENTAME_URL)
        entries = feed.entries[:60]

        categorized = {"positive": [], "negative": [], "hot": [], "neutral": []}
        celeb_names = {"positive": set(), "negative": set(), "hot": set(), "neutral": set()}

        for entry in entries:
            raw = entry.get("title", "")
            clean = _strip_media_suffix(raw)
            cat = self._classify(clean)
            source = entry.get("source", {})
            src_name = source.get("title", "") if isinstance(source, dict) else ""
            link = entry.get("link", "")
            
            names = extract_names_from_title(clean)
            for n in names: celeb_names[cat].add(n)
            
            categorized[cat].append({"title": clean, "link": link, "source": src_name})

        # DMM商品とプロフィールの取得 (主要カテゴリのみ)
        results = {}
        for cat in ["positive", "hot", "negative"]:
            if not categorized[cat]: continue
            names = list(celeb_names[cat])
            if names:
                name = names[0]
                print(f"[sentiment] Collecting detail for {cat}: {name}")
                profile = self.wiki_fetcher.get_wiki_profile(name)
                products = self.dmm_fetcher.search_celebrity_products(name, max_items=5)
                results[cat] = {"name": name, "profile": profile, "products": products}

        html = self._build_premium_html(categorized, results, today)
        title = f"【{today}】最新芸能ニュース感情分類｜ポジティブ・熱愛・炎上をスピード判定"
        
        tags = ["感情分類", "芸能ニュース", "トレンド", "注目", today]
        return {
            "title": title,
            "html": html,
            "tags": tags,
            "celebrity_name": "芸能ニュース分類"
        }

    def _build_premium_html(self, categorized, results, today):
        intro = f"""
<div style='text-align:center; padding:40px; background:linear-gradient(135deg, #232526 0%, #414345 100%); color:#fff; border-radius:15px; margin-bottom:40px;'>
  <h2 style='margin:0; font-size:200%; color:#f7b733;'>📰 ENTERTAINMENT SENTIMENT</h2>
  <p style='font-size:110%; opacity:0.8; margin:15px 0;'>今日の芸能ニュースを感情別にAI分析（試験運用中）</p>
  <div style='display:inline-block; border-top:1px solid rgba(255,255,255,0.2); padding-top:10px; font-size:0.9em;'>集計日: {today}</div>
</div>
"""
        sections = []
        order = [("positive", "🎉 ハッピー・ポジティブ", "#e0f8e9", "#1a7f37"), 
                 ("hot", "🔥 注目・スキャンダル", "#fff4e0", "#d97706"), 
                 ("negative", "⚠️ ネガティブ・物議", "#ffe0e0", "#c00")]
        
        for cat, label, bg, col in order:
            items = categorized.get(cat, [])
            if not items: continue
            
            news_items_html = "".join([
                f"<li style='margin-bottom:12px;'><a href='{it['link']}' target='_blank' style='color:#333; font-weight:600; text-decoration:none;'>・{it['title']}</a> <span style='font-size:0.8em; color:#999;'>({it['source']})</span></li>"
                for it in items[:6]
            ])
            
            detail_html = ""
            if cat in results:
                d = results[cat]
                detail_html = f"""
<div style='margin-top:25px; border:1px solid #eee; border-radius:10px; padding:20px; background:#fff;'>
  <div style='font-weight:700; color:{col}; margin-bottom:15px;'>🔍 注目人物ピックアップ: {d['name']}</div>
  {build_article_html(d['name'], d['profile'], [], d['products'])}
</div>
"""
            
            sections.append(f"""
<div style='margin-bottom:60px;'>
  <h2 style='background:{bg}; color:{col}; padding:10px 20px; border-radius:8px; border-left:8px solid {col};'>{label}</h2>
  <ul style='list-style:none; padding:10px 0; margin:0;'>{news_items_html}</ul>
  {detail_html}
</div>
""")

        return intro + "".join(sections)

def run():
    return SentimentGenerator().run()

if __name__ == "__main__":
    res = run()
