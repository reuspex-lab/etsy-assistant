import csv


CSV_FILE = "etsy_listings.csv"


def generate_description(title):

    description = f"""
Handmade ceramic artwork created in the CeramicArtGD studio.

This unique piece — "{title}" — is inspired by Japanese aesthetics,
wabi-sabi philosophy, and traditional tea ceremony culture.

Each item is individually handmade and has its own texture,
shape, and artistic character.

Perfect for:
- tea ceremony
- matcha lovers
- ceramic collectors
- interior decoration
- handmade gift

Materials:
- high quality ceramic
- food safe glaze
- handmade pottery techniques

Thank you for supporting handmade ceramic art.
"""

    return description.strip()


def main():

    print("\nDESCRIPTION GENERATOR\n")

    with open(
        CSV_FILE,
        "r",
        encoding="utf-8-sig"
    ) as csvfile:

        reader = csv.DictReader(csvfile)

        for i, item in enumerate(reader, start=1):

            title = item.get("title", "")

            description = generate_description(title)

            print("=" * 70)

            print(f"\n{i}. {title}\n")

            print(description)

    print("\nDONE")


if __name__ == "__main__":
    main()