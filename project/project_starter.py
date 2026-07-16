from urllib import response

import pandas as pd
import numpy as np
import os
import time
import dotenv
import ast
from sqlalchemy.sql import text
from datetime import datetime, timedelta
from typing import Dict, List, Union
from sqlalchemy import create_engine, Engine
#from pathlib import Path
from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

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
    {"item_name": "poster paper", "category": "large_format", "unit_price": 1.00},
    {"item_name": "Rolls of banner paper (36-inch width)", "category": "large_format", "unit_price": 2.50},

    # Specialty papers
    {"item_name": "100 lb cover stock",               "category": "specialty",    "unit_price": 0.50},
    {"item_name": "80 lb text paper",                 "category": "specialty",    "unit_price": 0.40},
    {"item_name": "250 gsm cardstock",                "category": "specialty",    "unit_price": 0.30},
    {"item_name": "220 gsm poster paper",             "category": "specialty",    "unit_price": 0.35},
]

class RequestedItem(BaseModel):
    item_name: str
    quantity: int


class CustomerRequest(BaseModel):
    request_date: str
    delivery_date: str | None = None
    items: list[RequestedItem]


class InventoryCheckResult(BaseModel):
    customer_item: str
    item: str
    requested: int
    available: int
    in_stock: bool
    supplier_eta: str | None = None


class InventoryAgentResult(BaseModel):
    request_date: str
    available_items: list[str]
    availability_results: list[InventoryCheckResult]
    all_available: bool


class QuoteLineItem(BaseModel):
    item: str
    unit_price: float
    quantity: int
    subtotal: float
    discount: float
    final_price: float


class QuoteAgentResult(BaseModel):
    total_price: float
    quote_details: list[QuoteLineItem]


class SaleRecord(BaseModel):
    item_name: str
    quantity: int
    total_price: float
    transaction_id: int


class SalesAgentResult(BaseModel):
    sales: list[SaleRecord]
    financial_report: dict

dotenv.load_dotenv("../config.env")



print("OPENAI_API_KEY loaded:", bool(os.getenv("OPENAI_API_KEY")))
print("OPENAI_BASE_URL:", os.getenv("OPENAI_BASE_URL"))
print("Current working directory:", os.getcwd())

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

    # Execute the query with the date parameter
    result = pd.read_sql(query, db_engine, params={"as_of_date": as_of_date})

    # Convert the result into a dictionary {item_name: stock}
    return dict(zip(result["item_name"], result["stock"]))

def get_unit_price(item_name: str) -> float:
    """
    Returns the unit price of an inventory item.
    """

    query = """
        SELECT unit_price
        FROM inventory
        WHERE item_name = :item_name
    """

    result = pd.read_sql(
        query,
        db_engine,
        params={"item_name": item_name},
    )

    if result.empty:
        return 0.0

    return float(result.iloc[0]["unit_price"])

def unit_price_tool(item_name: str) -> float:
    """
    Quote Agent Tool

    Returns the unit price for an inventory item.
    """

    return get_unit_price(item_name)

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
        params={"item_name": item_name, "as_of_date": as_of_date},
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
    #print(f"FUNC (get_supplier_delivery_date): Calculating for qty {quantity} from date string '{input_date_str}'")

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
        return [dict(row._mapping) for row in result]

########################
########################
########################
# YOUR MULTI AGENT STARTS HERE
########################
########################
########################


# Set up and load your env parameters and instantiate your model.


"""Set up tools for your agents to use, these should be methods that combine the database functions above
 and apply criteria to them to ensure that the flow of the system is correct."""


# Tools for inventory agent
from datetime import datetime

def inventory_lookup_tool(item_name: str, request_date: str) -> dict:
    """
    Inventory Agent Tool

    Checks whether an item exists in inventory and returns
    its stock level.
    """

    stock_df = get_stock_level(item_name, request_date)

    if stock_df.empty:
        return {
            "available": False,
            "item_name": item_name,
            "current_stock": 0
        }

    stock = int(stock_df.iloc[0]["current_stock"])

    return {
        "available": stock > 0,
        "item_name": item_name,
        "current_stock": stock
    }


