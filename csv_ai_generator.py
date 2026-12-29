import pandas as pd
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

df = pd.read_csv("etsy_listings.csv")

for index, row in df.iterrows():

    product_name = row["title"]

    prompt = f"""
Create Etsy SEO title and short description in English.

Product: {product_name}

Return:
Title:
Description:
"""

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    result = response.choices[0].message.content

    df.at[index, "ai_result"] = result

    print("\n====================")
    print(result)

df.to_csv("etsy_ai_results.csv", index=False)

print("DONE")