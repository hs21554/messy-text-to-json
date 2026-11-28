import os  # Read environment variables and work with file paths
import sys  # Read command line input, print to stderr, and exit
from dotenv import load_dotenv  # Reads the .env file
from google import genai  # Google Gemini library
from google.genai import types  # Config settings for Gemini
from pydantic import ValidationError  # Error Pydantic raises when JSON is wrong
from schema import Extracted  # Our JSON shape from schema.py

load_dotenv()  # Load the .env file so os.getenv can find the API key
MAX_ATTEMPTS = 3  # Most tries allowed (1 first try + 2 retries)

def log(message):  # Helper to print messages to stderr, not stdout
    print(message, file=sys.stderr)  # stderr keeps stdout clean, with only JSON

def load_prompt():  # Reads the prompt text from prompts/extract.txt
    folder = os.path.dirname(os.path.abspath(__file__))  # Folder where extract.py is located
    path = os.path.join(folder, "prompts", "extract.txt")  # Full path to the prompt file
    with open(path, encoding="utf-8") as f:  # Open the file; utf-8 supports all languages
        return f.read()  # Return the whole text inside the file

def ask(client, model, prompt):  # Sends the prompt to Gemini and returns the JSON text
    response = client.models.generate_content(  # Call Gemini to generate an answer
        model=model,  # Which Gemini model to use
        contents=prompt,  # The text we send to the model
        config=types.GenerateContentConfig(  # Extra settings for this call
            response_mime_type="application/json",  # Tell Gemini to reply in JSON
            response_schema=Extracted,  # Tell Gemini the exact JSON shape
            temperature=0,  # 0 = less randomness, more stable answers
        ),
    )
    return response.text  # Return only the text part of the reply

def main():  # Main function where the program runs step by step
    # 1. Check the text
    if len(sys.argv) < 2 or sys.argv[1].strip() == "":  # No text given, or only spaces
        log('Error: text is empty. Usage: uv run extract.py "your text"')  # Show a clear error on stderr
        sys.exit(1)  # Stop the program with exit code 1 (error)
    text = sys.argv[1]  # Take the text typed after "extract.py"

    # 2. Get the API key and model name from .env
    api_key = os.getenv("Genai_API_Key")  # Read the API key from .env
    model = os.getenv("Genai_MODEL", "gemini-3.5-flash-lite")  # Read model name; use default if missing
    if not api_key:  # Without a key we cannot call Gemini
        log("Error: Genai_API_Key not found in .env file.")  # Tell the user what is wrong
        sys.exit(1)  # Stop with exit code 1
    client = genai.Client(api_key=api_key)  # Create the Gemini client with our key

    # 3. Prepare the prompt
    base_prompt = load_prompt().replace("{text}", text)  # Put the user's text where {text} is written
    prompt = base_prompt  # The first prompt is just the base prompt

    # 4. Try up to 3 times
    for attempt in range(1, MAX_ATTEMPTS + 1):  # attempt becomes 1, then 2, then 3
        log(f"Attempt {attempt}/{MAX_ATTEMPTS}")  # Show which attempt this is (on stderr)

        try:  # Try to get an answer from Gemini
            raw = ask(client, model, prompt)  # raw = the JSON text from Gemini
        except Exception as e:  # If the API call fails (network, quota, etc.)
            log(f"API error: {e}")  # Print the API error on stderr
            continue  # Skip to the next attempt

        try:  # Check the answer with Pydantic
            data = Extracted.model_validate_json(raw)  # Turn JSON text into an object and validate it
        except ValidationError as e:  # If the JSON doesn't match our schema or rules
            log(f"Validation failed: {e}")  # Print what was wrong on stderr
            prompt = (  # Build a new prompt that includes the error
                base_prompt  # Start with the original prompt
                + "\n\nYour previous reply was invalid.\n"  # Tell the model its last reply was wrong
                + "Previous reply:\n" + raw + "\n\n"  # Show the model its wrong reply
                + "Validation error:\n" + str(e) + "\n\n"  # Show the exact error message
                + "Fix it and return only the corrected JSON."  # Ask the model to fix it
            )
            continue  # Go to the next attempt with the new prompt

        print(data.model_dump_json(indent=2))  # JSON is valid: print only the JSON to stdout
        return  # We are done, stop the function

    log("Failed: could not get valid JSON after 3 attempts.")  # All 3 attempts failed
    sys.exit(1)  # Exit with code 1 to show failure


main()  # Start the program by calling main()