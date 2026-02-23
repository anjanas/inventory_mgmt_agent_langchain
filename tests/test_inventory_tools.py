"""
Tests for inventory-related tools in tools.py:
- check_stock_level
- get_all_inventory_items
- check_stock_level_tool
- get_all_inventory_items_tool
"""

import os
import sys
from datetime import datetime

from dotenv import load_dotenv

from src.project_starter import init_database, db_engine
from src.tools import (
    check_stock_level,
    get_all_inventory_items,
    check_stock_level_tool,
    get_all_inventory_items_tool,
)


def main() -> None:
    """Basic smoke tests for inventory tools."""
    load_dotenv()

    # Ensure database is initialized
    print("Initializing database for inventory tool tests...")
    init_database(db_engine)

    test_date = "2025-01-15"
    item_name = "Photo paper"

    print("\n[Test] check_stock_level (function)")
    try:
        result = check_stock_level(item_name, test_date)
        print(result)
    except Exception as e:  # pragma: no cover - simple smoke test
        print(f"Error in check_stock_level: {e}")

    print("\n[Test] get_all_inventory_items (function)")
    try:
        result = get_all_inventory_items(test_date)
        print(result.splitlines()[0] if result else result)
    except Exception as e:  # pragma: no cover
        print(f"Error in get_all_inventory_items: {e}")

    print("\n[Test] check_stock_level_tool (StructuredTool)")
    try:
        result = check_stock_level_tool.invoke(
            {"item_name": item_name, "as_of_date": test_date}
        )
        print(result)
    except Exception as e:  # pragma: no cover
        print(f"Error in check_stock_level_tool: {e}")

    print("\n[Test] get_all_inventory_items_tool (StructuredTool)")
    try:
        result = get_all_inventory_items_tool.invoke({"as_of_date": test_date})
        print(result.splitlines()[0] if result else result)
    except Exception as e:  # pragma: no cover
        print(f"Error in get_all_inventory_items_tool: {e}")


if __name__ == "__main__":
    main()
