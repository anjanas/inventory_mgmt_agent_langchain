# Upgrading Python to Use CrewAI 0.5.0+

## Current Situation

- **Current Python Version**: 3.9.6
- **Current CrewAI Version**: 0.1.32 (compatible with Python 3.9)
- **Latest CrewAI Version**: 0.5.0 (requires Python 3.10+)

## Why Upgrade?

CrewAI 0.5.0+ includes:
- Better tool compatibility
- Improved agent coordination
- Bug fixes for parameter passing
- Better error handling
- More stable API

## Option 1: Install Python 3.10+ via Homebrew (Recommended for macOS)

```bash
# Install Homebrew if you don't have it
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python 3.12 (latest stable)
brew install python@3.12

# Verify installation
python3.12 --version

# Use Python 3.12 for this project
python3.12 -m pip install -r requirements.txt
python3.12 project_starter.py
```

## Option 2: Use pyenv (Python Version Manager)

```bash
# Install pyenv
brew install pyenv

# Install Python 3.12
pyenv install 3.12.0

# Set local version for this project
cd /path/to/inventory-mgmt-agent_crewai
pyenv local 3.12.0

# Install dependencies
pip install -r requirements.txt
```

## Option 3: Use Python from python.org

1. Download Python 3.12+ from https://www.python.org/downloads/
2. Install it (this will install alongside Python 3.9)
3. Use the new Python:
   ```bash
   python3.12 -m pip install -r requirements.txt
   python3.12 project_starter.py
   ```

## After Upgrading Python

Once you have Python 3.10+, update CrewAI:

```bash
pip install --upgrade crewai
```

Then update `project_starter.py`:
- Change `from langchain.tools import tool` to `from crewai.tools import tool`

## Verify Upgrade

```bash
python3 --version  # Should show 3.10+
python3 -c "from crewai.tools import tool; print('✓ CrewAI 0.5.0+ works!')"
```

## Note

The current setup (Python 3.9 + CrewAI 0.1.32) works but has some compatibility issues with tool parameter passing. These are resolved in CrewAI 0.5.0+.
