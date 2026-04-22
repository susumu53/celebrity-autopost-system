"""
costar_generator.py
共演者・関係性ネットワーク分析 (Premium版)
"""
import sys
import os
import feedparser
import requests
import urllib.parse
import re
from datetime import datetime

# プロジェクトルートをパスに追加
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from news_fetcher import get_trending_celebrity, extract_names_from_title, _strip_media_suffix
from wiki_fetcher import WikiFetcher
from dmm_fetcher import DMMCelebFetcher
from article_builder import build_article_html

GNEWS_SEARCH_URL = "https://news.google.com/rss/search?q={query}&hl=ja&gl=JP&ceid=JP:ja"

class CostarGenerator:
    def __init__(self):
        self.wiki_fetcher = WikiFetcher()
        self.dmm_fetcher = DMMCelebFetcher()

    def get_costars(self, celebrity_name, max_costars=3):
        """ニュース検索から、一緒によくニュースになる芸能人を抽出"""
        query = f'"{celebrity_name}"'
        url = GNEWS_SEARCH_URL.format(query=urllib.parse.quote(query))
        costar_counts = {}
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:50]:
                title = _strip_media_suffix(entry.get("title", ""))
                if celebrity_name not in title: continue
                names = extract_names_from_title(title)
                for name in names:
                    if name != celebrity_name:
                        costar_counts[name] = costar_counts.get(name, 0) + 1
            sorted_costars = sorted(costar_counts.items(), key=lambda x: x[1], reverse=True)
            return [name for name, count in sorted_costars][:max_costars]
        except Exception as e:
            print(f"[costar] News search error: {e}")
            return []

    def run(self):
        print("[costar] Identifying target...")
        main_celeb = get_trending_celebrity()
        if not main_celeb:
            print("[costar] Target not found")
            return None
        
        print(f"[costar] Target: {main_celeb}")
        costar_names = self.get_costars(main_celeb, max_costars=3)
        
        if not costar_names:
            print("[costar] No costars found")
            return None
        
        print(f"[costar] Costars: {costar_names}")
        
        # メイン芸能人のプロフ
        main_profile = self.wiki_fetcher.get_wiki_profile(main_celeb)
        main_products = self.dmm_fetcher.search_celebrity_products(main_celeb, max_items=5)
        
        # 共演者たちのデータ収集
        costars_data = []
        for name in costar_names:
            profile = self.wiki_fetcher.get_wiki_profile(name)
            products = self.dmm_fetcher.search_celebrity_products(name, max_items=5)
            costars_data.append({
                "name": name,
                "profile": profile,
                "products": products
            })
            
        today_str = datetime.now().strftime("%Y年%m月%d日")
        title = f"【豪華共演】{main_celeb}と話題の共演者は誰？人物相関図と関連作品まとめ｜{today_str}"
        
        html = self._build_combined_html(main_celeb, main_profile, main_products, costars_data, today_str)
        
        tags = [main_celeb, "共演", "相関図", "エンタメ", today_str] + costar_names
        return {
            "title": title,
            "html": html,
            "tags": list(dict.fromkeys(tags))[:10],
            "celebrity_name": main_celeb
        }

    def _build_combined_html(self, main_celeb, main_profile, main_products, costars_data, today_str):
        intro = f"""
<div style='text-align:center; padding:40px; background:linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); color:#fff; border-radius:15px; margin-bottom:40px;'>
  <h2 style='margin:0; font-size:180%; color:#fff;'>🔗 芸能界つながり・共演者まとめ</h2>
  <p style='font-size:110%; opacity:0.8; margin:15px 0;'>ニュースから紐解く、今話題の人物相関図</p>
  <div style='display:inline-block; border-top:1px solid rgba(255,255,255,0.3); padding-top:10px; font-size:0.9em;'>更新日: {today_str}</div>
</div>

<div style='text-align:center; margin-bottom:50px;'>
  <div style='font-size:1.4em; font-weight:700; color:#1e3c72; margin-bottom:15px;'>👑 今日の注目ターゲット</div>
  {build_article_html(main_celeb, main_profile, [], main_products)}
</div>

<div style='text-align:center; margin:60px 0; font-size:2em; color:#ddd;'>▼ ニュースで話題の共演劇・関係者 ▼</div>
"""
        parts = []
        for d in costars_data:
            parts.append(build_article_html(d['name'], d['profile'], [], d['products']))
        
        divider = "<div style='margin:60px 0; border-top:2px double #eee;'></div>"
        return intro + divider.join(parts)

def run():
    return CostarGenerator().run()

if __name__ == "__main__":
    res = run()
