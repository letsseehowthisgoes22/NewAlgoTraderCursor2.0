# Quick Start: Get Running in 5 Minutes

## Fastest Path to Running

### 1. Install Dependencies (2 min)
```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install core packages
pip install aiohttp numpy pandas sqlalchemy ib-insync
```

### 2. Create Config (1 min)
```bash
# Copy example config
cp config/config.json.example config/config.json

# Edit config.json - minimum needed:
# - Set account_size
# - Add at least one LLM API key (OpenAI or Anthropic)
```

### 3. Start IBKR (1 min)
```bash
# Download and install TWS or IB Gateway
# Enable API: Configure → API → Settings
# Port: 7497 (paper trading)
# Trusted IP: 127.0.0.1
```

### 4. Run System (1 min)
```bash
python main.py
```

## What Works Without Full Setup

✅ **Agent Architecture**: All 7 agents will initialize
✅ **Message Bus**: Agents can communicate
✅ **Risk Manager**: Will work with placeholder data
✅ **Strategy Logic**: 0DTE Iron Condors will generate signals
⚠️ **LLM Calls**: Will fail without API key (agents will log warnings)
⚠️ **Data Providers**: Will return placeholder data
⚠️ **Trading**: Will not execute without IBKR connection

## Minimum to Test Agents

You can test the multi-agent system with just:
- Python environment
- Core dependencies
- Config file (even with empty API keys)

The agents will run and communicate, just with placeholder data.

## Next: Add Real Integrations

1. **Add LLM API key** → Agents can do real analysis
2. **Connect IBKR** → Can execute trades
3. **Add data providers** → Real market data
4. **Add GEX data** → Better 0DTE signals

See SETUP.md for full details.

