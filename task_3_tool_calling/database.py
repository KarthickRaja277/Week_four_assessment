import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent / "orders.db"

def init_db():
    with sqlite3.connect(DB) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS orders (order_id INTEGER PRIMARY KEY, status TEXT NOT NULL)")
        conn.executemany("INSERT OR IGNORE INTO orders(order_id,status) VALUES (?,?)", [
            (1042, "Out for delivery"), (1043, "Processing"), (1044, "Delivered")
        ])

def get_order_status(order_id: int) -> dict:
    init_db()
    with sqlite3.connect(DB) as conn:
        row = conn.execute("SELECT status FROM orders WHERE order_id=?", (int(order_id),)).fetchone()
    return {"order_id": int(order_id), "status": row[0]} if row else {"error": f"Order {order_id} was not found"}
