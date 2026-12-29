import csv


CSV_FILE = "etsy_listings.csv"


BASE_TAGS = [
    "ceramic bowl",
    "matcha bowl",
    "tea ceremony",
    "japanese pottery",
    "handmade ceramics",
    "wabi sabi",
    "ceramic art",
    "pottery bowl",
    "artisan ceramics",
    "ceramic gift",
]


def generate_tags(title):

    title_words = title.lower().split()

    tags = []

    for tag in BASE_TAGS:

        matched = False

        for word in title_words:

            if word in tag:
                matched = True

        if matched:
            tags.append(tag)

    if len(tags) < 10:

        for tag in BASE_TAGS:

            if tag not in tags:
                tags.append(tag)

            if len(tags) >= 10:
                break

    return tags[:13]


def main():

    print("\nTAG GENERATOR\n")

    with open(
        CSV_FILE,
        "r",
        encoding="utf-8-sig"
    ) as csvfile:

        reader = csv.DictReader(csvfile)

        for i, item in enumerate(reader, start=1):

            title = item.get("title", "")

            tags = generate_tags(title)

            print("=" * 70)

            print(f"\n{i}. {title}\n")

            print("SUGGESTED TAGS:\n")

            for tag in tags:
                print(f"- {tag}")

    print("\nDONE")


if __name__ == "__main__":
    main()