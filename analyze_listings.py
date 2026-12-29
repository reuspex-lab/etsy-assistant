import csv


CSV_FILE = "etsy_listings.csv"


def analyze_listing(item):

    problems = []

    title = item.get("title", "")
    tags = item.get("tags", "")
    views = item.get("views", "0")

    if len(title) < 40:
        problems.append("SHORT TITLE")

    tag_count = len(
        [t for t in tags.split(",") if t.strip()]
    )

    if tag_count < 10:
        problems.append("FEW TAGS")

    try:
        views_int = int(views)
    except:
        views_int = 0

    if views_int < 50:
        problems.append("LOW VIEWS")

    return problems


def main():

    print("\nANALYZING LISTINGS...\n")

    with open(
        CSV_FILE,
        "r",
        encoding="utf-8-sig"
    ) as csvfile:

        reader = csv.DictReader(csvfile)

        for i, item in enumerate(reader, start=1):

            title = item.get("title", "")
            views = item.get("views", "0")

            problems = analyze_listing(item)

            print("=" * 70)

            print(f"{i}. {title}")

            print(f"Views: {views}")

            if problems:

                print("\nPROBLEMS:")

                for p in problems:
                    print(f"- {p}")

            else:

                print("\nGOOD LISTING")

    print("\nDONE")


if __name__ == "__main__":
    main()