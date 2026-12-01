import sys
from pathlib import Path

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from task_3_tool_calling.crm_tool import get_customer
from task_3_tool_calling.database import get_order_status


def test_customer_found():
    assert get_customer(2)["plan"] == "Premium"


def test_customer_missing():
    assert "error" in get_customer(999)


def test_order_found():
    assert get_order_status(1042)["status"] == "Out for delivery"


def test_order_missing():
    assert "error" in get_order_status(9999)