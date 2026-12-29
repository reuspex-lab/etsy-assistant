WABI_SABI_TAGS = [
    "wabi sabi",
    "wabi sabi bowl",
    "rustic ceramic",
    "handmade pottery",
    "japanese pottery",
    "tea ceremony",
    "matcha bowl",
    "ceramic bowl",
    "organic pottery",
    "natural decor",
    "slow living",
    "artisan ceramic",
    "unique gift"
]

WOOD_FIRED_TAGS = [
    "wood fired",
    "wood fired pottery",
    "ceramic cup",
    "handmade ceramic",
    "rustic pottery",
    "tea cup",
    "artisan cup",
    "natural glaze",
    "stoneware cup",
    "pottery gift",
    "ceramic art",
    "collector pottery",
    "unique ceramic"
]

MINIMAL_TAGS = [
    "minimal ceramic",
    "white ceramic",
    "minimalist decor",
    "japanese chawan",
    "modern pottery",
    "ceramic bowl",
    "handmade bowl",
    "simple decor",
    "neutral decor",
    "minimal home",
    "tea bowl",
    "artisan pottery",
    "ceramic gift"
]

UNIVERSAL_TAGS = [
    "handmade ceramic",
    "ceramic pottery",
    "artisan pottery",
    "unique gift",
    "home decor",
    "ceramic bowl",
    "pottery gift",
    "modern ceramics",
    "rustic decor",
    "japanese style",
    "handmade gift",
    "ceramic art",
    "stoneware"
]


TEAPOT_TAGS = [
    "ceramic teapot",
    "handmade teapot",
    "stoneware teapot",
    "wood fired teapot",
    "japanese teapot",
    "tea lover gift",
    "wabi sabi teapot",
    "pottery teapot",
    "artisan ceramic",
    "tea ceremony",
    "rustic teapot",
    "unique gift",
    "tea pot"
]


def get_tags(style):
    if style == "TEAPOT":
        return TEAPOT_TAGS

    if style == "WABI SABI":
        return WABI_SABI_TAGS

    if style == "WOOD FIRED":
        return WOOD_FIRED_TAGS

    if style == "MINIMAL":
        return MINIMAL_TAGS

    return UNIVERSAL_TAGS