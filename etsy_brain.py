from style_detector import detect_style
from title_templates import generate_title
from tag_library import get_tags
from description_templates import generate_description


def build_listing(product_name):

    style = detect_style(product_name)

    title = generate_title(product_name, style)

    tags = get_tags(style)

    description = generate_description(style)

    return {
        "style": style,
        "title": title,
        "tags": tags,
        "description": description
    }