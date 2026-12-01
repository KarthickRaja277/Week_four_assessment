import os
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from google import genai
from google.genai import types
from .schemas import AskRequest, ClassifyRequest, ChatRequest
from .services.rag import ask_manual, ingest_pdf
from .services.classifier import classify_ticket
from .services.tools import run_tool
from task_3_tool_calling.crm_tool import get_customer
from task_3_tool_calling.database import get_order_status, init_db

load_dotenv()
app = FastAPI(title="Week 4 Mini Support Assistant", version="1.0.0")
init_db()

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/ingest")
def ingest():
    try:
        return ingest_pdf()
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.post("/ask")
def ask(req: AskRequest):
    return ask_manual(req.question)

@app.post("/classify")
def classify(req: ClassifyRequest):
    return classify_ticket(req.ticket)

@app.post("/chat")
def chat(req: ChatRequest):
    if not os.getenv("GEMINI_API_KEY"):
        raise HTTPException(status_code=503, detail="GEMINI_API_KEY is missing")
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    declarations = [
        types.FunctionDeclaration(name="get_customer", description="Get customer plan by ID",
            parameters={"type":"OBJECT","properties":{"customer_id":{"type":"INTEGER"}},"required":["customer_id"]}),
        types.FunctionDeclaration(name="get_order_status", description="Get order status by ID",
            parameters={"type":"OBJECT","properties":{"order_id":{"type":"INTEGER"}},"required":["order_id"]}),
        types.FunctionDeclaration(name="search_product_manual", description="Search the product manual for product support information",
            parameters={"type":"OBJECT","properties":{"question":{"type":"STRING"}},"required":["question"]})
    ]
    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL","gemini-2.5-flash"),
        contents=req.message,
        config=types.GenerateContentConfig(tools=[types.Tool(function_declarations=declarations)], temperature=0)
    )
    outputs = []
    for part in response.candidates[0].content.parts:
        call = getattr(part, "function_call", None)
        if call:
            args = dict(call.args or {})
            if call.name == "search_product_manual":
                result = ask_manual(args.get("question",""))
            else:
                result = run_tool(call.name, args)
            outputs.append({"tool":call.name,"arguments":args,"result":result})
    if not outputs:
        return {"answer":response.text or "I don't know.","tools_used":[]}
    parts = [types.Part.from_text(text=f"Original user request: {req.message}")]
    for item in outputs:
        parts.append(types.Part.from_function_response(name=item["tool"], response={"result":item["result"]}))
    final = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL","gemini-2.5-flash"),
        contents=[types.Content(role="user",parts=parts)],
        config=types.GenerateContentConfig(temperature=0)
    )
    return {"answer":final.text or "I don't know.","tools_used":outputs}