def inventory_snapshot_tool(request_date: str) -> dict:
    """
    Inventory Agent Tool

    Returns all inventory currently available.
    """

    return get_all_inventory(request_date)

def available_inventory_items(request_date: str) -> list[str]:
    """
    Returns a list of inventory item names.
    """

    inventory = get_all_inventory(request_date)

    return list(inventory.keys())

def normalize_item_name(customer_item: str) -> str:
    customer_item = customer_item.lower()

    if "cardstock" in customer_item:
        return "Cardstock"

    if "colored paper" in customer_item:
        return "Colored paper"

    if "glossy" in customer_item and "a4" in customer_item:
        return "A4 paper"

    if "glossy paper" in customer_item:
        return "Glossy paper"
    
    if "flyer" in customer_item:
        return "80 lb text paper"
    
    if "poster" in customer_item:
        return "Large poster paper (24x36 inches)"
    
    if "ticket" in customer_item:
        return "Invitation cards"
    
    if "banner" in customer_item:
        return "Banner paper"

    return customer_item.title()

# Future enhancement:
# Use LLM-based semantic product matching.
def match_inventory_item(
    customer_item: str,
    inventory_items: list[str]
) -> str:
    """
    Uses the LLM to find the closest inventory item.
    """

    prompt = f"""
Customer requested:

{customer_item}

Available inventory:

{inventory_items}

Return ONLY the single best matching inventory item name.

If no reasonable match exists, return NONE.
"""

    result = model.request_sync(prompt)

    return result.output.strip()

def supplier_eta_tool(request_date: str, quantity: int) -> str:
    """
    Inventory Agent Tool

    Estimates supplier delivery date.
    """

    return get_supplier_delivery_date(request_date, quantity)

# Tools for quoting agent
def quote_history_tool(search_terms: list) -> list:
    """
    Quote Agent Tool

    Searches historical quotes to help generate
    consistent pricing.
    """
    return search_quote_history(search_terms)


def cash_balance_tool(request_date: str) -> float:
    """
    Quote Agent Tool

    Returns the company's available cash balance.
    """
    return get_cash_balance(request_date)


def calculate_discount_tool(quantity: int) -> float:
    """
    Quote Agent Tool

    Applies simple bulk discounts.
    """

    if quantity >= 10000:
        return 0.15

    if quantity >= 5000:
        return 0.10

    if quantity >= 1000:
        return 0.05

    return 0.0

# Tools for ordering agent
def process_sale_tool(
    item_name: str,
    quantity: int,
    total_price: float,
    request_date: str
) -> dict:

    """
    Sales Agent Tool

    Records a completed sales transaction.
    """

    transaction_id = create_transaction(
        item_name=item_name,
        transaction_type="sales",
        quantity=quantity,
        price=total_price,
        date=request_date,
    )

    return {
        "success": True,
        "transaction_id": transaction_id
    }


def financial_report_tool(request_date: str) -> dict:
    """
    Sales Agent Tool

    Returns the current financial report.
    """

    return generate_financial_report(request_date)

provider = OpenAIProvider(
    base_url=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("OPENAI_API_KEY"),
)

model = OpenAIChatModel(
    "gpt-4.1-mini",
    provider=provider,
)
request_parser_agent = Agent(
    model=model,
    output_type=CustomerRequest,
    system_prompt="""
    You are Beaver's Choice Paper Company's AI request parser.

    Your ONLY responsibility is to convert the customer's request into a CustomerRequest object.

    Rules:

    - Extract EVERY requested item.
    - Never invent quantities.
    - Never estimate quantities.
    - Preserve quantities exactly as written.
    - Preserve delivery dates exactly.
    - Return every requested item in the items list.
    - Do not answer the customer.
    - Do not explain anything.
    - Return only structured data matching the CustomerRequest schema.

    """
)

