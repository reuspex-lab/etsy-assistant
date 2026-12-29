from etsy_brain import build_listing
from csv_exporter import save_to_csv


def generate_listing(product_name):

    listing = build_listing(product_name)

    print("===================================")
    print("PRODUCT:", product_name)
    print("STYLE:", listing["style"])
    print("TITLE:", listing["title"])

    print("TAGS:")
    for tag in listing["tags"]:
        print("-", tag)

    print("DESCRIPTION:")
    print(listing["description"])
    print("===================================")

    return {
        "product": product_name,
        "style": listing["style"],
        "title": listing["title"],
        "tags": ", ".join(listing["tags"]),
        "description": listing["description"]
    }


listing = generate_listing("Ceramic Tea Bowl")

save_to_csv([listing])

print("DONE")