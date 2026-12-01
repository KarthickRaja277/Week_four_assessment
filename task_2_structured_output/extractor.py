
import os
import json
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import ValidationError

from schemas import TicketInfo

ROOT = Path(__file__).resolve().parent
load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def extract_ticket(ticket: str, max_attempts: int = 3):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return {
            "success": False,
            "error": "GEMINI_API_KEY is missing"
        }

    client = genai.Client(api_key=api_key)

    feedback = ""

    for attempt in range(1, max_attempts + 1):

        prompt = f"""
Extract the following support ticket into JSON.

Required fields:
- customer_name: string
- product: string
- issue_type: string
- urgency: integer between 1 and 5
- summary: string

Urgency:
1 = Low
2 = Normal
3 = Medium
4 = High
5 = Critical

Rules:
- Return valid JSON only.
- Do not include markdown.
- Do not invent missing information.
- Use Unknown if information is missing.
- Urgency must be an integer from 1 to 5.

Ticket:
{ticket}

Previous validation feedback:
{feedback}
"""

        try:

            response = client.models.generate_content(
                model=os.getenv(
                    "GEMINI_MODEL",
                    "gemini-2.5-flash"
                ),
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0,
                    response_mime_type="application/json"
                )
            )

            result = TicketInfo.model_validate_json(
                response.text
            )

            print(f"Attempt {attempt}: success")

            return {
                "success": True,
                "data": result.model_dump(),
                "attempts": attempt
            }

        except ValidationError as exc:

            feedback = str(exc)

            print(
                f"Attempt {attempt}: validation error: {exc}"
            )

        except Exception as exc:

            print(f"Attempt {attempt}: API error: {exc}")

            return {
                "success": False,
                "error": str(exc),
                "attempts": attempt
            }

    return {
        "success": False,
        "error": "Validation failed after 3 attempts",
        "attempts": max_attempts
    }


if __name__ == "__main__":

    tickets = json.loads(
        (ROOT / "tickets.json").read_text(encoding="utf-8")
    )

    for item in tickets:

        result = extract_ticket(item["ticket"])

        print(json.dumps(result, indent=2))
