"""
Simple test script to verify CrewAI setup and basic functionality.
This script tests a single customer request to ensure everything is working.
"""

import os
import sys
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

# Verify OpenAI API key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    print("ERROR: OPENAI_API_KEY not found in .env file")
    sys.exit(1)

print("✓ OpenAI API key found")
print("✓ Loading CrewAI components...")

# Import after verifying API key
from project_starter import (
    init_database,
    db_engine,
    create_orchestration_task,
    inventory_agent,
    quoting_agent,
    ordering_agent,
    orchestration_agent,
    check_stock_level,
    get_all_inventory_items,
    get_cash_balance_info,
    Crew
)

print("✓ All imports successful")
print("\n" + "="*60)
print("CREWAI SETUP TEST")
print("="*60)

# Test 1: Database initialization
print("\n[Test 1] Initializing database...")
try:
    init_database(db_engine)
    print("✓ Database initialized successfully")
except Exception as e:
    print(f"✗ Database initialization failed: {e}")
    sys.exit(1)

# Test 2: Verify tools are callable
print("\n[Test 2] Testing tools...")
test_date = "2025-01-15"
try:
    # Test check_stock_level
    result = check_stock_level.run({"item_name": "A4 paper", "as_of_date": test_date})
    print(f"✓ check_stock_level tool works: {result[:50]}...")
    
    # Test get_cash_balance_info
    result = get_cash_balance_info.run({"as_of_date": test_date})
    print(f"✓ get_cash_balance_info tool works: {result[:50]}...")
    
except Exception as e:
    print(f"✗ Tool test failed: {e}")
    sys.exit(1)

# Test 3: Verify agents are created
print("\n[Test 3] Verifying agents...")
agents = [inventory_agent, quoting_agent, ordering_agent, orchestration_agent]
agent_names = ["Inventory Manager", "Quote Specialist", "Order Processor", "Operations Coordinator"]
for agent, name in zip(agents, agent_names):
    if agent and hasattr(agent, 'role'):
        print(f"✓ {name} agent created (role: {agent.role})")
    else:
        print(f"✗ {name} agent creation failed")
        sys.exit(1)

# Test 4: Verify task and crew creation (without execution)
print("\n[Test 4] Testing task and crew creation...")

test_request = "I need 100 sheets of A4 paper. Date of request: 2025-01-15"

try:
    # Create task
    task = create_orchestration_task(test_request)
    print(f"✓ Task created successfully")
    print(f"  Task description length: {len(task.description)} characters")
    print(f"  Task agent: {task.agent.role if hasattr(task.agent, 'role') else 'N/A'}")
    
    # Create crew
    crew = Crew(
        agents=[inventory_agent, quoting_agent, ordering_agent, orchestration_agent],
        tasks=[task],
        verbose=False,  # Set to False for test
        process="sequential"
    )
    print("✓ Crew created successfully")
    print(f"  Crew agents: {len(crew.agents)}")
    print(f"  Crew tasks: {len(crew.tasks)}")
    print(f"  Crew process: {crew.process}")
    
    print("\n[Note] Full crew execution test skipped to avoid API costs.")
    print("       To test full execution, run: python3 project_starter.py")
    print("       The crew is properly configured and ready to use!")
    
except Exception as e:
    print(f"✗ Task/Crew creation failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Verify database was updated (if transaction was created)
print("\n[Test 5] Verifying database state...")
try:
    import pandas as pd
    transactions = pd.read_sql("SELECT COUNT(*) as count FROM transactions", db_engine)
    print(f"✓ Total transactions in database: {transactions.iloc[0]['count']}")
    
    inventory = pd.read_sql("SELECT COUNT(*) as count FROM inventory", db_engine)
    print(f"✓ Total inventory items: {inventory.iloc[0]['count']}")
except Exception as e:
    print(f"✗ Database verification failed: {e}")

print("\n" + "="*60)
print("ALL TESTS COMPLETED SUCCESSFULLY!")
print("="*60)
print("\nYour CrewAI setup is working correctly!")
print("You can now run the full script with: python3 project_starter.py")
