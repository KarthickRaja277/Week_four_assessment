import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from .prompts import RAG_SYSTEM_PROMPT
load_dotenv()

CLASSIFY_PROMPT = '''You are a software support ticket classifier. Categories: Billing, Technical, Account.
Billing means payment, invoice, refund, renewal. Technical means bugs, errors, crashes, integrations.
Account means login, password, profile, access. Return JSON only: {"category":"Billing"}.
Choose exactly one category and do not add other keys.'''

def classify_ticket(ticket: str):
    if not os.getenv("GEMINI_API_KEY"):
        return {"category": "Unknown", "error": "GEMINI_API_KEY is missing"}
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL","gemini-2.5-flash"),
        contents=f"{CLASSIFY_PROMPT}\nTicket: {ticket}",
        config=types.GenerateContentConfig(temperature=0, response_mime_type="application/json")
    )
    import json
    data = json.loads(response.text or "{}")
    if data.get("category") not in {"Billing","Technical","Account"}:
        return {"category":"Unknown","error":"Invalid category response"}
    return data
