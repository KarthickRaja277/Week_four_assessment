from task_3_tool_calling.crm_tool import get_customer
from task_3_tool_calling.database import get_order_status

def run_tool(name: str, args: dict):
    if name == "get_customer":
        return get_customer(args.get("customer_id"))
    if name == "get_order_status":
        return get_order_status(args.get("order_id"))
    return {"error": f"Unknown tool: {name}"}
