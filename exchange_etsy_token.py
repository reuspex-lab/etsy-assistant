import json
import os
import requests
from dotenv import load_dotenv


load_dotenv()

TOKEN_URL = "https://api.etsy.com/v3/public/oauth/token"

ETSY_API_KEY = os.getenv("ETSY_API_KEY")
REDIRECT_URI = os.getenv("REDIRECT_URI")


with open("etsy_auth_code.json", "r", encoding="utf-8") as f:
    auth_data = json.load(f)

with open("etsy_pkce.json", "r", encoding="utf-8") as f:
    pkce_data = json.load(f)


code = auth_data["authorization_code"]
code_verifier = pkce_data["code_verifier"]


data = {
    "grant_type": "authorization_code",
    "client_id": ETSY_API_KEY,
    "redirect_uri": REDIRECT_URI,
    "code": code,
    "code_verifier": code_verifier,
}


response = requests.post(TOKEN_URL, data=data)

print(response.status_code)
print(response.text)


if response.status_code == 200:
    token_data = response.json()

    with open("etsy_token.json", "w", encoding="utf-8") as f:
        json.dump(token_data, f, ensure_ascii=False, indent=2)

    print("etsy_token.json создан.")
else:
    print("Не удалось создать etsy_token.json")