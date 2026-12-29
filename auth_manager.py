import json
import os
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()

TOKEN_FILE = Path("etsy_token.json")


def check_env():
    required = [
        "ETSY_API_KEY",
        "ETSY_SHARED_SECRET",
        "SHOP_NAME",
        "REDIRECT_URI",
    ]

    missing = []

    for key in required:
        value = os.getenv(key)

        if not value or not value.strip():
            missing.append(key)

    if missing:
        print("Отсутствуют ENV переменные:")
        for item in missing:
            print("-", item)

        return False

    print("ENV проверка пройдена.")
    return True


def check_token_file():
    if not TOKEN_FILE.exists():
        print("Файл etsy_token.json отсутствует.")
        return False

    try:
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            token_data = json.load(f)

    except Exception as e:
        print(f"Ошибка чтения токена: {e}")
        return False

    required_fields = [
        "access_token",
        "refresh_token",
    ]

    missing = []

    for field in required_fields:
        if field not in token_data:
            missing.append(field)

    if missing:
        print("В токене отсутствуют поля:")
        for field in missing:
            print("-", field)

        return False

    print("Токен Etsy валиден.")
    return True


def main():
    print("=== AUTH MANAGER ===")

    env_ok = check_env()
    token_ok = check_token_file()

    print()

    if env_ok and token_ok:
        print("Авторизация Etsy готова.")
    else:
        print("Требуется повторная авторизация Etsy.")


if __name__ == "__main__":
    main()