CUSTOMERS = {
    1: {"customer_id": 1, "name": "Asha", "plan": "Basic"},
    2: {"customer_id": 2, "name": "Rahul", "plan": "Premium"},
    3: {"customer_id": 3, "name": "Kiran", "plan": "Standard"}
}

def get_customer(customer_id: int) -> dict:
    customer = CUSTOMERS.get(int(customer_id))
    return customer or {"error": f"Customer {customer_id} was not found"}
