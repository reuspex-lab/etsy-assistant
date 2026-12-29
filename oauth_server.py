from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import json


class OAuthHandler(BaseHTTPRequestHandler):

    def do_GET(self):

        parsed = urlparse(self.path)

        if parsed.path == "/redirect":

            query = parse_qs(parsed.query)

            code = query.get("code", [""])[0]

            data = {
                "authorization_code": code
            }

            with open("etsy_auth_code.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)

            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()

            self.wfile.write(
                b"<h1>ETSY AUTH SUCCESS</h1><p>You can close this window.</p>"
            )

            print("\nSUCCESS: Etsy authorization code received")

        else:
            self.send_response(404)
            self.end_headers()


def run_server():

    server = HTTPServer(("localhost", 8000), OAuthHandler)

    print("OAuth server running on localhost:8000")

    server.serve_forever()


if __name__ == "__main__":
    run_server()