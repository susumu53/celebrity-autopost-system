"""
trending_generator.py
トレンド芸能人 + ニュース + Wikipedia(Premium) + DMM(Premium) 記事生成
"""
import sys
import os
import re

# プロジェクトルートをパスに追加
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from news_fetcher import get_trending_celebrity, get_celebrity_news, mark_as_posted
from wiki_fetcher import WikiFetcher
from dmm_fetcher import DMMCelebFetcher
from article_builder import build_article_html, build_article_title

class TrendingGenerator:
    def __init__(self):
        self.wiki_fetcher = WikiFetcher()
        self.dmm_fetcher = DMMCelebFetcher()

    def run(self):
        """トレンド芸能人記事を生成して返す。dict: {title, html, tags, celebrity_name}"""
        print("[trending] 選定中...")
        celebrity_name = get_trending_celebrity()
        if not celebrity_name:
            print("[trending] 名前を取得できませんでした")
            return None

        print(f"[trending] 対象: {celebrity_name}")

        # Wikipediaプロフィール取得
        wiki_profile = self.wiki_fetcher.get_wiki_profile(celebrity_name)
        
        # ニュース取得
        news_list = get_celebrity_news(celebrity_name, max_articles=3)
        print(f"[trending] ニュース取得: {len(news_list)}件")

        # DMM商品取得
        youtube_video_id = None
        dmm_products = self.dmm_fetcher.search_celebrity_products(celebrity_name, max_items=8)
        if not dmm_products:
            youtube_video_id = self.dmm_fetcher.get_youtube_fallback(celebrity_name)

        # 記事タイトル生成
        title = build_article_title(celebrity_name, news_list)
        
        # 記事HTML生成 (Premiumレイアウト)
        html = build_article_html(
            celebrity_name=celebrity_name,
            wiki_profile=wiki_profile,
            news_list=news_list,
            dmm_products=dmm_products,
            youtube_video_id=youtube_video_id,
        )

        # タグ生成
        tags = [celebrity_name, "芸能人", "トレンド", "最新ニュース", "プロフィール"]
        if wiki_profile and wiki_profile.get("occupation"):
            # 職業タグを追加
            occ_list = re.split(r'・|、|,', wiki_profile["occupation"])
            for occ in occ_list:
                clean_occ = occ.strip()
                if clean_occ and len(clean_occ) <= 8:
                    tags.append(clean_occ)

        # 投稿済みとしてマーク
        mark_as_posted(celebrity_name)
        
        return {
            "title": title,
            "html": html,
            "tags": list(dict.fromkeys(tags))[:10],
            "celebrity_name": celebrity_name
        }

def run():
    return TrendingGenerator().run()

if __name__ == "__main__":
    res = run()
    if res:
        print(f"Title: {res['title']}")
