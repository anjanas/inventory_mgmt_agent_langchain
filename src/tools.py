"""
LangChain tools for the inventory management agent system.

This module contains all tool functions and their LangChain StructuredTool wrappers
for use by the agents.
"""

from langchain_core.tools import StructuredTool


# Import database functions lazily to avoid circular imports
def _get_db_functions():
    """Lazy import of database functions to avoid circular dependency."""
    from .project_starter import (
        get_stock_level,
        get_all_inventory,
        search_quote_history,
        create_transaction,
        get_cash_balance,
        get_supplier_delivery_date
    )
    return {
        'get_stock_level': get_stock_level,
        'get_all_inventory': get_all_inventory,
        'search_quote_history': search_quote_history,
        'create_transaction': create_transaction,
        'get_cash_balance': get_cash_balance,
        'get_supplier_delivery_date': get_supplier_delivery_date
    }


# Tools for inventory agent

def check_stock_level(item_name: str, as_of_date: str) -> str:
    """
    Check the current stock level of a specific item as of a given date.
    
    Args:
        item_name: The name of the item to check
        as_of_date: Date in ISO format YYYY-MM-DD
    
    Returns:
        String containing stock level information including item name and current stock count
    """
    db_funcs = _get_db_functions()
    stock_df = db_funcs['get_stock_level'](item_name, as_of_date)
    stock = int(stock_df["current_stock"].iloc[0]) if not stock_df.empty else 0
    return f"Item: {item_name}, Current Stock: {stock} (as of {as_of_date})"


def get_all_inventory_items(as_of_date: str) -> str:
    """
    Get all inventory items with their stock levels as of a given date.
    Only returns items with positive stock.
    
    Args:
        as_of_date: Date in ISO format YYYY-MM-DD
    
    Returns:
        String representation of dictionary mapping item names to their stock levels
    """
    db_funcs = _get_db_functions()
    inventory = db_funcs['get_all_inventory'](as_of_date)
    if not inventory:
        return f"No inventory items available as of {as_of_date}"
    
    inventory_str = "\n".join([f"{item}: {qty} units" for item, qty in inventory.items()])
    return f"Inventory as of {as_of_date}:\n{inventory_str}"


# Tools for quoting agent

def search_historical_quotes(search_terms: str, limit: int = 5) -> str:
    """
    Search for historical quotes matching the provided search terms.
    Searches both customer requests and quote explanations.
    
    Args:
        search_terms: Comma-separated list of keywords to search for
        limit: Maximum number of quotes to return (default 5)
    
    Returns:
        String containing matching quotes with their details
    """
    # Convert comma-separated string to list
    terms_list = [term.strip() for term in search_terms.split(",") if term.strip()]
    if not terms_list:
        return "No search terms provided"
    
    db_funcs = _get_db_functions()
    results = db_funcs['search_quote_history'](terms_list, limit)
    if not results:
        return f"No matching quotes found for terms: {search_terms}"
    
    quotes_text = []
    for i, r in enumerate(results, 1):
        quote_text = f"""
Quote {i}:
- Original Request: {r.get('original_request', 'N/A')}
- Total Amount: ${r.get('total_amount', 0.0):.2f}
- Quote Explanation: {r.get('quote_explanation', 'N/A')}
- Job Type: {r.get('job_type', 'N/A')}
- Order Size: {r.get('order_size', 'N/A')}
- Event Type: {r.get('event_type', 'N/A')}
- Order Date: {r.get('order_date', 'N/A')}
"""
        quotes_text.append(quote_text)
    
    return "\n".join(quotes_text)


# Tools for ordering agent

def create_order_transaction(item_name: str, transaction_type: str, quantity: int, price: float, date: str) -> str:
    """
    Create a new transaction (stock order or sale) in the database.
    
    Args:
        item_name: Name of the item
        transaction_type: 'stock_orders' (or 'stock_order', 'order', 'purchase', 'buy') 
                         for purchasing inventory, or 'sales' (or 'sale', 'sell') for customer sales
        quantity: Number of units
        price: Total price for the transaction
        date: Date in ISO format YYYY-MM-DD
    
    Returns:
        String confirmation with transaction ID
    """
    # Normalize transaction type (handle common variations)
    normalized_type = transaction_type.lower().strip()
    
    # Map common variations to correct values
    type_mapping = {
        "stock_order": "stock_orders",
        "stock_orders": "stock_orders",
        "order": "stock_orders",
        "purchase": "stock_orders",
        "buy": "stock_orders",
        "sale": "sales",
        "sales": "sales",
        "sell": "sales"
    }
    
    if normalized_type not in type_mapping:
        return f"Error: Invalid transaction type '{transaction_type}'. Must be one of: 'stock_orders' (or 'stock_order', 'order', 'purchase') or 'sales' (or 'sale', 'sell')"
    
    normalized_type = type_mapping[normalized_type]
    
    try:
        db_funcs = _get_db_functions()
        transaction_id = db_funcs['create_transaction'](
            item_name=item_name,
            transaction_type=normalized_type,
            quantity=quantity,
            price=price,
            date=date
        )
        return f"Successfully created {normalized_type} transaction (ID: {transaction_id}) for {item_name}: {quantity} units at ${price:.2f} on {date}"
    except Exception as e:
        return f"Error creating transaction: {str(e)}"


