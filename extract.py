import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import ValidationError
from schema import Extracted

load_dotenv()

MAX_ATTEMPTS = 3


# Logs stderr par jayengi, taake stdout par sirf JSON rahe
def log(message):
    print(message, file=sys.stderr)


# Prompt file se prompt parho
def load_prompt():
    folder = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(folder, "prompts", "extract.txt")
    with open(path, encoding="utf-8") as f:
        return f.read()


# Gemini ko prompt bhejo aur JSON text wapas lo
def ask(client, model, prompt):
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Extracted,
            temperature=0,
        ),
    )
    return response.text


def main():
    # 1. Text check karo
    if len(sys.argv) < 2 or sys.argv[1].strip() == "":
        log('Error: text is empty. Usage: uv run extract.py "your text"')
        sys.exit(1)
    text = sys.argv[1]

    # 2. Key aur model .env se lo
    api_key = os.getenv("Genai_API_Key")
    model = os.getenv("Genai_MODEL", "gemini-3.5-flash-lite")
    if not api_key:
        log("Error: Genai_API_Key not found in .env file.")
        sys.exit(1)
    client = genai.Client(api_key=api_key)

    # 3. Prompt mein user ka text daalo
    base_prompt = load_prompt().replace("{text}", text)
    prompt = base_prompt

    # 4. Max 3 baar try karo
    for attempt in range(1, MAX_ATTEMPTS + 1):
        log(f"Attempt {attempt}/{MAX_ATTEMPTS}")

        # Gemini se jawab lo
        try:
            raw = ask(client, model, prompt)
        except Exception as e:
            log(f"API error: {e}")
            continue

        # Pydantic se check karo
        try:
            data = Extracted.model_validate_json(raw)
        except ValidationError as e:
            log(f"Validation failed: {e}")
            # Error model ko wapas bhejo taake wo theek kare
            prompt = (
                base_prompt
                + "\n\nYour previous reply was invalid.\n"
                + "Previous reply:\n" + raw + "\n\n"
                + "Validation error:\n" + str(e) + "\n\n"
                + "Fix it and return only the corrected JSON."
            )
            continue

        # Sahi nikla: sirf JSON stdout par print karo
        print(data.model_dump_json(indent=2))
        return

    # 3 baar fail ho gaya
    log("Failed: could not get valid JSON after 3 attempts.")
    sys.exit(1)


main()