import numpy as np
import pandas as pd
import os
import sys
import time
from dotenv import load_dotenv
import ast
from sqlalchemy.sql import text
from datetime import datetime, timedelta
from typing import Dict, List, Union
from sqlalchemy import create_engine, Engine
from crewai import Agent, Task, Crew
from crewai.tools import tool

# Create an SQLite database
db_engine = create_engine("sqlite:///munder_difflin.db")

# List containing the different kinds of papers 
paper_supplies = [
    # Paper Types (priced per sheet unless specified)
    {"item_name": "A4 paper",                         "category": "paper",        "unit_price": 0.05},
    {"item_name": "Letter-sized paper",              "category": "paper",        "unit_price": 0.06},
    {"item_name": "Cardstock",                        "category": "paper",        "unit_price": 0.15},
    {"item_name": "Colored paper",                    "category": "paper",        "unit_price": 0.10},
    {"item_name": "Glossy paper",                     "category": "paper",        "unit_price": 0.20},
    {"item_name": "Matte paper",                      "category": "paper",        "unit_price": 0.18},
    {"item_name": "Recycled paper",                   "category": "paper",        "unit_price": 0.08},
    {"item_name": "Eco-friendly paper",               "category": "paper",        "unit_price": 0.12},
    {"item_name": "Poster paper",                     "category": "paper",        "unit_price": 0.25},
    {"item_name": "Banner paper",                     "category": "paper",        "unit_price": 0.30},
    {"item_name": "Kraft paper",                      "category": "paper",        "unit_price": 0.10},
    {"item_name": "Construction paper",               "category": "paper",        "unit_price": 0.07},
    {"item_name": "Wrapping paper",                   "category": "paper",        "unit_price": 0.15},
    {"item_name": "Glitter paper",                    "category": "paper",        "unit_price": 0.22},
    {"item_name": "Decorative paper",                 "category": "paper",        "unit_price": 0.18},
    {"item_name": "Letterhead paper",                 "category": "paper",        "unit_price": 0.12},
    {"item_name": "Legal-size paper",                 "category": "paper",        "unit_price": 0.08},
    {"item_name": "Crepe paper",                      "category": "paper",        "unit_price": 0.05},
    {"item_name": "Photo paper",                      "category": "paper",        "unit_price": 0.25},
    {"item_name": "Uncoated paper",                   "category": "paper",        "unit_price": 0.06},
    {"item_name": "Butcher paper",                    "category": "paper",        "unit_price": 0.10},
    {"item_name": "Heavyweight paper",                "category": "paper",        "unit_price": 0.20},
    {"item_name": "Standard copy paper",              "category": "paper",        "unit_price": 0.04},
    {"item_name": "Bright-colored paper",             "category": "paper",        "unit_price": 0.12},
    {"item_name": "Patterned paper",                  "category": "paper",        "unit_price": 0.15},

    # Product Types (priced per unit)
    {"item_name": "Paper plates",                     "category": "product",      "unit_price": 0.10},  # per plate
    {"item_name": "Paper cups",                       "category": "product",      "unit_price": 0.08},  # per cup
    {"item_name": "Paper napkins",                    "category": "product",      "unit_price": 0.02},  # per napkin
    {"item_name": "Disposable cups",                  "category": "product",      "unit_price": 0.10},  # per cup
    {"item_name": "Table covers",                     "category": "product",      "unit_price": 1.50},  # per cover
    {"item_name": "Envelopes",                        "category": "product",      "unit_price": 0.05},  # per envelope
    {"item_name": "Sticky notes",                     "category": "product",      "unit_price": 0.03},  # per sheet
    {"item_name": "Notepads",                         "category": "product",      "unit_price": 2.00},  # per pad
    {"item_name": "Invitation cards",                 "category": "product",      "unit_price": 0.50},  # per card
    {"item_name": "Flyers",                           "category": "product",      "unit_price": 0.15},  # per flyer
    {"item_name": "Party streamers",                  "category": "product",      "unit_price": 0.05},  # per roll
    {"item_name": "Decorative adhesive tape (washi tape)", "category": "product", "unit_price": 0.20},  # per roll
    {"item_name": "Paper party bags",                 "category": "product",      "unit_price": 0.25},  # per bag
    {"item_name": "Name tags with lanyards",          "category": "product",      "unit_price": 0.75},  # per tag
    {"item_name": "Presentation folders",             "category": "product",      "unit_price": 0.50},  # per folder

    # Large-format items (priced per unit)
    {"item_name": "Large poster paper (24x36 inches)", "category": "large_format", "unit_price": 1.00},
    {"item_name": "Rolls of banner paper (36-inch width)", "category": "large_format", "unit_price": 2.50},

    # Specialty papers
    {"item_name": "100 lb cover stock",               "category": "specialty",    "unit_price": 0.50},
    {"item_name": "80 lb text paper",                 "category": "specialty",    "unit_price": 0.40},
    {"item_name": "250 gsm cardstock",                "category": "specialty",    "unit_price": 0.30},
    {"item_name": "220 gsm poster paper",             "category": "specialty",    "unit_price": 0.35},
]

# Given below are some utility functions you can use to implement your multi-agent system

