import subprocess
from datetime import datetime

PIPELINE = [
    "listing_health_analyzer.py",
    "auto_optimizer.py",
    "optimization_executor.py",
    "activity_scheduler.py",
    "shop_memory.py",
    "decision_engine.py",
    "ai_executor.py",
    "real_action_runner.py"
]


def run_script(script_name):
    print("=" * 60)
    print(f"START: {script_name}")
    print("=" * 60)

    result = subprocess.run(
        ["python", script_name],
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.stderr:
        print(result.stderr)

    if result.returncode == 0:
        print(f"SUCCESS: {script_name}")
    else:
        print(f"FAILED: {script_name}")


def main():
    print("#" * 60)
    print("MASTER ETSY AI CYCLE")
    print(datetime.now())
    print("#" * 60)

    for script in PIPELINE:
        run_script(script)

    print("\nAI SHOP CYCLE COMPLETE")


if __name__ == "__main__":
    main()