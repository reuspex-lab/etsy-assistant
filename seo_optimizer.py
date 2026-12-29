import csv


CSV_FILE = "etsy_listings.csv"


def improve_title(title):

    words_to_add = [
        "Handmade",
        "Ceramic",
        "Japanese",
        "Tea Ceremony",
        "Matcha Bowl",
    ]

    new_title = title

    for word in words_to_add:

        if word.lower() not in new_title.lower():
            new_title += f" {word}"

    return new_title[:140]


def main():

    print("\nSEO TITLE OPTIMIZER\n")

    with open(
        CSV_FILE,
        "r",
        encoding="utf-8-sig"
    ) as csvfile:

        reader = csv.DictReader(csvfile)

        for i, item in enumerate(reader, start=1):

            old_title = item.get("title", "")

            new_title = improve_title(old_title)

            print("=" * 70)

            print(f"\n{i}. OLD TITLE:\n")
            print(old_title)

            print(f"\nNEW SEO TITLE:\n")
            print(new_title)

    print("\nDONE")


if __name__ == "__main__":
    main()