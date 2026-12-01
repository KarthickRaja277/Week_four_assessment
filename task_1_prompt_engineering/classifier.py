import os, json
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

ROOT = Path(__file__).resolve().parent
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

def classify(ticket: str, version: int = 2) -> str:
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it to the root .env file.")
    prompt_file = ROOT / "prompts" / f"classifier_v{version}.txt"
    system_prompt = prompt_file.read_text(encoding="utf-8")
    client = genai.Client(api_key=key)
    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        contents=f"{system_prompt}\n\nTicket:\n{ticket}",
        config=types.GenerateContentConfig(temperature=0)
    )
    raw = (response.text or "").strip()
    if version == 2:
        try:
            value = json.loads(raw)
            category = value["category"]
        except Exception:
            category = raw.replace("```json", "").replace("```", "").strip()
            if category.startswith("{"):
                category = json.loads(category).get("category", "")
    else:
        category = raw.replace("```", "").strip().splitlines()[0]
    if category not in {"Billing", "Technical", "Account"}:
        raise ValueError(f"Model returned an invalid category: {raw}")
    return category
