import subprocess
import sys
from datetime import datetime
from pathlib import Path


LOG_FOLDER = Path("system_logs")
LOG_FILE = LOG_FOLDER / "main_controller_log.txt"


def log(message):
    LOG_FOLDER.mkdir(parents=True, exist_ok=True)

    text = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}"
    print(text)

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(text + "\n")


def run_script(script_name):
    log(f"RUN: {script_name}")

    result = subprocess.run(
        [sys.executable, script_name],
        text=True,
        capture_output=True,
    )

    if result.stdout:
        log(result.stdout)

    if result.stderr:
        log(result.stderr)

    if result.returncode == 0:
        log(f"SUCCESS: {script_name}")
        return True

    log(f"FAILED: {script_name}")
    return False


def main():
    log("========== MAIN CONTROLLER START ==========")

    guard_ok = run_script("system_guard.py")

    if not guard_ok:
        log("STOP: system_guard failed")
        log("========== MAIN CONTROLLER FINISHED ==========")
        return

    log("SYSTEM OK: starting AI cycle")

    cycle_ok = run_script("master_ai_cycle.py")

    if cycle_ok:
        log("AI CYCLE COMPLETED")
    else:
        log("AI CYCLE FAILED")

    log("========== MAIN CONTROLLER FINISHED ==========")


if __name__ == "__main__":
    main()