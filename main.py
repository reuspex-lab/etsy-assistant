from style_detector import detect_style
from tag_library import get_tags
from description_templates import get_description
from title_templates import get_title
from listing_filter import clean_text


def analyze_listing(product_name):

    style = detect_style(product_name)

    tags = get_tags(style)

    description = get_description(style)

    title = get_title(style)

    title = clean_text(title)

    description = clean_text(description)

    print("===================================")

    print("PRODUCT:", product_name)

    print("STYLE:", style)

    print("TITLE:", title)

    print("TAGS:")

    for tag in tags:
        print("-", tag)

    print("DESCRIPTION:")
    print(description)

    print("===================================")


# TESTS

analyze_listing("Rustic Wabi Sabi Matcha Bowl")

analyze_listing("Wood Fired Ceramic Tea Cup")

analyze_listing("Minimal White Japanese Chawan")

analyze_listing("Handmade Ceramic Bowl")