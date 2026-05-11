import os
import json
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def understand_order(user_message):

    prompt = f"""
    Extract pizza order information.

    Available pizzas:
    - aloha chicken
    - beef pepperoni
    - chicken delight
    - chicken sensation
    - chicken pepperoni
    - deluxe cheese
    - hawaiian chicken
    - island tuna
    - veggie lover

    Rules:
    - Match the closest pizza name from the list
    - ONLY use pizza names from the provided list
    - If multiple pizzas are similar, return "unclear"
    - quantity must be integer

    User message:
    "{user_message}"

    Example:
    {{
        "pizza": "hawaiian chicken",
        "quantity": 2
    }}
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    try:

        clean_text = (
            response.text
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )

        return json.loads(clean_text)

    except Exception as e:

        print("Gemini Error:", e)
        print(response.text)

        return None