class InventoryAgent:
    """
    Handles all inventory-related operations.
    """

    def check_inventory(self, parsed_request: CustomerRequest) -> InventoryAgentResult:

        availability_results = []

        for item in parsed_request.items:

            normalized_name = normalize_item_name(item.item_name)

            stock = inventory_lookup_tool(
                normalized_name,
                parsed_request.request_date
            )

            supplier_eta = None
            if stock["current_stock"] < item.quantity:
                supplier_eta = supplier_eta_tool(
                    parsed_request.request_date,
                    item.quantity
                )

            availability_results.append(
                InventoryCheckResult(
                    customer_item=item.item_name,
                    item=normalized_name,
                    requested=item.quantity,
                    available=stock["current_stock"],
                    in_stock=stock["current_stock"] >= item.quantity,
                    supplier_eta=supplier_eta,
                )
            )

        return InventoryAgentResult(
            request_date=parsed_request.request_date,
            available_items=available_inventory_items(parsed_request.request_date),
            availability_results=availability_results,
            all_available=all(item.in_stock for item in availability_results),
        )


inventory_agent = InventoryAgent()

class QuoteAgent:
    """
    Handles all pricing and quotation operations.
    """

    def generate_quote(self, inventory_result: InventoryAgentResult) -> QuoteAgentResult:
        total_price = 0
        quote_details = []

        for result in inventory_result.availability_results:
            quantity = result.requested

            unit_price = unit_price_tool(result.item)
            subtotal = unit_price * quantity

            discount = calculate_discount_tool(quantity)
            final_price = subtotal * (1 - discount)

            total_price += final_price

            quote_details.append(
                QuoteLineItem(
                    item=result.item,
                    unit_price=unit_price,
                    quantity=quantity,
                    subtotal=subtotal,
                    discount=discount,
                    final_price=final_price,
                )
            )

        return QuoteAgentResult(
            total_price=total_price,
            quote_details=quote_details,
        )


quote_agent = QuoteAgent()

class SalesAgent:
    """
    Handles all sales processing and financial updates.
    """

    def process_order(
        self,
        quote_result: QuoteAgentResult,
        request_date: str,
    ) -> SalesAgentResult:
        sales = []

        for quote in quote_result.quote_details:

            transaction = process_sale_tool(
                item_name=quote.item,
                quantity=quote.quantity,
                total_price=quote.final_price,
                request_date=request_date,
            )

            sales.append(
                SaleRecord(
                    item_name=quote.item,
                    quantity=quote.quantity,
                    total_price=quote.final_price,
                    transaction_id=transaction["transaction_id"],
                )
            )

        return SalesAgentResult(
            sales=sales,
            financial_report=financial_report_tool(request_date),
        )


sales_agent = SalesAgent()

# Run your test scenarios by writing them here. Make sure to keep track of them.


