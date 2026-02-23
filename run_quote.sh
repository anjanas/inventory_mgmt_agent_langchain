#!/bin/bash
# Script to run a specific quote from quote_requests.csv
# Usage: ./run_quote.sh [QUOTE_INDEX]
#   - QUOTE_INDEX: 0-based index of the quote to process (optional)
#   - If not provided, processes all quotes

set -e  # Exit on error

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "ERROR: Virtual environment not found. Please run setup first."
    echo "Creating virtual environment..."
    python3.12 -m venv venv
    echo "Installing dependencies..."
    ./venv/bin/pip install -r requirements.txt
fi

# Activate virtual environment
source venv/bin/activate

# Handle special flags
if [ "$1" == "--list" ] || [ "$1" == "-l" ]; then
    echo "Available quotes from data/quote_requests.csv:"
    echo ""
    "$SCRIPT_DIR/venv/bin/python" -c "
import pandas as pd
df = pd.read_csv('data/quote_requests.csv')
df['request_date'] = pd.to_datetime(df['request_date'], format='%m/%d/%y', errors='coerce')
df = df.dropna(subset=['request_date']).sort_values('request_date').reset_index(drop=True)
for i, row in df.iterrows():
    print(f\"  [{i}] {row['job']} - {row['event']} ({row['request_date'].strftime('%Y-%m-%d')})\")
    print(f\"      Request: {row['request'][:80]}...\")
    print()
"
    exit 0
fi

# Check if quote index is provided
if [ -z "$1" ]; then
    echo "Processing all quotes..."
    "$SCRIPT_DIR/venv/bin/python" -m src.project_starter
else
    QUOTE_INDEX="$1"
    
    # Validate that it's a number
    if ! [[ "$QUOTE_INDEX" =~ ^[0-9]+$ ]]; then
        echo "ERROR: Quote index must be a number (0-based index)"
        echo ""
        echo "Usage: $0 [QUOTE_INDEX]"
        echo ""
        echo "Examples:"
        echo "  $0           # Process all quotes"
        echo "  $0 0         # Process first quote (index 0)"
        echo "  $0 5         # Process 6th quote (index 5)"
        echo "  $0 --list    # List all available quotes"
        exit 1
    fi
    
    echo "Processing quote index: $QUOTE_INDEX"
    "$SCRIPT_DIR/venv/bin/python" -m src.project_starter --quote "$QUOTE_INDEX"
fi