def generate_sample_inventory(paper_supplies: list, coverage: float = 0.4, seed: int = 137) -> pd.DataFrame:
    """
    Generate inventory for exactly a specified percentage of items from the full paper supply list.

    This function randomly selects exactly `coverage` × N items from the `paper_supplies` list,
    and assigns each selected item:
    - a random stock quantity between 200 and 800,
    - a minimum stock level between 50 and 150.

    The random seed ensures reproducibility of selection and stock levels.

    Args:
        paper_supplies (list): A list of dictionaries, each representing a paper item with
                               keys 'item_name', 'category', and 'unit_price'.
        coverage (float, optional): Fraction of items to include in the inventory (default is 0.4, or 40%).
        seed (int, optional): Random seed for reproducibility (default is 137).

    Returns:
        pd.DataFrame: A DataFrame with the selected items and assigned inventory values, including:
                      - item_name
                      - category
                      - unit_price
                      - current_stock
                      - min_stock_level
    """
    # Ensure reproducible random output
    np.random.seed(seed)

    # Calculate number of items to include based on coverage
    num_items = int(len(paper_supplies) * coverage)

    # Randomly select item indices without replacement
    selected_indices = np.random.choice(
        range(len(paper_supplies)),
        size=num_items,
        replace=False
    )

    # Extract selected items from paper_supplies list
    selected_items = [paper_supplies[i] for i in selected_indices]

    # Construct inventory records
    inventory = []
    for item in selected_items:
        inventory.append({
            "item_name": item["item_name"],
            "category": item["category"],
            "unit_price": item["unit_price"],
            "current_stock": np.random.randint(200, 800),  # Realistic stock range
            "min_stock_level": np.random.randint(50, 150)  # Reasonable threshold for reordering
        })

    # Return inventory as a pandas DataFrame
    return pd.DataFrame(inventory)

def init_database(db_engine: Engine, seed: int = 137) -> Engine:    
    """
    Set up the Munder Difflin database with all required tables and initial records.

    This function performs the following tasks:
    - Creates the 'transactions' table for logging stock orders and sales
    - Loads customer inquiries from 'quote_requests.csv' into a 'quote_requests' table
    - Loads previous quotes from 'quotes.csv' into a 'quotes' table, extracting useful metadata
    - Generates a random subset of paper inventory using `generate_sample_inventory`
    - Inserts initial financial records including available cash and starting stock levels

    Args:
        db_engine (Engine): A SQLAlchemy engine connected to the SQLite database.
        seed (int, optional): A random seed used to control reproducibility of inventory stock levels.
                              Default is 137.

    Returns:
        Engine: The same SQLAlchemy engine, after initializing all necessary tables and records.

    Raises:
        Exception: If an error occurs during setup, the exception is printed and raised.
    """
    try:
        # ----------------------------
        # 1. Create an empty 'transactions' table schema
        # ----------------------------
        transactions_schema = pd.DataFrame({
            "id": [],
            "item_name": [],
            "transaction_type": [],  # 'stock_orders' or 'sales'
            "units": [],             # Quantity involved
            "price": [],             # Total price for the transaction
            "transaction_date": [],  # ISO-formatted date
        })
        transactions_schema.to_sql("transactions", db_engine, if_exists="replace", index=False)

        # Set a consistent starting date
        initial_date = datetime(2025, 1, 1).isoformat()

        # ----------------------------
        # 2. Load and initialize 'quote_requests' table
        # ----------------------------
        quote_requests_df = pd.read_csv("quote_requests.csv")
        quote_requests_df["id"] = range(1, len(quote_requests_df) + 1)
        quote_requests_df.to_sql("quote_requests", db_engine, if_exists="replace", index=False)

        # ----------------------------
        # 3. Load and transform 'quotes' table
        # ----------------------------
        quotes_df = pd.read_csv("quotes.csv")
        quotes_df["request_id"] = range(1, len(quotes_df) + 1)
        quotes_df["order_date"] = initial_date

        # Unpack metadata fields (job_type, order_size, event_type) if present
        if "request_metadata" in quotes_df.columns:
            quotes_df["request_metadata"] = quotes_df["request_metadata"].apply(
                lambda x: ast.literal_eval(x) if isinstance(x, str) else x
            )
            quotes_df["job_type"] = quotes_df["request_metadata"].apply(lambda x: x.get("job_type", ""))
            quotes_df["order_size"] = quotes_df["request_metadata"].apply(lambda x: x.get("order_size", ""))
            quotes_df["event_type"] = quotes_df["request_metadata"].apply(lambda x: x.get("event_type", ""))

        # Retain only relevant columns
        quotes_df = quotes_df[[
            "request_id",
            "total_amount",
            "quote_explanation",
            "order_date",
            "job_type",
            "order_size",
            "event_type"
        ]]
        quotes_df.to_sql("quotes", db_engine, if_exists="replace", index=False)

        # ----------------------------
        # 4. Generate inventory and seed stock
        # ----------------------------
        inventory_df = generate_sample_inventory(paper_supplies, seed=seed)

        # Seed initial transactions
        initial_transactions = []

        # Add a starting cash balance via a dummy sales transaction
        initial_transactions.append({
            "item_name": None,
            "transaction_type": "sales",
            "units": None,
            "price": 50000.0,
            "transaction_date": initial_date,
        })

        # Add one stock order transaction per inventory item
        for _, item in inventory_df.iterrows():
            initial_transactions.append({
                "item_name": item["item_name"],
                "transaction_type": "stock_orders",
                "units": item["current_stock"],
                "price": item["current_stock"] * item["unit_price"],
                "transaction_date": initial_date,
            })

        # Commit transactions to database
        pd.DataFrame(initial_transactions).to_sql("transactions", db_engine, if_exists="append", index=False)

        # Save the inventory reference table
        inventory_df.to_sql("inventory", db_engine, if_exists="replace", index=False)

        return db_engine

    except Exception as e:
        print(f"Error initializing database: {e}")
        raise

