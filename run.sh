#!/bin/bash
# Helper script to run the project with Python 3.12 virtual environment

cd "$(dirname "$0")"

# Activate virtual environment
source venv/bin/activate

# Run the project
python project_starter.py "$@"
