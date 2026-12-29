import csv


def save_to_csv(listings, file_name="etsy_listings.csv"):

    with open(file_name, "w", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        writer.writerow([
            "product",
            "style",
            "title",
            "tags",
            "description"
        ])

        for listing in listings:
            writer.writerow([
                listing["product"],
                listing["style"],
                listing["title"],
                ", ".join(listing["tags"]),
                listing["description"]
            ])

    print("CSV SAVED:", file_name)