"""
Tests for ordering-related tools in tools.py:
- create_order_transaction
- get_cash_balance_info
- check_delivery_date
- create_order_transaction_tool
- get_cash_balance_info_tool
- check_delivery_date_tool
"""

from dotenv import load_dotenv

from src.project_starter import init_database, db_engine
from src.tools import (
    create_order_transaction,
    get_cash_balance_info,
    check_delivery_date,
    create_order_transaction_tool,
    get_cash_balance_info_tool,
    check_delivery_date_tool,
)


def main() -> None:
    """Basic smoke tests for ordering tools."""
    load_dotenv()

    # Ensure database is initialized
    print("Initializing database for ordering tool tests...")
    init_database(db_engine)

    test_date = "2025-01-15"
    item_name = "A4 paper"

    print("\n[Test] get_cash_balance_info (function)")
    try:
        result = get_cash_balance_info(test_date)
        print(result)
    except Exception as e:  # pragma: no cover
        print(f"Error in get_cash_balance_info: {e}")

    print("\n[Test] check_delivery_date (function)")
    try:
        result = check_delivery_date(test_date, 120)
        print(result)
    except Exception as e:  # pragma: no cover
        print(f"Error in check_delivery_date: {e}")

    print("\n[Test] create_order_transaction (function)")
    try:
        result = create_order_transaction(
            item_name=item_name,
            transaction_type="sales",
            quantity=10,
            price=50.0,
            date=test_date,
        )
        print(result)
    except Exception as e:  # pragma: no cover
        print(f"Error in create_order_transaction: {e}")

    print("\n[Test] get_cash_balance_info_tool (StructuredTool)")
    try:
        result = get_cash_balance_info_tool.invoke({"as_of_date": test_date})
        print(result)
    except Exception as e:  # pragma: no cover
        print(f"Error in get_cash_balance_info_tool: {e}")

    print("\n[Test] check_delivery_date_tool (StructuredTool)")
    try:
        result = check_delivery_date_tool.invoke(
            {"input_date": test_date, "quantity": 120}
        )
        print(result)
    except Exception as e:  # pragma: no cover
        print(f"Error in check_delivery_date_tool: {e}")

    print("\n[Test] create_order_transaction_tool (StructuredTool)")
    try:
        result = create_order_transaction_tool.invoke(
            {
                "item_name": item_name,
                "transaction_type": "sales",
                "quantity": 5,
                "price": 25.0,
                "date": test_date,
            }
        )
        print(result)
    except Exception as e:  # pragma: no cover
        print(f"Error in create_order_transaction_tool: {e}")


if __name__ == "__main__":
    main()
