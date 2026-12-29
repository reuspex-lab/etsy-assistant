import json
import os
import requests
from dotenv import load_dotenv


load_dotenv()

TOKEN_URL = "https://api.etsy.com/v3/public/oauth/token"

ETSY_API_KEY = os.getenv("ETSY_API_KEY")


with open("etsy_token.json", "r", encoding="utf-8") as f:
    token_data = json.load(f)

refresh_token = token_data["refresh_token"]


data = {
    "grant_type": "refresh_token",
    "client_id": ETSY_API_KEY,
    "refresh_token": refresh_token,
}


response = requests.post(TOKEN_URL, data=data)

print(response.status_code)
print(response.text)


if response.status_code == 200:

    new_token_data = response.json()

    with open("etsy_token.json", "w", encoding="utf-8") as f:
        json.dump(new_token_data, f, ensure_ascii=False, indent=2)

    print("Token refreshed successfully")

else:
    print("Refresh failed")