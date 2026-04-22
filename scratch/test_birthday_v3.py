import sys
import os
# プロジェクトルートをパスに追加
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from generators.birthday_generator import run

def test():
    print("--- Starting Birthday Generator Test ---")
    result = run()
    if result:
        print(f"Title: {result['title']}")
        print(f"Tags: {result['tags']}")
        print(f"Celebrity: {result['celebrity_name']}")
        
        # HTMLをファイルに保存して確認
        with open("scratch/test_birthday_output.html", "w", encoding="utf-8") as f:
            f.write(result['html'])
        print("Success! Generated HTML saved to scratch/test_birthday_output.html")
    else:
        print("Failed: No article generated.")

if __name__ == "__main__":
    test()