def create_transaction(
    item_name: str,
    transaction_type: str,
    quantity: int,
    price: float,
    date: Union[str, datetime],
) -> int:
    """
    This function records a transaction of type 'stock_orders' or 'sales' with a specified
    item name, quantity, total price, and transaction date into the 'transactions' table of the database.

    Args:
        item_name (str): The name of the item involved in the transaction.
        transaction_type (str): Either 'stock_orders' or 'sales'.
        quantity (int): Number of units involved in the transaction.
        price (float): Total price of the transaction.
        date (str or datetime): Date of the transaction in ISO 8601 format.

    Returns:
        int: The ID of the newly inserted transaction.

    Raises:
        ValueError: If `transaction_type` is not 'stock_orders' or 'sales'.
        Exception: For other database or execution errors.
    """
    try:
        # Convert datetime to ISO string if necessary
        date_str = date.isoformat() if isinstance(date, datetime) else date

        # Validate transaction type
        if transaction_type not in {"stock_orders", "sales"}:
            raise ValueError("Transaction type must be 'stock_orders' or 'sales'")

        # Prepare transaction record as a single-row DataFrame
        transaction = pd.DataFrame([{
            "item_name": item_name,
            "transaction_type": transaction_type,
            "units": quantity,
            "price": price,
            "transaction_date": date_str,
        }])

        # Insert the record into the database
        transaction.to_sql("transactions", db_engine, if_exists="append", index=False)

        # Fetch and return the ID of the inserted row
        result = pd.read_sql("SELECT last_insert_rowid() as id", db_engine)
        return int(result.iloc[0]["id"])

    except Exception as e:
        print(f"Error creating transaction: {e}")
        raise

def get_all_inventory(as_of_date: str) -> Dict[str, int]:
    """
    Retrieve a snapshot of available inventory as of a specific date.

    This function calculates the net quantity of each item by summing 
    all stock orders and subtracting all sales up to and including the given date.

    Only items with positive stock are included in the result.

    Args:
        as_of_date (str): ISO-formatted date string (YYYY-MM-DD) representing the inventory cutoff.

    Returns:
        Dict[str, int]: A dictionary mapping item names to their current stock levels.
    """
    # Normalize date format to handle both YYYY-MM-DD and ISO format with time
    # Convert YYYY-MM-DD to ISO format with time for proper comparison
    if len(as_of_date) == 10 and 'T' not in as_of_date:
        # Date-only format, add time to ensure it includes the full day
        as_of_date_iso = f"{as_of_date}T23:59:59"
    else:
        as_of_date_iso = as_of_date
    
    # SQL query to compute stock levels per item as of the given date
    query = """
        SELECT
            item_name,
            SUM(CASE
                WHEN transaction_type = 'stock_orders' THEN units
                WHEN transaction_type = 'sales' THEN -units
                ELSE 0
            END) as stock
        FROM transactions
        WHERE item_name IS NOT NULL
        AND transaction_date <= :as_of_date
        GROUP BY item_name
        HAVING stock > 0
    """

    # Execute the query with the normalized date parameter
    result = pd.read_sql(query, db_engine, params={"as_of_date": as_of_date_iso})

    # Convert the result into a dictionary {item_name: stock}
    return dict(zip(result["item_name"], result["stock"]))

def get_stock_level(item_name: str, as_of_date: Union[str, datetime]) -> pd.DataFrame:
    """
    Retrieve the stock level of a specific item as of a given date.

    This function calculates the net stock by summing all 'stock_orders' and 
    subtracting all 'sales' transactions for the specified item up to the given date.

    Args:
        item_name (str): The name of the item to look up.
        as_of_date (str or datetime): The cutoff date (inclusive) for calculating stock.

    Returns:
        pd.DataFrame: A single-row DataFrame with columns 'item_name' and 'current_stock'.
    """
    # Convert date to ISO string format if it's a datetime object
    if isinstance(as_of_date, datetime):
        as_of_date = as_of_date.isoformat()
    
    # Normalize date format to handle both YYYY-MM-DD and ISO format with time
    # Convert YYYY-MM-DD to ISO format with time for proper comparison
    if len(as_of_date) == 10 and 'T' not in as_of_date:
        # Date-only format, add time to ensure it includes the full day
        as_of_date_iso = f"{as_of_date}T23:59:59"
    else:
        as_of_date_iso = as_of_date

    # SQL query to compute net stock level for the item
    stock_query = """
        SELECT
            item_name,
            COALESCE(SUM(CASE
                WHEN transaction_type = 'stock_orders' THEN units
                WHEN transaction_type = 'sales' THEN -units
                ELSE 0
            END), 0) AS current_stock
        FROM transactions
        WHERE item_name = :item_name
        AND transaction_date <= :as_of_date
    """

    # Execute query and return result as a DataFrame
    return pd.read_sql(
        stock_query,
        db_engine,
        params={"item_name": item_name, "as_of_date": as_of_date_iso},
    )

