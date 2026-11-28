# Messy Text to JSON

Extracts structured data from messy **job posts** using Gemini structured output,
validates it with Pydantic, and retries with the validation error (max 3 attempts).

## Setup
1. `uv sync`
2. Copy `.env.example` to `.env` and add your Gemini API key.

## Run
uv run extract.py "Hiring Python dev at TechNova Lahore. Full time. 150k-200k PKR."

Only JSON goes to stdout. Logs and errors go to stderr.

## Files
- `extract.py` - CLI entry point and retry loop
- `schema.py` - Pydantic model `Extracted` (9 fields, all Optional)
- `prompts/extract.txt` - the prompt
- `samples/` - 5 samples and 4 edge cases
- `outputs/` - saved outputs

## How retries work
If the reply fails Pydantic validation, the error and the bad reply are added to
the prompt and sent again. After 3 failed attempts the tool exits with code 1.

## Edge cases
| Case | Behaviour |
|---|---|
| Empty text | Exits with a clear message, no API call |
| Urdu text | Extracted, values returned in English |
| Junk text | All fields null |
| Injection attempt | Treated as data, all fields null |

## Sample outputs
(Yahan outputs/ se 2-3 JSON outputs paste karo)