def get_cash_balance_info(as_of_date: str) -> str:
    """
    Get the current cash balance as of a given date.
    Calculated as total sales revenue minus total stock purchase costs.
    
    Args:
        as_of_date: Date in ISO format YYYY-MM-DD
    
    Returns:
        String containing cash balance amount and the date
    """
    db_funcs = _get_db_functions()
    balance = db_funcs['get_cash_balance'](as_of_date)
    return f"Cash balance as of {as_of_date}: ${balance:.2f}"


def check_delivery_date(input_date: str, quantity: int) -> str:
    """
    Estimate the supplier delivery date based on order quantity.
    Lead times: ≤10 units (same day), 11-100 (1 day), 101-1000 (4 days), >1000 (7 days).
    
    Args:
        input_date: Starting date in ISO format YYYY-MM-DD
        quantity: Number of units in the order
    
    Returns:
        String containing estimated delivery date, input date, and quantity
    """
    db_funcs = _get_db_functions()
    delivery_date = db_funcs['get_supplier_delivery_date'](input_date, quantity)
    return f"Estimated delivery date for {quantity} units (ordered on {input_date}): {delivery_date}"


# Create LangChain tools from functions
check_stock_level_tool = StructuredTool.from_function(
    func=check_stock_level,
    name="check_stock_level",
    description="Check the current stock level of a specific item as of a given date. Args: item_name (str): The name of the item to check, as_of_date (str): Date in ISO format YYYY-MM-DD. Returns: String containing stock level information."
)

get_all_inventory_items_tool = StructuredTool.from_function(
    func=get_all_inventory_items,
    name="get_all_inventory_items",
    description="Get all inventory items with their stock levels as of a given date. Only returns items with positive stock. Args: as_of_date (str): Date in ISO format YYYY-MM-DD. Returns: String representation of inventory items."
)

search_historical_quotes_tool = StructuredTool.from_function(
    func=search_historical_quotes,
    name="search_historical_quotes",
    description="Search for historical quotes matching the provided search terms. Searches both customer requests and quote explanations. Args: search_terms (str): Comma-separated list of keywords to search for, limit (int): Maximum number of quotes to return (default 5). Returns: String containing matching quotes with their details."
)

create_order_transaction_tool = StructuredTool.from_function(
    func=create_order_transaction,
    name="create_order_transaction",
    description="Create a new transaction (stock order or sale) in the database. Args: item_name (str): Name of the item, transaction_type (str): 'stock_orders' for purchasing inventory or 'sales' for customer sales, quantity (int): Number of units, price (float): Total price for the transaction, date (str): Date in ISO format YYYY-MM-DD. Returns: String confirmation with transaction ID."
)

get_cash_balance_info_tool = StructuredTool.from_function(
    func=get_cash_balance_info,
    name="get_cash_balance_info",
    description="Get the current cash balance as of a given date. Calculated as total sales revenue minus total stock purchase costs. Args: as_of_date (str): Date in ISO format YYYY-MM-DD. Returns: String containing cash balance amount and the date."
)

check_delivery_date_tool = StructuredTool.from_function(
    func=check_delivery_date,
    name="check_delivery_date",
    description="Estimate the supplier delivery date based on order quantity. Lead times: ≤10 units (same day), 11-100 (1 day), 101-1000 (4 days), >1000 (7 days). Args: input_date (str): Starting date in ISO format YYYY-MM-DD, quantity (int): Number of units in the order. Returns: String containing estimated delivery date."
)

# All tools for the orchestration agent
all_tools = [
    check_stock_level_tool,
    get_all_inventory_items_tool,
    search_historical_quotes_tool,
    create_order_transaction_tool,
    get_cash_balance_info_tool,
    check_delivery_date_tool
]

# Inventory tools
inventory_tools = [check_stock_level_tool, get_all_inventory_items_tool]

# Quoting tools
quoting_tools = [search_historical_quotes_tool]

# Ordering tools
ordering_tools = [create_order_transaction_tool, get_cash_balance_info_tool, check_delivery_date_tool]
