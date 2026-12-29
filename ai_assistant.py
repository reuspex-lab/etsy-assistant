from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_etsy_text(product_name, material, style, color):
    prompt = f"""
Create Etsy listing text in English.

Product:
Name: {product_name}
Material: {material}
Style: {style}
Color: {color}

Return:
1. Title
2. Description
3. 13 Etsy tags
"""

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content


print(generate_etsy_text(
    product_name="handmade ceramic bowl",
    material="ceramic",
    style="wabi sabi",
    color="matcha green"
))