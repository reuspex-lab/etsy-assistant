WABI_SABI_WORDS = [
    "wabi",
    "rustic",
    "organic",
    "imperfect",
    "textured"
]

WOOD_FIRED_WORDS = [
    "wood fired",
    "anagama",
    "smoke fired",
    "fire texture"
]

MINIMAL_WORDS = [
    "minimal",
    "white",
    "clean",
    "simple",
    "modern"
]


def detect_style(text):

    text = text.lower()

    for word in WOOD_FIRED_WORDS:
        if word in text:
            return "WOOD FIRED"

    for word in WABI_SABI_WORDS:
        if word in text:
            return "WABI SABI"

    for word in MINIMAL_WORDS:
        if word in text:
            return "MINIMAL"

    return "UNIVERSAL"


# ТЕСТЫ

test_1 = "Rustic Wabi Sabi Matcha Bowl"
test_2 = "Wood Fired Ceramic Tea Cup"
test_3 = "Minimal White Japanese Chawan"
test_4 = "Handmade Ceramic Bowl"


print(test_1, "=", detect_style(test_1))
print(test_2, "=", detect_style(test_2))
print(test_3, "=", detect_style(test_3))
print(test_4, "=", detect_style(test_4))