def remove_duplicate_tags(tags):

    unique_tags = []

    for tag in tags:

        if tag not in unique_tags:
            unique_tags.append(tag)

    return unique_tags


def optimize_listing(title, tags):

    tags = remove_duplicate_tags(tags)

    return {
        "title": title,
        "tags": tags
    }