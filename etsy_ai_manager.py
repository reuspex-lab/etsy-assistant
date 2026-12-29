import subprocess
import sys
from datetime import datetime
from pathlib import Path


LOG_FOLDER = Path("manager_logs")
LOG_FOLDER.mkdir(exist_ok=True)

LOG_FILE = LOG_FOLDER / "etsy_ai_manager_log.txt"


PIPELINE_STEPS = [
    {
        "name": "Download Etsy photos",
        "command": "download_etsy_photos.py",
    },
    {
        "name": "Analyze listings",
        "command": "analyze_listings.py",
    },
    {
        "name": "Generate AI photo fix plan",
        "command": "ai_photo_fix_plan.py",
    },
    {
        "name": "PhotoRoom background cleanup",
        "command": "photoroom_service.py",
    },
    {
        "name": "Create unified Etsy photo style",
        "command": "etsy_photo_styler.py",
    },
    {
        "name": "Rank product photos",
        "command": "photo_ranking_engine.py",
    },
    {
        "name": "Build gallery order",
        "command": "photo_ranking_reports/gallery_ordering_engine.py",
    },
]


def log(message: str):
    time_text = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{time_text}] {message}"
    print(line)

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def run_step(step: dict):
    name = step["name"]
    command = step["command"]

    if not Path(command).exists():
        log(f"SKIP: файл не найден: {command}")
        return

    log(f"START: {name}")

    result = subprocess.run(
        [sys.executable, command],
        text=True,
        capture_output=True,
    )

    if result.stdout:
        log(result.stdout)

    if result.stderr:
        log("ERROR OUTPUT:")
        log(result.stderr)

    if result.returncode == 0:
        log(f"DONE: {name}")
    else:
        log(f"FAILED: {name}")


def main():
    log("=== ETSY AI MANAGER START ===")

    for step in PIPELINE_STEPS:
        run_step(step)

    log("=== ETSY AI MANAGER FINISHED ===")


if __name__ == "__main__":
    main()