def get_supplier_delivery_date(input_date_str: str, quantity: int) -> str:
    """
    Estimate the supplier delivery date based on the requested order quantity and a starting date.

    Delivery lead time increases with order size:
        - ≤10 units: same day
        - 11–100 units: 1 day
        - 101–1000 units: 4 days
        - >1000 units: 7 days

    Args:
        input_date_str (str): The starting date in ISO format (YYYY-MM-DD).
        quantity (int): The number of units in the order.

    Returns:
        str: Estimated delivery date in ISO format (YYYY-MM-DD).
    """
    # Debug log (comment out in production if needed)
    print(f"FUNC (get_supplier_delivery_date): Calculating for qty {quantity} from date string '{input_date_str}'")

    # Attempt to parse the input date
    try:
        input_date_dt = datetime.fromisoformat(input_date_str.split("T")[0])
    except (ValueError, TypeError):
        # Fallback to current date on format error
        print(f"WARN (get_supplier_delivery_date): Invalid date format '{input_date_str}', using today as base.")
        input_date_dt = datetime.now()

    # Determine delivery delay based on quantity
    if quantity <= 10:
        days = 0
    elif quantity <= 100:
        days = 1
    elif quantity <= 1000:
        days = 4
    else:
        days = 7

    # Add delivery days to the starting date
    delivery_date_dt = input_date_dt + timedelta(days=days)

    # Return formatted delivery date
    return delivery_date_dt.strftime("%Y-%m-%d")

def get_cash_balance(as_of_date: Union[str, datetime]) -> float:
    """
    Calculate the current cash balance as of a specified date.

    The balance is computed by subtracting total stock purchase costs ('stock_orders')
    from total revenue ('sales') recorded in the transactions table up to the given date.

    Args:
        as_of_date (str or datetime): The cutoff date (inclusive) in ISO format or as a datetime object.

    Returns:
        float: Net cash balance as of the given date. Returns 0.0 if no transactions exist or an error occurs.
    """
    try:
        # Convert date to ISO format if it's a datetime object
        if isinstance(as_of_date, datetime):
            as_of_date = as_of_date.isoformat()

        # Query all transactions on or before the specified date
        transactions = pd.read_sql(
            "SELECT * FROM transactions WHERE transaction_date <= :as_of_date",
            db_engine,
            params={"as_of_date": as_of_date},
        )

        # Compute the difference between sales and stock purchases
        if not transactions.empty:
            total_sales = transactions.loc[transactions["transaction_type"] == "sales", "price"].sum()
            total_purchases = transactions.loc[transactions["transaction_type"] == "stock_orders", "price"].sum()
            return float(total_sales - total_purchases)

        return 0.0

    except Exception as e:
        print(f"Error getting cash balance: {e}")
        return 0.0


def generate_financial_report(as_of_date: Union[str, datetime]) -> Dict:
    """
    Generate a complete financial report for the company as of a specific date.

    This includes:
    - Cash balance
    - Inventory valuation
    - Combined asset total
    - Itemized inventory breakdown
    - Top 5 best-selling products

    Args:
        as_of_date (str or datetime): The date (inclusive) for which to generate the report.

    Returns:
        Dict: A dictionary containing the financial report fields:
            - 'as_of_date': The date of the report
            - 'cash_balance': Total cash available
            - 'inventory_value': Total value of inventory
            - 'total_assets': Combined cash and inventory value
            - 'inventory_summary': List of items with stock and valuation details
            - 'top_selling_products': List of top 5 products by revenue
    """
    # Normalize date input
    if isinstance(as_of_date, datetime):
        as_of_date = as_of_date.isoformat()

    # Get current cash balance
    cash = get_cash_balance(as_of_date)

    # Get current inventory snapshot
    inventory_df = pd.read_sql("SELECT * FROM inventory", db_engine)
    inventory_value = 0.0
    inventory_summary = []

    # Compute total inventory value and summary by item
    for _, item in inventory_df.iterrows():
        stock_info = get_stock_level(item["item_name"], as_of_date)
        stock = stock_info["current_stock"].iloc[0]
        item_value = stock * item["unit_price"]
        inventory_value += item_value

        inventory_summary.append({
            "item_name": item["item_name"],
            "stock": stock,
            "unit_price": item["unit_price"],
            "value": item_value,
        })

    # Identify top-selling products by revenue
    top_sales_query = """
        SELECT item_name, SUM(units) as total_units, SUM(price) as total_revenue
        FROM transactions
        WHERE transaction_type = 'sales' AND transaction_date <= :date
        GROUP BY item_name
        ORDER BY total_revenue DESC
        LIMIT 5
    """
    top_sales = pd.read_sql(top_sales_query, db_engine, params={"date": as_of_date})
    top_selling_products = top_sales.to_dict(orient="records")

    return {
        "as_of_date": as_of_date,
        "cash_balance": cash,
        "inventory_value": inventory_value,
        "total_assets": cash + inventory_value,
        "inventory_summary": inventory_summary,
        "top_selling_products": top_selling_products,
    }


