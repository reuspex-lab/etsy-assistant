BANNED_WORDS = [
    "best",
    "cheap",
    "free shipping",
    "perfect",
    "guaranteed"
]


def clean_text(text):

    cleaned = text

    for word in BANNED_WORDS:
        cleaned = cleaned.replace(word, "")

    return cleaned