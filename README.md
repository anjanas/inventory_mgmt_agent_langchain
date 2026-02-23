# Inventory Management Agent System

A multi-agent AI system for automated inventory management, quote generation, and order processing for a paper supply company (Munder Difflin). This project demonstrates the use of specialized AI agents working together to handle complex business workflows.

## Overview

This system uses **LangChain** to create a multi-agent architecture where specialized agents coordinate to:
- Check inventory levels
- Search historical quotes
- Generate quotes for customers
- Process orders and manage transactions
- Track financial state (cash balance, inventory value)

## Features

- **Multi-Agent Architecture**: Four specialized agents working in coordination
- **Date-Aware Inventory Tracking**: Stock levels calculated as of specific dates
- **Financial Management**: Automatic tracking of cash balance and inventory valuation
- **Historical Quote Search**: Search past quotes to inform pricing decisions
- **Transaction Logging**: Complete audit trail of all stock orders and sales
- **Delivery Date Estimation**: Automatic calculation of supplier delivery dates based on order size

## Architecture

This project uses **LangChain** framework, which structures agents with:
- **System Prompts**: Define the agent's role, goal, and behavior
- **Tools**: Functions the agent can use (wrapped as StructuredTool)
- **Agent Executors**: Configured agents that can execute tasks using tools
- **LLM Integration**: Uses LiteLLM with Nebius AI cloud for inference and function calling

### Agents

1. **Inventory Manager** (Inventory Agent)
   - **System Prompt**: Defines role as expert inventory management specialist
   - **Goal**: Check stock levels and provide comprehensive inventory information
   - **Tools**: `check_stock_level`, `get_all_inventory_items`
   - Handles inventory queries and stock level checks

2. **Quote Specialist** (Quoting Agent)
   - **System Prompt**: Defines role as seasoned sales and pricing specialist
   - **Goal**: Search historical quotes and help generate accurate quotes
   - **Tools**: `search_historical_quotes`
   - Analyzes quote patterns and pricing trends

3. **Order Processor** (Ordering Agent)
   - **System Prompt**: Defines role as meticulous order processing specialist
   - **Goal**: Create transactions, manage cash, and calculate delivery dates
   - **Tools**: `create_order_transaction`, `get_cash_balance_info`, `check_delivery_date`
   - Ensures sufficient funds before ordering stock

4. **Operations Coordinator** (Orchestration Agent)
   - **System Prompt**: Defines role as experienced operations coordinator
   - **Goal**: Coordinate customer requests across specialized agents
   - **Tools**: All tools (has access to all specialized tools)
   - Routes requests, manages workflows, and synthesizes results

### Database Schema

The system uses SQLite with the following tables:

- **`transactions`**: Logs all stock orders and sales
- **`quote_requests`**: Customer quote requests
- **`quotes`**: Historical quotes with metadata
- **`inventory`**: Reference table of all inventory items

## Setup

### Prerequisites

- Python 3.9 or higher
- Nebius AI Studio API key

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd inventory-mgmt-agent
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project root:
```bash
NEBIUS_API_KEY=your_nebius_ai_studio_api_key_here
NEBIUS_MODEL=nebius/Qwen/Qwen3-235B-A22B  # Optional, see https://studio.nebius.ai/ for models
```

### Required Files

The system expects the following CSV files in the `data/` directory:
- `data/historical_quote_requests.csv`: Historical customer quote requests
- `data/historical_quotes.csv`: Historical quotes with metadata
- `data/quote_requests.csv`: Sample requests for testing (agent input)

## Usage

### Running the Test Scenarios

The main script processes customer requests from `data/quote_requests.csv`:

```bash
python3 -m src.project_starter
```

This will:
1. Initialize the database with inventory and historical data
2. Process each customer request chronologically
3. Update financial state after each request
4. Generate a final financial report
5. Save results to `data/test_results.csv`

### Programmatic Usage

You can also use the agents programmatically:

```python
from src.project_starter import orchestration_agent, create_orchestration_prompt

# Create a prompt for the request
prompt = create_orchestration_prompt(
    "I need 500 sheets of A4 paper and 200 sheets of cardstock. Date of request: 2025-04-15"
)

# Execute the agent
result = orchestration_agent.invoke({"input": prompt})
print(result["output"])
```

### Database Query Tool

A shell script is provided to easily query the database tables:

```bash
# Show overview of all tables
./query_db.sh

# Query specific tables
./query_db.sh transactions --limit 10
./query_db.sh quotes --summary
./query_db.sh inventory --all
./query_db.sh quote_requests --count

# Show financial summary
./query_db.sh --financial

# Get help
./query_db.sh --help
```

Available options:
- `--all`: Show all records (default)
- `--limit N`: Limit results to N rows
- `--count`: Show count of records
- `--summary`: Show summary statistics
- `--financial`: Show financial summary (cash, revenue, inventory value)

## Project Structure

```
inventory-mgmt-agent/
├── project_starter.py          # Main script with agents and utilities
├── query_db.sh                # Shell script to query database tables
├── requirements.txt           # Python dependencies
├── .env                        # Environment variables (create this)
├── munder_difflin.db          # SQLite database (created on first run)
├── data/
│   ├── historical_quote_requests.csv  # Historical quote requests
│   ├── historical_quotes.csv          # Historical quotes
│   ├── quote_requests.csv             # Sample requests for testing (agent input)
│   └── test_results.csv               # Test output (generated after run)
```

## Key Components

### Database Functions

- `init_database()`: Sets up database tables and initial data
- `create_transaction()`: Records stock orders or sales
- `get_all_inventory()`: Gets inventory snapshot as of a date
- `get_stock_level()`: Gets stock level for a specific item
- `get_cash_balance()`: Calculates cash balance as of a date
- `generate_financial_report()`: Generates comprehensive financial report
- `search_quote_history()`: Searches historical quotes by keywords

### Tools

All tools are wrapped as LangChain StructuredTool instances:
- `check_stock_level_tool`: Check stock levels for specific items
- `get_all_inventory_items_tool`: Get all inventory items with stock levels
- `search_historical_quotes_tool`: Search historical quotes by keywords
- `create_order_transaction_tool`: Create stock orders or sales transactions
- `get_cash_balance_info_tool`: Get current cash balance
- `check_delivery_date_tool`: Estimate supplier delivery dates

## Inventory Items

The system manages 75+ paper products across categories:
- **Paper Types**: A4, Letter-sized, Cardstock, Colored paper, Glossy paper, etc.
- **Products**: Paper plates, cups, napkins, envelopes, sticky notes, etc.
- **Large-format**: Large poster paper, banner paper rolls
- **Specialty**: Cover stock, text paper, cardstock variants

Each item has:
- Item name
- Category
- Unit price
- Current stock level
- Minimum stock level

## Financial Tracking

The system tracks:
- **Cash Balance**: Total sales revenue minus stock purchase costs
- **Inventory Value**: Total value of all stock on hand
- **Total Assets**: Cash + Inventory Value
- **Top Selling Products**: Best performers by revenue

## Delivery Date Estimation

Delivery lead times based on order quantity:
- ≤10 units: Same day
- 11-100 units: 1 day
- 101-1000 units: 4 days
- >1000 units: 7 days

## Testing

The test system processes requests from `data/quote_requests.csv` in chronological order, maintaining state between requests. Each request includes:
- Job type (office manager, hotel manager, etc.)
- Event type (ceremony, parade, conference, etc.)
- Order size (small, medium, large)
- Specific item requests
- Delivery date requirements

## Output

After running tests, you'll get:
- Console output showing each request and response
- Financial state updates after each request
- `data/test_results.csv` with all request/response pairs and financial metrics
- Final financial report summary

## Dependencies

- `pandas==2.2.3`: Data manipulation
- `langchain>=0.1.0`: LangChain core framework
- `langchain-community>=0.1.0`: LangChain community integrations (ChatLiteLLM)
- `langchain-core>=0.1.0`: Core LangChain components
- `litellm>=1.0.0`: LiteLLM for multi-provider LLM access
- `SQLAlchemy==2.0.40`: Database ORM
- `python-dotenv==1.1.0`: Environment variable management
- `numpy`: Numerical operations (for inventory generation)

## Notes

- The system uses LangChain with LiteLLM and Nebius AI cloud (default model: `nebius/Qwen/Qwen3-235B-A22B`)
- All dates should be in ISO format (YYYY-MM-DD)
- The database is initialized with a starting cash balance of $50,000
- Inventory is randomly generated (40% coverage) with reproducible seed
- Transaction types must be either `'stock_orders'` or `'sales'`
- LangChain agents use system prompts to define roles and behavior
- Agents use LiteLLM with Nebius AI for tool/function calling

## License

This project is part of a Udacity course on Agentic AI systems.

## Contributing

This is a learning project. Feel free to experiment and extend the functionality!
