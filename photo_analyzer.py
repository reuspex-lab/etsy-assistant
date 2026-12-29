import os


def analyze_photo(photo_path):

    product_name = os.path.basename(photo_path)

    product_name = product_name.replace(".jpg", "")
    product_name = product_name.replace(".jpeg", "")
    product_name = product_name.replace(".png", "")

    product_name = product_name.replace("_", " ")
    product_name = product_name.replace("-", " ")

    product_name = product_name.title()

    return product_name