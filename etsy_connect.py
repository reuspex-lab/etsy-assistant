import os
import base64
import hashlib
import secrets
import urllib.parse
import webbrowser
import json
from dotenv import load_dotenv


load_dotenv()

ETSY_API_KEY = os.getenv("ETSY_API_KEY")
REDIRECT_URI = os.getenv("REDIRECT_URI")

SCOPES = [
    "listings_r",
    "listings_w",
    "shops_r",
    "shops_w",
]


def create_code_verifier():
    return secrets.token_urlsafe(64)


def create_code_challenge(verifier):
    digest = hashlib.sha256(verifier.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(digest).decode("utf-8").replace("=", "")


def main():
    code_verifier = create_code_verifier()
    code_challenge = create_code_challenge(code_verifier)

    with open("etsy_pkce.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "code_verifier": code_verifier,
                "code_challenge": code_challenge,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    params = {
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "scope": " ".join(SCOPES),
        "client_id": ETSY_API_KEY,
        "state": secrets.token_urlsafe(24),
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
    }

    url = "https://www.etsy.com/oauth/connect?" + urllib.parse.urlencode(params)

    print("OPEN THIS URL:")
    print(url)
    print()
    print("PKCE сохранён в etsy_pkce.json")
    print("После успешного ETSY AUTH SUCCESS запускай:")
    print("py exchange_etsy_token.py")

    webbrowser.open(url)


if __name__ == "__main__":
    main()