"""
hometown_generator.py
都道府県別・芸能人出身地まとめ (Premium版)
"""
import sys
import os
import requests
import re
from datetime import datetime

# プロジェクトルートをパスに追加
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from wiki_fetcher import WikiFetcher
from dmm_fetcher import DMMCelebFetcher
from article_builder import build_article_html

PREFECTURES = [
    "北海道", "青森県", "岩手県", "宮城県", "秋田県", "山形県", "福島県",
    "茨城県", "栃木県", "群馬県", "埼玉県", "千葉県", "東京都", "神奈川県",
    "新潟県", "富山県", "石川県", "福井県", "山梨県", "長野県",
    "岐阜県", "静岡県", "愛知県", "三重県",
    "滋賀県", "京都府", "大阪府", "兵庫県", "奈良県", "和歌山県",
    "鳥取県", "島根県", "岡山県", "広島県", "山口県",
    "徳島県", "香川県", "愛媛県", "高知県",
    "福岡県", "佐賀県", "長崎県", "熊本県", "大分県", "宮崎県", "鹿児島県", "沖縄県",
]

class HometownGenerator:
    def __init__(self):
        self.wiki_fetcher = WikiFetcher()
        self.dmm_fetcher = DMMCelebFetcher()

    def get_today_prefecture(self):
        """今日の日付から都道府県を決定（47日ローテ）"""
        day_of_year = datetime.now().timetuple().tm_yday
        return PREFECTURES[(day_of_year - 1) % len(PREFECTURES)]

    def run(self):
        """出身地別まとめ記事を生成"""
        prefecture = self.get_today_prefecture()
        print(f"[hometown] Target: {prefecture}")
        
        # 検索キーワード
        search_query = f"{prefecture}出身 芸能人"
        
        # Wikipedia検索で出身芸能人をリストアップ
        celebrity_names = self._search_wiki_celebs(prefecture)
        
        if not celebrity_names:
            print("[hometown] No celebrities found")
            return None

        celebs_data = []
        for name in celebrity_names:
            print(f"[hometown] Checking: {name}")
            profile = self.wiki_fetcher.get_wiki_profile(name)
            if profile:
                # 本当にその都道府県出身かチェック
                full_text = (profile.get('summary', '') + profile.get('full_extract', '')).lower()
                if prefecture in full_text:
                    products = self.dmm_fetcher.search_celebrity_products(name, max_items=5)
                    if products:
                        print(f"[hometown] Selected: {name}")
                        celebs_data.append({"profile": profile, "products": products})
            
            if len(celebs_data) >= 4: # 最大4人
                break

        if not celebs_data:
            print("[hometown] No qualified celebrities found")
            return None

        title = f"【{prefecture}出身の芸能人特集】郷土のスター！人気有名人・出演作品まとめ"
        
        # HTML構築
        html = self._build_combined_html(celebs_data, prefecture)
        
        tags = [prefecture, "出身", "芸能人", "プロフィール", "ふるさと"]
        for d in celebs_data:
            tags.append(d['profile']['name'])

        return {
            "title": title,
            "html": html,
            "tags": list(dict.fromkeys(tags))[:10],
            "celebrity_name": celebs_data[0]['profile']['name']
        }

    def _search_wiki_celebs(self, prefecture):
        """Wikipedia APIで出身の芸能人を検索して名前を返す"""
        url = "https://ja.wikipedia.org/w/api.php"
        names = []
        # 人気のある職業で検索
        for occ in ["俳優", "女優", "タレント", "アイドル"]:
            params = {
                "action": "query",
                "list": "search",
                "srsearch": f"{prefecture}出身 {occ}",
                "srlimit": 10,
                "format": "json"
            }
            try:
                r = requests.get(url, params=params, timeout=10)
                data = r.json()
                for res in data.get("query", {}).get("search", []):
                    name = res.get("title", "")
                    if name and not re.search(r'一覧|Category|年|日', name):
                        names.append(name)
            except:
                pass
            if len(names) > 20: break
        return list(dict.fromkeys(names))

    def _build_combined_html(self, celebs_data, prefecture):
        intro = f"""
<div style='text-align:center; padding:30px; background:linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%); border-radius:15px; margin-bottom:40px; border:1px solid #90caf9;'>
  <h2 style='color:#1565c0; margin:0; font-size:180%;'>🗾 {prefecture} 出身の有名人特集</h2>
  <p style='font-size:110%; color:#555;'>地元が誇る！現在活躍中の人気芸能人をピックアップしてご紹介します！</p>
</div>
"""
        parts = []
        for d in celebs_data:
            parts.append(build_article_html(d['profile']['name'], d['profile'], [], d['products']))
        
        divider = "<div style='margin:60px 0; border-top:1px dashed #90caf9;'></div>"
        return intro + divider.join(parts)

def run():
    return HometownGenerator().run()

if __name__ == "__main__":
    res = run()
    if res:
        print(f"Title: {res['title']}")
