import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

ETSY_API_KEY = os.getenv("ETSY_API_KEY", "").strip()
ETSY_SHARED_SECRET = os.getenv("ETSY_SHARED_SECRET", "").strip()

TOKEN_FILE = "etsy_token.json"

with open(TOKEN_FILE, "r", encoding="utf-8") as f:
    token_data = json.load(f)

ACCESS_TOKEN = token_data["access_token"]

headers = {
    "x-api-key": f"{ETSY_API_KEY}:{ETSY_SHARED_SECRET}",
    "Authorization": f"Bearer {ACCESS_TOKEN}",
}

url = "https://api.etsy.com/v3/application/users/me"

response = requests.get(url, headers=headers)

print("STATUS:", response.status_code)
print(response.text)