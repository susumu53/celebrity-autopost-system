import requests
from datetime import datetime

WIKI_HEADERS = {"User-Agent": "celebrity-autopost-bot/1.0"}
CELEB_OCCUPATIONS = [
    "俳優", "女優", "歌手", "タレント", "アイドル", "モデル", "声優",
    "お笑い芸人", "映画監督", "脚本家", "ミュージシャン", "アーティスト",
    "司会者", "グラビア", "漫才師", "コメディアン",
]

def _is_celebrity(text):
    for occ in CELEB_OCCUPATIONS:
        if occ in text:
            return True
    return False

def test():
    month = 4
    day = 21
    url = f"https://ja.wikipedia.org/api/rest_v1/feed/onthisday/births/{month:02d}/{day:02d}"
    r = requests.get(url, headers=WIKI_HEADERS, timeout=10)
    print(f"Status: {r.status_code}")
    if r.status_code == 200:
        data = r.json()
        births = data.get("births", [])
        print(f"Total births: {len(births)}")
        for item in births:
            text = item.get("text", "")
            pages = item.get("pages", [])
            extract = pages[0].get("extract", "") if pages else ""
            full_text = text + " " + extract
            
            if _is_celebrity(full_text):
                print(f"MATCH: {text}")
            else:
                # print(f"SKIP: {text[:50]}...")
                pass

if __name__ == "__main__":
    test()
