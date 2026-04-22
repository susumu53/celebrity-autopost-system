import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime
import os
import sys

# プロジェクトのルートディレクトリをパスに追加
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from wiki_fetcher import WikiFetcher
from dmm_fetcher import DMMCelebFetcher
from article_builder import build_article_html

class BirthdayGenerator:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36"
        }
        self.wiki_fetcher = WikiFetcher()
        self.dmm_fetcher = DMMCelebFetcher()

    def get_celeb_names_from_wiki(self, month: int, day: int) -> list:
        """Wikipediaの日付ページから誕生日の人物を抽出する"""
        url = f"https://ja.wikipedia.org/wiki/{month}月{day}日"
        try:
            r = requests.get(url, headers=self.headers, timeout=10)
            r.encoding = 'utf-8'
            if r.status_code != 200: return []
            
            soup = BeautifulSoup(r.text, 'html.parser')
            
            names = []
            #liタグをすべてチェック
            for li in soup.find_all('li'):
                text = li.get_text().strip()
                # 形式: "1982年 - 安田美沙子" または "1982年 - [[安田美沙子]]" 
                # 或いは単に "1982年 安田美沙子"
                # 年号が含まれている行を探す
                if re.search(r"\d{3,4}年", text):
                    # その行にある最初のリンクを名前候補とする
                    lnk = li.find('a')
                    if lnk and 'href' in lnk.attrs and '/wiki/' in lnk['href']:
                        t = lnk.get('title', '')
                        # 年や日そのもののページは除外
                        if t and not re.search(r'年|日|Category|一覧|編集|ウィキ', t):
                            names.append(t)
            
            unique_names = list(dict.fromkeys(names))
            print(f"[birthday] Found {len(unique_names)} candidates")
            return unique_names
        except Exception as e:
            print(f"[birthday] Error: {e}")
            return []

    def run(self):
        now = datetime.now()
        month, day = now.month, now.day
        
        print(f"[birthday] Checking {month}/{day}...")
        names = self.get_celeb_names_from_wiki(month, day)
        
        celebs_data = []
        # 人気がありそうな人を優先してチェック
        count = 0
        for name in names:
            count += 1
            if count > 50: break # 防止用
            
            profile = self.wiki_fetcher.get_wiki_profile(name)
            if profile:
                # 本人の誕生日が今日か確認（命日や他人のページへのリンクを除外）
                b = profile.get('birth_date', '')
                if f"{month}月{day}日" in b or f"{month}/{day}" in b:
                    content = (profile.get('occupation', '') + profile.get('full_extract', '')).lower()
                    if any(kw in content for kw in ["俳優", "女優", "特撮", "芸人", "アイドル", "タレント", "モデル", "声優", "歌手", "出演", "グラビア"]):
                        products = self.dmm_fetcher.search_celebrity_products(name, max_items=8)
                        if products:
                            print(f"[birthday] Selected: {name}")
                            celebs_data.append({"profile": profile, "products": products})
            
            if len(celebs_data) >= 3:
                break

        if not celebs_data:
            print("[birthday] No qualified celebs found.")
            return None

        # 投稿用データ
        main_n = celebs_data[0]['profile']['name']
        title = f"【本日誕生日】{main_n}さん他、4月21日生まれの芸能人まとめ｜出演作品・TV・SNS"
        html = self._build_combined_html(celebs_data, month, day)
        
        return {
            "title": title,
            "html": html,
            "tags": ["誕生日", "芸能人", f"{month}月{day}日", "おめでとう"],
            "celebrity_name": main_n
        }

    def _build_combined_html(self, celebs_data, month, day):
        parts = [build_article_html(d['profile']['name'], d['profile'], [], d['products']) for d in celebs_data]
        intro = f"""
<div style='text-align:center; padding:30px; background:#fff5f5; border-radius:15px; margin-bottom:40px; border:2px solid #ffccd5;'>
  <h2 style='color:#ff4d6d; margin:0; font-size:200%;'>🎂 HAPPY BIRTHDAY ({month}/{day})</h2>
  <p style='font-size:110%; color:#555;'>今日お誕生日を迎えた芸能人・有名人の皆さんの活躍をまとめてご紹介します！</p>
</div>
"""
        return intro + "<div style='margin:60px 0; border-top:1px dashed #ffccd5;'></div>".join(parts)

def run():
    return BirthdayGenerator().run()
