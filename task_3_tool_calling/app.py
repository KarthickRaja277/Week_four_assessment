import os, json
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai
from google.genai import types
from crm_tool import get_customer
from database import get_order_status, init_db

load_dotenv()
app = FastAPI(title="Week 4 Task 3 – Tool Calling")
init_db()

class ChatRequest(BaseModel):
    question: str

@app.post("/chat")
def chat(req: ChatRequest):
    if not os.getenv("GEMINI_API_KEY"):
        return {"error": "GEMINI_API_KEY is missing"}
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    declarations = [
        types.FunctionDeclaration(name="get_customer", description="Look up a customer and their plan by numeric customer ID.",
            parameters={"type":"OBJECT","properties":{"customer_id":{"type":"INTEGER"}},"required":["customer_id"]}),
        types.FunctionDeclaration(name="get_order_status", description="Look up an order status by numeric order ID.",
            parameters={"type":"OBJECT","properties":{"order_id":{"type":"INTEGER"}},"required":["order_id"]})
    ]
    tools = [types.Tool(function_declarations=declarations)]
    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL","gemini-2.5-flash"),
        contents=req.question,
        config=types.GenerateContentConfig(tools=tools, temperature=0)
    )
    tool_results = []
    for part in response.candidates[0].content.parts:
        call = getattr(part, "function_call", None)
        if not call:
            continue
        args = dict(call.args or {})
        if call.name == "get_customer":
            result = get_customer(args.get("customer_id"))
        elif call.name == "get_order_status":
            result = get_order_status(args.get("order_id"))
        else:
            result = {"error": f"Unknown tool: {call.name}"}
        tool_results.append({"tool": call.name, "arguments": args, "result": result})
    if not tool_results:
        return {"answer": response.text or "I could not determine the answer.", "tools_used": []}
    function_responses = [
        types.Part.from_function_response(name=item["tool"], response={"result": item["result"]})
        for item in tool_results
    ]
    final = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL","gemini-2.5-flash"),
        contents=[types.Content(role="user", parts=[types.Part.from_text(text=req.question)]),
                  types.Content(role="user", parts=function_responses)],
        config=types.GenerateContentConfig(temperature=0)
    )
    return {"answer": final.text, "tools_used": tool_results}

@app.get("/health")
def health():
    return {"status":"ok"}
