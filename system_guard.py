import json
import os
import subprocess
import sys
import time
from pathlib import Path

import requests
from dotenv import load_dotenv


load_dotenv()

TOKEN_FILE = Path("etsy_token.json")
LOG_FOLDER = Path("system_logs")
LOG_FILE = LOG_FOLDER / "system_guard_log.txt"

REQUIRED_ENV = [
    "OPENAI_API_KEY",
    "ETSY_API_KEY",
    "ETSY_SHARED_SECRET",
    "SHOP_NAME",
    "REDIRECT_URI",
]

REQUIRED_FOLDERS = [
    "etsy_photos_original",
    "etsy_photos_fixed",
    "etsy_photos_styled",
    "manager_logs",
    "system_logs",
]


def log(message):
    LOG_FOLDER.mkdir(parents=True, exist_ok=True)
    text = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {message}"
    print(text)

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(text + "\n")


def run_script(script_name):
    if not Path(script_name).exists():
        log(f"ERROR: файл не найден: {script_name}")
        return False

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

    return result.returncode == 0


def check_env():
    log("Проверка .env...")

    ok = True

    for key in REQUIRED_ENV:
        value = os.getenv(key)

        if not value or not value.strip():
            log(f"ERROR: отсутствует ключ: {key}")
            ok = False
        else:
            log(f"OK: {key}")

    return ok


def ensure_folders():
    log("Проверка папок...")

    for folder in REQUIRED_FOLDERS:
        Path(folder).mkdir(parents=True, exist_ok=True)
        log(f"OK folder: {folder}")


def check_ngrok():
    redirect_uri = os.getenv("REDIRECT_URI", "").strip()

    if not redirect_uri:
        log("ERROR: REDIRECT_URI отсутствует")
        return False

    base_url = redirect_uri.replace("/redirect", "")

    log(f"Проверка ngrok: {base_url}")

    try:
        response = requests.get(base_url, timeout=10)

        log(f"ngrok status: {response.status_code}")

        if response.status_code in [200, 301, 302, 404]:
            log("OK: ngrok отвечает")
            return True

        log("WARNING: ngrok отвечает нестандартно")
        return False

    except Exception as e:
        log(f"ERROR: ngrok недоступен: {e}")
        return False


def check_token_structure():
    if not TOKEN_FILE.exists():
        log("ERROR: etsy_token.json отсутствует")
        return False

    try:
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            token_data = json.load(f)
    except Exception as e:
        log(f"ERROR: не могу прочитать etsy_token.json: {e}")
        return False

    required = ["access_token", "refresh_token"]

    for field in required:
        if field not in token_data or not token_data[field]:
            log(f"ERROR: в токене нет поля: {field}")
            return False

    log("OK: структура etsy_token.json правильная")
    return True


def refresh_token():
    log("Обновляем Etsy token...")

    ok = run_script("refresh_etsy_token.py")

    if ok:
        log("OK: refresh_etsy_token.py выполнен")
    else:
        log("ERROR: refresh_etsy_token.py не выполнен")

    return ok


def start_oauth_reconnect():
    log("Запускаем повторную Etsy OAuth авторизацию...")

    if not Path("etsy_connect.py").exists():
        log("ERROR: etsy_connect.py не найден")
        return False

    try:
        subprocess.Popen(
            [sys.executable, "etsy_connect.py"],
            creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == "nt" else 0,
        )

        log("OK: etsy_connect.py запущен")
        return True

    except Exception as e:
        log(f"ERROR: не удалось запустить etsy_connect.py: {e}")
        return False


def check_etsy_auth():
    log("Проверка Etsy авторизации...")

    if not check_token_structure():
        start_oauth_reconnect()
        return False

    if refresh_token():
        log("OK: Etsy token обновлён")
        return True

    log("WARNING: refresh не прошёл, запускаем OAuth reconnect")
    start_oauth_reconnect()
    return False


def system_guard():
    log("========== SYSTEM GUARD START ==========")

    env_ok = check_env()
    ensure_folders()
    ngrok_ok = check_ngrok()
    etsy_ok = check_etsy_auth()

    all_ok = env_ok and ngrok_ok and etsy_ok

    if all_ok:
        log("SYSTEM STATUS: OK")
    else:
        log("SYSTEM STATUS: ATTENTION REQUIRED")

    log("========== SYSTEM GUARD FINISHED ==========")

    return all_ok


if __name__ == "__main__":
    system_guard()