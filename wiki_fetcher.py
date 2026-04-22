import requests
import re
from typing import Dict, Optional

class WikiFetcher:
    """
    Wikipediaから芸能・著名人の情報を取得するクラス。
    Query APIを使用して、より詳細な情報の取得と頑健な抽出を行う。
    """
    def __init__(self):
        # WikipediaのAPIポリシーに従い、連絡先を含むUser-Agentを設定
        self.headers = {
            "User-Agent": "CelebrityAutoPostBot/1.1 (Affiliate project; contact: your-email@example.com)"
        }
        self.api_url = "https://ja.wikipedia.org/w/api.php"

    def get_wiki_profile(self, name: str) -> Optional[Dict]:
        """
        指定された名前のWikipediaプロフィールを取得する
        """
        params = {
            "action": "query",
            "format": "json",
            "titles": name,
            "prop": "extracts|pageimages|info",
            "explaintext": True,    # プレーンテキストで取得
            "exchars": 1200,        # 抽出する文字数（多めに取得してプロフィール項目を捉える）
            "piprop": "thumbnail",
            "pithumbsize": 500,
            "inprop": "url",
            "redirects": 1         # リダイレクトを自動追跡
        }

        try:
            response = requests.get(self.api_url, params=params, headers=self.headers, timeout=10)
            if response.status_code != 200:
                print(f"[wiki_fetcher] API Error: {response.status_code}")
                return None
            
            data = response.json()
            pages = data.get("query", {}).get("pages", {})
            
            if not pages or "-1" in pages:
                print(f"[wiki_fetcher] Page not found: {name}")
                return None

            page_id = list(pages.keys())[0]
            page_data = pages[page_id]
            title = page_data.get("title", name)
            full_extract = page_data.get("extract", "")
            
            if not full_extract:
                print(f"[wiki_fetcher] Extract is empty for {name}")
                return None

            # プロフィール項目の抽出
            profile = {
                "name": title,
                "summary": self._trim_summary(full_extract),
                "full_extract": full_extract,
                "thumbnail_url": page_data.get("thumbnail", {}).get("source", ""),
                "wiki_url": page_data.get("fullurl", ""),
                "birth_date": self._extract_birth_date(full_extract),
                "hometown": self._extract_hometown(full_extract),
                "blood_type": self._extract_blood_type(full_extract),
                "height": self._extract_height(full_extract),
                "occupation": self._extract_occupation(full_extract)
            }
            return profile

        except Exception as e:
            print(f"[wiki_fetcher] Error fetching {name}: {e}")
            return None

    def _trim_summary(self, text: str, length=300) -> str:
        """文章を適切な長さで切り、文末を整える"""
        if len(text) <= length:
            return text
        trimmed = text[:length]
        # 最後の句点で切る
        last_dot = trimmed.rfind("。")
        if last_dot > length * 0.7:
            return trimmed[:last_dot + 1]
        return trimmed + "..."

    def _extract_birth_date(self, text: str) -> str:
        """
        生年月日を抽出。和暦併記や様々なパターンに対応。
        例: 1986年（昭和61年）12月24日
        """
        # 1. 西暦・元号併記パターン
        match = re.search(r"(\d{4}年\s?[（(].+?[）)]\s?\d{1,2}月\d{1,2}日)", text[:800])
        if match: return match.group(1)
        
        # 2. 単純な西暦パターン
        match = re.search(r"(\d{4}年\d{1,2}月\d{1,2}日)", text[:800])
        if match: return match.group(1)
        
        return "不明"

    def _extract_hometown(self, text: str) -> str:
        """出身地を抽出"""
        # 「出身地は、東京都」や「出身。東京都出身」などの表現を探す
        match = re.search(r"(?:出身地|出身|出生地)[：:\sは、]*([^\s\n（(。、]{2,}(?:都|道|府|県|市|区))", text[:800])
        if match:
            return match.group(1)
        return "不明"

    def _extract_blood_type(self, text: str) -> str:
        """血液型を抽出"""
        match = re.search(r"([ABO]+型)", text[:1000])
        if match:
            return match.group(1)
        return "不明"

    def _extract_height(self, text: str) -> str:
        """身長を抽出"""
        match = re.search(r"(1[3-9]\d(?:\.\d+)?\s?cm)", text[:1000])
        if match:
            return match.group(1)
        return "不明"

    def _extract_occupation(self, text: str) -> str:
        """職業を抽出"""
        occupations = ["俳優", "女優", "歌手", "タレント", "モデル", "声優", "アーティスト"]
        found = []
        for occ in occupations:
            if occ in text[:500]:
                found.append(occ)
        return "・".join(found) if found else "芸能人"

# 後方互換性のための関数
def get_wiki_profile(name: str):
    return WikiFetcher().get_wiki_profile(name)

if __name__ == "__main__":
    # テスト
    f = WikiFetcher()
    p = f.get_wiki_profile("石原さとみ")
    if p:
        print(f"Name: {p['name']}")
        print(f"Birth: {p['birth_date']}")
        print(f"Home: {p['hometown']}")
        print(f"Blood: {p['blood_type']}")
        print(f"Height: {p['height']}")
        print(f"Occ: {p['occupation']}")
        print(f"Summary: {p['summary']}")