def search_quote_history(search_terms: List[str], limit: int = 5) -> List[Dict]:
    """
    Retrieve a list of historical quotes that match any of the provided search terms.

    The function searches both the original customer request (from `quote_requests`) and
    the explanation for the quote (from `quotes`) for each keyword. Results are sorted by
    most recent order date and limited by the `limit` parameter.

    Args:
        search_terms (List[str]): List of terms to match against customer requests and explanations.
        limit (int, optional): Maximum number of quote records to return. Default is 5.

    Returns:
        List[Dict]: A list of matching quotes, each represented as a dictionary with fields:
            - original_request
            - total_amount
            - quote_explanation
            - job_type
            - order_size
            - event_type
            - order_date
    """
    conditions = []
    params = {}

    # Build SQL WHERE clause using LIKE filters for each search term
    for i, term in enumerate(search_terms):
        param_name = f"term_{i}"
        conditions.append(
            f"(LOWER(qr.response) LIKE :{param_name} OR "
            f"LOWER(q.quote_explanation) LIKE :{param_name})"
        )
        params[param_name] = f"%{term.lower()}%"

    # Combine conditions; fallback to always-true if no terms provided
    where_clause = " AND ".join(conditions) if conditions else "1=1"

    # Final SQL query to join quotes with quote_requests
    query = f"""
        SELECT
            qr.response AS original_request,
            q.total_amount,
            q.quote_explanation,
            q.job_type,
            q.order_size,
            q.event_type,
            q.order_date
        FROM quotes q
        JOIN quote_requests qr ON q.request_id = qr.id
        WHERE {where_clause}
        ORDER BY q.order_date DESC
        LIMIT {limit}
    """

    # Execute parameterized query
    with db_engine.connect() as conn:
        result = conn.execute(text(query), params)
        # Convert SQLAlchemy Row objects to dictionaries
        return [dict(row._mapping) for row in result]

########################
########################
########################
# YOUR MULTI AGENT STARTS HERE
########################
########################
########################


# Set up and load your env parameters for CrewAI

# Load environment variables
load_dotenv()

# Verify OpenAI API key is set (CrewAI will use it from environment)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not found in environment variables. Please check your .env file.")

# Optional: Set model name (CrewAI defaults to gpt-4 if not specified)
# You can set OPENAI_MODEL in .env file or use default
os.environ.setdefault("OPENAI_MODEL", os.getenv("OPENAI_MODEL", "gpt-4"))

"""Set up tools for your agents to use, these should be methods that combine the database functions above
 and apply criteria to them to ensure that the flow of the system is correct. Use CrewAI framework for your tools."""


# Tools for inventory agent - Converted to CrewAI format

@tool
def check_stock_level(item_name: str, as_of_date: str) -> str:
    """
    Check the current stock level of a specific item as of a given date.
    
    Args:
        item_name: The name of the item to check
        as_of_date: Date in ISO format YYYY-MM-DD
    
    Returns:
        String containing stock level information including item name and current stock count
    """
    stock_df = get_stock_level(item_name, as_of_date)
    stock = int(stock_df["current_stock"].iloc[0]) if not stock_df.empty else 0
    return f"Item: {item_name}, Current Stock: {stock} (as of {as_of_date})"

@tool
def get_all_inventory_items(as_of_date: str) -> str:
    """
    Get all inventory items with their stock levels as of a given date.
    Only returns items with positive stock.
    
    Args:
        as_of_date: Date in ISO format YYYY-MM-DD
    
    Returns:
        String representation of dictionary mapping item names to their stock levels
    """
    inventory = get_all_inventory(as_of_date)
    if not inventory:
        return f"No inventory items available as of {as_of_date}"
    
    inventory_str = "\n".join([f"{item}: {qty} units" for item, qty in inventory.items()])
    return f"Inventory as of {as_of_date}:\n{inventory_str}"


# Tools for quoting agent - Converted to CrewAI format

@tool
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
    
    results = search_quote_history(terms_list, limit)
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


# Tools for ordering agent - Converted to CrewAI format

@tool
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
        transaction_id = create_transaction(
            item_name=item_name,
            transaction_type=normalized_type,
            quantity=quantity,
            price=price,
            date=date
        )
        return f"Successfully created {normalized_type} transaction (ID: {transaction_id}) for {item_name}: {quantity} units at ${price:.2f} on {date}"
    except Exception as e:
        return f"Error creating transaction: {str(e)}"

@tool
def get_cash_balance_info(as_of_date: str) -> str:
    """
    Get the current cash balance as of a given date.
    Calculated as total sales revenue minus total stock purchase costs.
    
    Args:
        as_of_date: Date in ISO format YYYY-MM-DD
    
    Returns:
        String containing cash balance amount and the date
    """
    balance = get_cash_balance(as_of_date)
    return f"Cash balance as of {as_of_date}: ${balance:.2f}"

@tool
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
    delivery_date = get_supplier_delivery_date(input_date, quantity)
    return f"Estimated delivery date for {quantity} units (ordered on {input_date}): {delivery_date}"


# Set up CrewAI agents, tasks, and crew

