import subprocess
from datetime import datetime

PIPELINE = [
    "openai_image_service.py",
    "photo_ranking_engine.py",
    "etsy_upload_gallery.py",
    "activity_scheduler.py",
    "shop_memory.py"
]

def run_script(script_name):
    print("\n" + "=" * 60)
    print(f"START: {script_name}")
    print("=" * 60)

    result = subprocess.run(
        ["py", script_name],
        text=True
    )

    if result.returncode == 0:
        print(f"SUCCESS: {script_name}")
    else:
        print(f"FAILED: {script_name}")

def main():
    print("=" * 60)
    print("ETSY AI PRODUCTION MANAGER")
    print(datetime.now())
    print("=" * 60)

    for script in PIPELINE:
        run_script(script)

    print("\nPIPELINE FINISHED")

if __name__ == "__main__":
    main()