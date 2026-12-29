# Etsy Assistant

🔗 **[www.askremai.com](https://www.askremai.com)**

An AI assistant that turns a handful of product photos into a ready-to-publish Etsy listing draft — and can also keep an existing Etsy shop optimized (titles, tags, descriptions, photo quality, SEO) on autopilot. It talks to the Etsy Open API v3 and to OpenAI.

## Friends

This project is open to everyone, completely free. Read the code, fix it, extend it, change it however you like — pull requests and ideas of any kind are welcome. There's a **Discussions** tab in this repository for questions, suggestions, or just to show what you built with it.

Rem (the author) would be genuinely happy if someone took this and adapted it for other marketplaces — Amazon, eBay, Shopify, or anything else — and shared it with other sellers.

## What it does

Point it at a few product photos (and, optionally, a short video) plus a short Word document describing the item, and it will:

- read the photos/video and the product description,
- rank and order the photos for the Etsy gallery,
- write an SEO-friendly title, description, tags and materials list with OpenAI,
- learn the shop's own style from its existing active listings, so new drafts match it,
- create a new **draft** listing directly in the connected Etsy shop via the Etsy API,
- save a Markdown report of everything it decided.

The same codebase also includes a set of tools for managing an *existing* shop: listing health checks, automatic SEO/tag/title optimization, competitor photo analysis, and a scheduler that can run the whole AI cycle by itself.

## Requirements

- Python 3.11+
- An Etsy Open API v3 app (API key + shared secret) — register one at <https://www.etsy.com/developers/>
- An OpenAI API key — <https://platform.openai.com/>

## Setup

1. Clone this repository and install the dependencies:

   ```
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and fill in your own values:

   ```
   ETSY_API_KEY=...
   ETSY_SHARED_SECRET=...
   SHOP_NAME=your-etsy-shop-name
   REDIRECT_URI=http://localhost:8000/redirect
   OPENAI_API_KEY=...
   ```

   `.env` is listed in `.gitignore` — it stays on your machine and is never committed.

3. Authorize the app with your own Etsy shop (one-time OAuth / PKCE flow):

   ```
   python oauth_server.py      # keep this running in its own terminal — it catches the redirect
   python etsy_connect.py      # opens Etsy's consent screen in your browser
   python exchange_etsy_token.py
   ```

   This creates local `etsy_token.json`, `etsy_pkce.json` and `etsy_auth_code.json` files with your access tokens. They're also gitignored — never commit them.

## Creating a new listing draft from photos

1. Put the item's photos (and, optionally, one short video) in your `Downloads` folder.
2. Create a folder named `DRAFT ETSY` next to this project's folder, and put one `.docx` file in it describing the item (name, materials, price, etc.).
3. Run:

   ```
   python create_new_product_from_draft.py
   ```

4. The script creates a draft listing on Etsy and writes `DRAFT ETSY/product_report.md` with everything it decided — photo order, generated title/description/tags, and the listing id and URL.

## Optimizing an existing shop

```
python master_ai_cycle.py
```

runs the full pipeline over your live listings: health check → auto-optimize → SEO/tags → scheduling → shop memory update → AI decisions → execution.

Individual tools can also be run on their own — for example `seo_optimizer.py`, `tag_generator.py`, `photo_ranking_engine.py`, or `listing_health_analyzer.py`.

## License

MIT — see [LICENSE](LICENSE).