def call_your_multi_agent_system(request: str):
    """
    Entry point for multi-agent system.
    """
    parsed_request = request_parser_agent.run_sync(request).output
    inventory_result = inventory_agent.check_inventory(parsed_request)

    print("\n----- Parsed Request -----")
    print(parsed_request)

    print("\n----- Inventory Check -----")

    print("\nAvailable Inventory Items:")
    print(inventory_result.available_items)

    for result in inventory_result.availability_results:
        print(f"\nCustomer Requested: {result.customer_item}")
        print(f"Matched Inventory: {result.item}")

        stock = {
            "available": result.available > 0,
            "current_stock": result.available,
            "item_name": result.item,
        }
        print(f"Stock Status: {stock}")

    print("\n----- Availability Summary -----")
    for result in inventory_result.availability_results:
        print(result.model_dump())

    print(f"\nCan fulfill all requests: {inventory_result.all_available}")
    available_items = [
        item
        for item in inventory_result.availability_results
        if item.in_stock
    ]

    unavailable_items = [
        item
        for item in inventory_result.availability_results
        if not item.in_stock
    ]
    response = []

    if available_items:

        partial_inventory_result = InventoryAgentResult(
            request_date=inventory_result.request_date,
            available_items=inventory_result.available_items,
            availability_results=available_items,
            all_available=len(unavailable_items) == 0,
        )

        quote_result = quote_agent.generate_quote(partial_inventory_result)
        sales_agent.process_order(
            quote_result,
            parsed_request.request_date,
        )

        print("\n----- Quote -----")

        for result in quote_result.quote_details:
            print(
                f"{result.item}\n "
                f"Unit Price: ${result.unit_price:.2f}\n "
                f"Quantity: {result.quantity}\n "
                f"Subtotal: ${result.subtotal:.2f}\n"
                f"Discount: {result.discount * 100:.0f}%\n"
                f"Final: ${result.final_price:.2f}\n"
            )

        print(f"Total Quote: ${quote_result.total_price:.2f}")

        response.append("Order received successfully!")
        response.append("")
        response.append("Items accepted:")

        for quote_item, inventory_item in zip(
            quote_result.quote_details,
            available_items,
        ):
            response.append(
                f"- {inventory_item.customer_item} "
                f"({quote_item.quantity}) : "
                f"${quote_item.final_price:.2f}"
            )

        response.append("")
        response.append(
            f"Total Quote: ${quote_result.total_price:.2f}"
        )

        response.append(
            f"Requested Delivery Date: {parsed_request.delivery_date}"
        )   

    # Add unavailable items to the same customer response
    if unavailable_items:

        print("\n----- Unable to Fulfill Order -----")

        if response:
            response.append("")
            response.append("The following items are currently unavailable:")

        else:
            response.append("Some requested items are currently unavailable.")

        for item in unavailable_items:

            print(
                f"Item: {item.item}\n"
                f"Requested: {item.requested}\n"
                f"Available: {item.available}\n"
                f"Estimated Supplier Delivery: {item.supplier_eta}\n"
            )

            response.append(
                f"- {item.customer_item}\n"
                f"  Requested: {item.requested}\n"
                f"  Available: {item.available}\n"
                f"  Expected Replenishment: {item.supplier_eta}"
            )

        response.append("")
        response.append(
            "You may place a new order for these items after they are replenished."
        )

    return "\n".join(response)
def run_test_scenarios():
    
    print("Initializing Database...")
    init_database(db_engine)
    try:
        quote_requests_sample = pd.read_csv("quote_requests_sample.csv")
        quote_requests_sample["request_date"] = pd.to_datetime(
            quote_requests_sample["request_date"], format="%m/%d/%y", errors="coerce"
        )
        quote_requests_sample.dropna(subset=["request_date"], inplace=True)
        quote_requests_sample = quote_requests_sample.sort_values("request_date")
    except Exception as e:
        print(f"FATAL: Error loading test data: {e}")
        return
    print("\n===== AVAILABLE INVENTORY =====")
    print(get_all_inventory("2025-04-01"))
    print()
    # Get initial state
    initial_date = quote_requests_sample["request_date"].min().strftime("%Y-%m-%d")
    report = generate_financial_report(initial_date)
    current_cash = report["cash_balance"]
    current_inventory = report["inventory_value"]

    ############
    ############
    ############
    # INITIALIZE YOUR MULTI AGENT SYSTEM HERE
    ############
    ############
    ############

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

        ############
        ############
        ############
        # USE YOUR MULTI AGENT SYSTEM TO HANDLE THE REQUEST
        ############
        ############
        ############

        response = call_your_multi_agent_system(request_with_date)

        # Update state
        report = generate_financial_report(request_date)
        current_cash = report["cash_balance"]
        current_inventory = report["inventory_value"]

        print(f"Response: {response}")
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

    # Save results
    pd.DataFrame(results).to_csv("test_results.csv", index=False)
    return results


if __name__ == "__main__":
    results = run_test_scenarios()
