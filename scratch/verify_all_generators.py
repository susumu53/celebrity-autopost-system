import os
import sys

# プロジェクトルートを追加
PROJECT_ROOT = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

GENERATORS = [
    "birthday_generator",
    "trending_generator",
    "hometown_generator",
    "buzz_ranking_generator",
    "costar_generator",
    "sentiment_generator",
]

def verify_all():
    print("--- Verifying All Generators (Dry Run) ---")
    for gen_name in GENERATORS:
        print(f"\n[Verify] Loading {gen_name}...")
        try:
            mod = __import__(f"generators.{gen_name}", fromlist=["run"])
            run_func = getattr(mod, "run")
            
            # Dry run: execute and see if it generates something or logs errors
            print(f"[Verify] Executing {gen_name}.run()...")
            # 外部通信が発生するため、エラーが出ないことだけを確認
            res = run_func()
            
            if res:
                print(f"[Verify] Success: {gen_name} generated '{res['title']}'")
            else:
                print(f"[Verify] Info: {gen_name} returned None (possibly no trend data)")
        except Exception as e:
            print(f"[Verify] FAILED: {gen_name} raised error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    verify_all()