# Inventory Agent - Handles inventory queries and stock level checks
inventory_agent = Agent(
    role='Inventory Manager',
    goal='Check stock levels for specific items and provide comprehensive inventory information to help determine availability of items for orders',
    backstory="""You are an expert inventory management specialist with years of experience 
    tracking stock levels and managing warehouse operations. You excel at providing accurate, 
    real-time inventory data and helping determine item availability for customer orders. 
    You always format dates as YYYY-MM-DD (ISO format).""",
    tools=[check_stock_level, get_all_inventory_items],
    verbose=True,
    allow_delegation=False
)

# Quoting Agent - Handles quote generation and historical quote searches
quoting_agent = Agent(
    role='Quote Specialist',
    goal='Search historical quotes to find similar past orders and help generate accurate quotes based on historical data',
    backstory="""You are a seasoned sales and pricing specialist with deep knowledge of 
    historical quotes and pricing patterns. You excel at finding relevant past orders that 
    match customer requirements and using that information to inform pricing decisions. 
    Your analysis helps ensure competitive and accurate quotes.""",
    tools=[search_historical_quotes],
    verbose=True,
    allow_delegation=False
)

# Ordering Agent - Handles order transactions, cash management, and delivery estimates
ordering_agent = Agent(
    role='Order Processor',
    goal='Create transactions for stock orders and sales, manage cash balance, and calculate delivery dates',
    backstory="""You are a meticulous order processing specialist responsible for managing 
    all transactions. You always check cash balance before making purchase decisions and 
    ensure the company has sufficient funds. You calculate accurate delivery dates and 
    record all sales transactions when orders are fulfilled. You format dates as YYYY-MM-DD (ISO format).""",
    tools=[create_order_transaction, get_cash_balance_info, check_delivery_date],
    verbose=True,
    allow_delegation=False
)

# Orchestration Agent - Coordinates between all specialized agents
orchestration_agent = Agent(
    role='Operations Coordinator',
    goal='Coordinate customer requests across specialized agents and synthesize results into comprehensive responses',
    backstory="""You are an experienced operations coordinator managing a multi-agent 
    inventory management system. You coordinate three specialized agents: Inventory Manager 
    (checks stock levels), Quote Specialist (searches historical quotes), and Order Processor 
    (creates transactions and manages cash). Your responsibilities include routing customer 
    requests to appropriate agents, coordinating multi-step workflows, and ensuring proper 
    workflow: check inventory → generate quote → process order. You maintain context across 
    agent interactions and always ensure agents have the correct date format (YYYY-MM-DD) 
    and required parameters.""",
    tools=[check_stock_level, get_all_inventory_items, search_historical_quotes, 
           create_order_transaction, get_cash_balance_info, check_delivery_date],
    verbose=True,
    allow_delegation=True
)


# Create tasks for the crew
def create_orchestration_task(request: str) -> Task:
    """
    Create a task for the orchestration agent to process a customer request.
    
    Args:
        request: The customer request string
    
    Returns:
        Task object for the crew
    """
    return Task(
        description=f"""Process the following customer request: {request}
        
        IMPORTANT: Extract the date from the request (it will be in the format "Date of request: YYYY-MM-DD"). 
        Use this date for ALL tool calls that require a date parameter (as_of_date, date, input_date).
        
        Your task is to:
        1. Extract the request date from the customer request
        2. Understand the customer's requirements
        3. Check inventory availability if items are requested (use the extracted date for as_of_date parameter)
        4. Search historical quotes for pricing guidance if needed
        5. Generate an appropriate quote or response
        6. Process any orders if the customer accepts (use the extracted date for date parameter)
        7. Provide a comprehensive response to the customer
        
        When calling tools, ALWAYS provide ALL required parameters:
        - check_stock_level requires: item_name (string) and as_of_date (string in YYYY-MM-DD format)
        - get_all_inventory_items requires: as_of_date (string in YYYY-MM-DD format)
        - get_cash_balance_info requires: as_of_date (string in YYYY-MM-DD format)
        - create_order_transaction requires: item_name, transaction_type, quantity, price, date (all as strings/numbers)
        - check_delivery_date requires: input_date (string in YYYY-MM-DD format) and quantity (integer)
        
        Use the appropriate tools and coordinate with other agents as needed.
        Always format dates as YYYY-MM-DD (ISO format).""",
        agent=orchestration_agent,
        expected_output="A comprehensive response to the customer request, including inventory checks, quotes, and any actions taken."
    )

# Create the crew
def create_inventory_crew() -> Crew:
    """
    Create a CrewAI crew with all agents and their tasks.
    
    Returns:
        Crew object ready to execute tasks
    """
    return Crew(
        agents=[inventory_agent, quoting_agent, ordering_agent, orchestration_agent],
        tasks=[],  # Tasks will be created dynamically for each request
        verbose=True,
        process="sequential"  # Process tasks sequentially
    )

# Run your test scenarios by writing them here. Make sure to keep track of them.

