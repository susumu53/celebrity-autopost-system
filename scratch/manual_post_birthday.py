import os
import sys
from datetime import datetime

# プロジェクトルートを追加
PROJECT_ROOT = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from generators.birthday_generator import BirthdayGenerator
from seesaa_poster import SeesaaCelebPoster

def manual_post():
    print("--- Manual Birthday Post Started ---")
    gen = BirthdayGenerator()
    article = gen.run()
    
    if not article:
        print("Failed: No article generated.")
        return

    print(f"Generated Title: {article['title']}")
    
    poster = SeesaaCelebPoster()
    post_id = poster.post_article(
        title=article["title"],
        html=article["html"],
        tags=article.get("tags", [])
    )
    
    if post_id:
        print(f"Success! Posted to Seesaa. Post ID: {post_id}")
    else:
        print("Failed: Could not post to Seesaa.")

if __name__ == "__main__":
    # UTF-8 出力強制
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf_8"):
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    manual_post()