def run_test_scenarios(quote_index=None):
    """
    Run test scenarios for quote requests.
    
    Args:
        quote_index (int, optional): If provided, process only the quote at this index (0-based).
                                     If None, process all quotes.
    """
    
    print("Initializing Database...")
    init_database(db_engine)
    try:
        quote_requests_sample = pd.read_csv("quote_requests_sample.csv")
        quote_requests_sample["request_date"] = pd.to_datetime(
            quote_requests_sample["request_date"], format="%m/%d/%y", errors="coerce"
        )
        quote_requests_sample.dropna(subset=["request_date"], inplace=True)
        quote_requests_sample = quote_requests_sample.sort_values("request_date")
        quote_requests_sample = quote_requests_sample.reset_index(drop=True)
    except Exception as e:
        print(f"FATAL: Error loading test data: {e}")
        return
    
    # If quote_index is specified, filter to that specific quote
    if quote_index is not None:
        total_quotes = len(quote_requests_sample)
        if quote_index < 0 or quote_index >= total_quotes:
            print(f"ERROR: Quote index {quote_index} is out of range.")
            print(f"Valid range: 0 to {total_quotes - 1}")
            print(f"\nAvailable quotes:")
            for i, row in quote_requests_sample.iterrows():
                print(f"  [{i}] {row['job']} - {row['event']} ({row['request_date'].strftime('%Y-%m-%d')})")
            return
        
        quote_requests_sample = quote_requests_sample.iloc[[quote_index]]
        print(f"[INFO] Processing quote index {quote_index} only (out of {total_quotes} total quotes)")

    #quote_requests_sample = pd.read_csv("quote_requests_sample.csv")

    # Sort by date
    #quote_requests_sample["request_date"] = pd.to_datetime(
    #    quote_requests_sample["request_date"]
    #)
    #quote_requests_sample = quote_requests_sample.sort_values("request_date")

    # Get initial state
    initial_date = quote_requests_sample["request_date"].min().strftime("%Y-%m-%d")
    report = generate_financial_report(initial_date)
    current_cash = report["cash_balance"]
    current_inventory = report["inventory_value"]

  

    results = []
    for idx, row in quote_requests_sample.iterrows():
        request_date = row["request_date"].strftime("%Y-%m-%d")

        print(f"\n=== Request {idx+1} ===")
        print(f"Context: {row['job']} organizing {row['event']}")
        print(f"Request Date: {request_date}")
        print(f"Cash Balance: ${current_cash:.2f}")
        print(f"Inventory Value: ${current_inventory:.2f}")

        # Process request
        request_with_date = f"{row['request']} (Date of request: {request_date})"

        # Create task and crew for this request
        try:
            task = create_orchestration_task(request_with_date)
            crew = Crew(
                agents=[inventory_agent, quoting_agent, ordering_agent, orchestration_agent],
                tasks=[task],
                verbose=True,
                process="sequential"
            )
            
            # Execute the crew
            print(f"\n[INFO] Executing crew for request {idx+1}...")
            print(f"[INFO] This may take 30-120 seconds depending on API response time...")
            result = crew.kickoff()
            
            # Extract response from CrewAI result
            if hasattr(result, 'raw'):
                response = result.raw
            elif hasattr(result, 'output'):
                response = result.output
            else:
                response = str(result)
            
            print(f"\n[SUCCESS] Crew execution completed")
            print(f"  - Response length: {len(str(response))} chars")
            
        except KeyboardInterrupt:
            print(f"\n{'='*60}")
            print("⚠️  EXECUTION INTERRUPTED BY USER")
            print(f"{'='*60}")
            print("\nThe script was interrupted (Ctrl+C) while processing request {idx+1}.")
            print("\nPossible reasons:")
            print("  • API call was taking too long")
            print("  • User manually interrupted the process")
            print("\nWhat happened:")
            print(f"  • Successfully processed: {idx} request(s)")
            print(f"  • Interrupted during: Request {idx+1}")
            print(f"  • Request date: {request_date}")
            print("\nTo continue:")
            print("  • Re-run the script - it will process all requests from the beginning")
            print("  • Or wait longer for API responses (they can take 30-120 seconds)")
            print(f"{'='*60}\n")
            response = f"Execution interrupted by user during request {idx+1}"
            # Save partial results before exiting
            if results:
                pd.DataFrame(results).to_csv("test_results.csv", index=False)
                print(f"[INFO] Partial results saved to test_results.csv")
            raise  # Re-raise to exit gracefully
            
        except Exception as e:
            error_type = type(e).__name__
            error_msg = str(e)
            
            print(f"\n{'='*60}")
            print("❌ CREW EXECUTION ERROR")
            print(f"{'='*60}")
            print(f"\nError Type: {error_type}")
            print(f"Error Message: {error_msg}")
            
            # Provide helpful context based on error type
            if "API" in error_type or "openai" in error_msg.lower() or "api" in error_msg.lower():
                print("\n🔍 This appears to be an API-related error.")
                print("\nPossible causes:")
                print("  • Invalid or missing OPENAI_API_KEY in .env file")
                print("  • API rate limit exceeded")
                print("  • Network connectivity issues")
                print("  • Invalid model name in OPENAI_MODEL")
                print("\nSolutions:")
                print("  • Check your .env file has a valid OPENAI_API_KEY")
                print("  • Verify your API key has sufficient credits")
                print("  • Check your internet connection")
                print("  • Wait a few minutes if rate limited, then retry")
                
            elif "validation" in error_msg.lower() or "ValidationError" in error_type:
                print("\n🔍 This appears to be a validation error.")
                print("\nPossible causes:")
                print("  • Tool parameters not provided correctly by agent")
                print("  • Date format issues (should be YYYY-MM-DD)")
                print("  • Missing required parameters in tool calls")
                print("\nSolutions:")
                print("  • Check that dates are in YYYY-MM-DD format")
                print("  • Review tool definitions in project_starter.py")
                print("  • This may be a CrewAI 0.1.32 compatibility issue")
                
            elif "timeout" in error_msg.lower() or "Timeout" in error_type:
                print("\n🔍 This appears to be a timeout error.")
                print("\nPossible causes:")
                print("  • API response taking too long")
                print("  • Network connectivity issues")
                print("\nSolutions:")
                print("  • Retry the request")
                print("  • Check your internet connection")
                print("  • Consider using a faster model (e.g., gpt-4o-mini)")
                
            else:
                print("\n🔍 General error occurred during crew execution.")
                print("\nTroubleshooting steps:")
                print("  1. Check the error message above for specific details")
                print("  2. Verify all dependencies are installed: pip install -r requirements.txt")
                print("  3. Ensure database files are accessible")
                print("  4. Check that CSV files (quote_requests.csv, quotes.csv) exist")
            
            print(f"\nRequest that failed:")
            print(f"  • Request ID: {idx+1}")
            print(f"  • Request Date: {request_date}")
            print(f"  • Request: {row['request'][:100]}...")
            
            print(f"\n{'='*60}\n")
            
            # Optionally print full traceback in debug mode
            import os
            if os.getenv("DEBUG", "false").lower() == "true":
                import traceback
                print("[DEBUG MODE] Full traceback:")
                traceback.print_exc()
            
            response = f"Error processing request: {error_type}: {error_msg}"

        # Update state
        report = generate_financial_report(request_date)
        current_cash = report["cash_balance"]
        current_inventory = report["inventory_value"]

        print(f"\nResponse: {response}")
        print(f"Updated Cash: ${current_cash:.2f}")
        print(f"Updated Inventory: ${current_inventory:.2f}")

        results.append(
            {
                "request_id": idx + 1,
                "request_date": request_date,
                "cash_balance": current_cash,
                "inventory_value": current_inventory,
                "response": response,
            }
        )

        time.sleep(1)

    # Final report
    final_date = quote_requests_sample["request_date"].max().strftime("%Y-%m-%d")
    final_report = generate_financial_report(final_date)
    print("\n===== FINAL FINANCIAL REPORT =====")
    print(f"Final Cash: ${final_report['cash_balance']:.2f}")
    print(f"Final Inventory: ${final_report['inventory_value']:.2f}")
    
    if quote_index is not None:
        print(f"\n[INFO] Processed 1 quote (index {quote_index})")
    else:
        print(f"\n[INFO] Processed {len(results)} quotes")

    # Save results
    pd.DataFrame(results).to_csv("test_results.csv", index=False)
    return results


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Run inventory management agent scenarios',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python project_starter.py              # Process all quotes
  python project_starter.py --quote 0    # Process first quote (index 0)
  python project_starter.py --quote 5    # Process 6th quote (index 5)
  python project_starter.py -q 2         # Process 3rd quote (index 2)
        """
    )
    parser.add_argument(
        '-q', '--quote',
        type=int,
        default=None,
        metavar='INDEX',
        help='Process only the quote at the specified index (0-based). If not specified, processes all quotes.'
    )
    
    args = parser.parse_args()
    
    try:
        results = run_test_scenarios(quote_index=args.quote)
        print("\n" + "="*60)
        print("✅ SCRIPT COMPLETED SUCCESSFULLY")
        print("="*60)
        print(f"\nProcessed {len(results)} customer requests")
        print("Results saved to: test_results.csv")
        
    except KeyboardInterrupt:
        print("\n\n" + "="*60)
        print("⚠️  SCRIPT INTERRUPTED BY USER")
        print("="*60)
        print("\nThe script was stopped before completion.")
        print("\nNote: Partial results may have been saved to test_results.csv")
        print("\nTo resume:")
        print("  • Re-run the script: python3 project_starter.py")
        print("  • The script will process all requests from the beginning")
        print("="*60 + "\n")
        sys.exit(130)  # Standard exit code for Ctrl+C
        
    except Exception as e:
        print("\n\n" + "="*60)
        print("❌ FATAL ERROR")
        print("="*60)
        print(f"\nError Type: {type(e).__name__}")
        print(f"Error Message: {str(e)}")
        print("\nThis error occurred before processing could begin.")
        print("\nCommon causes:")
        print("  • Missing .env file or OPENAI_API_KEY")
        print("  • Missing CSV files (quote_requests.csv, quotes.csv, quote_requests_sample.csv)")
        print("  • Database initialization failure")
        print("  • Import errors (missing dependencies)")
        print("\nTroubleshooting:")
        print("  1. Run: python3 test_crewai.py (to verify setup)")
        print("  2. Check that all required files exist")
        print("  3. Verify dependencies: pip install -r requirements.txt")
        print("  4. Check .env file has valid OPENAI_API_KEY")
        print("="*60 + "\n")
        
        # Enable full traceback in debug mode
        import os
        if os.getenv("DEBUG", "false").lower() == "true":
            import traceback
            print("[DEBUG MODE] Full traceback:")
            traceback.print_exc()
        
        sys.exit(1)