# Setup Guide: What You Need to Run the System

## Quick Start Checklist

### ✅ Minimum to Run (Basic Testing)
- [ ] Python 3.9+ installed
- [ ] Virtual environment created
- [ ] Core dependencies installed
- [ ] Configuration file created
- [ ] Database initialized

### ✅ For Live Trading
- [ ] Interactive Brokers account + TWS/IB Gateway
- [ ] LLM API key (OpenAI or Anthropic)
- [ ] Data provider API keys (at least one)

### ✅ For Full Functionality
- [ ] All API keys configured
- [ ] Historical data source
- [ ] Backtesting data

---

## 1. Python Environment

### Requirements:
- **Python 3.9 or higher** (3.10+ recommended)
- **pip** package manager

### Setup:
```bash
# Create virtual environment
python -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

---

## 2. Core Dependencies

### Install from requirements.txt:
```bash
pip install -r requirements.txt
```

### Key Dependencies:

#### Core (Required):
- `asyncio` - Built-in Python module
- `aiohttp>=3.9.0` - Async HTTP client
- `numpy>=1.24.0` - Numerical computing
- `pandas>=2.0.0` - Data manipulation
- `sqlalchemy>=2.0.0` - Database ORM

#### Trading (Required for execution):
- `ib-insync>=0.9.86` - Interactive Brokers API

#### LLM (Required for agents):
- `openai>=1.0.0` OR `anthropic>=0.7.0` - At least one LLM provider

#### Optional but Recommended:
- `praw>=7.7.0` - Reddit API (for sentiment)
- `hmmlearn>=0.3.0` - Regime detection
- `py_vollib>=1.0.1` - Options pricing
- `ta-lib>=0.4.0` - Technical analysis (requires system install)

### Special Installation Notes:

**TA-Lib** requires system-level installation:
```bash
# macOS
brew install ta-lib
pip install ta-lib

# Linux
sudo apt-get install ta-lib
pip install ta-lib

# Windows - download from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib
```

---

## 3. API Keys & Services

### Required (Minimum):

#### 1. LLM Provider (Choose One)
- **OpenAI**: https://platform.openai.com/api-keys
  - Cost: ~$3-15 per million tokens
  - Models: GPT-4, GPT-4o
- **Anthropic**: https://console.anthropic.com/
  - Cost: ~$3-15 per million tokens
  - Models: Claude Sonnet 4

#### 2. Interactive Brokers
- **Account**: https://www.interactivebrokers.com/
- **TWS/IB Gateway**: Download from IB website
- **Paper Trading**: Use for testing (port 7497)
- **Live Trading**: Port 7496 (requires live account)

### Highly Recommended:

#### 3. Options Data Provider
- **ThetaData**: https://thetadata.net/ ($60/month tier)
  - Options chains, Greeks, historical data
- **Alternative**: Use IBKR's options data (free with account)

### 3a. LLM-Native Integrations (Simplified Setup)
**NEW**: Use LLM providers with built-in integrations to avoid separate API keys:
- **Grok API**: Built-in Twitter/X access (no Twitter API key needed)
- **Claude Connections**: Connect to Reddit, Twitter, and other services
- See [LLM_NATIVE_SETUP.md](LLM_NATIVE_SETUP.md) for detailed instructions

#### 4. GEX Data (For 0DTE Iron Condors)
- **SpotGamma**: https://spotgamma.com/ (paid)
- **TanukiTrade**: https://tanukitrade.com/ (paid)
- **Alternative**: Calculate from options chain (less accurate)

### Optional (Enhance Features):

#### 5. News & Sentiment
- **Finnhub**: https://finnhub.io/ (Free tier available)
- **Benzinga Pro**: https://www.benzinga.com/ (Paid)
- **Reddit PRAW**: https://www.reddit.com/prefs/apps (Free)
- **Twitter/X API**: https://developer.twitter.com/ (Paid)

#### 6. Options Flow
- **Unusual Whales**: https://unusualwhales.com/ (Paid API)
- **Alternative**: Parse from IBKR options flow (limited)

---

## 4. Configuration Setup

### Step 1: Create Config File
```bash
cp config/config.json.example config/config.json
```

### Step 2: Edit config.json
```json
{
  "account_size": 100000,
  "api_keys": {
    "openai": "sk-...",  // OR
    "anthropic": "sk-ant-...",
    "finnhub": "your-key",
    "unusual_whales": "your-key",
    "spotgamma": "your-key"
  },
  "interactive_brokers": {
    "host": "127.0.0.1",
    "port": 7497,  // 7497 = paper, 7496 = live
    "client_id": 1
  }
}
```

### Step 3: Or Use Environment Variables
```bash
export OPENAI_API_KEY="sk-..."
export ANTHROPIC_API_KEY="sk-ant-..."
export FINNHUB_API_KEY="your-key"
# etc.
```

---

## 5. Interactive Brokers Setup

### Installation:
1. Download **TWS (Trader Workstation)** or **IB Gateway**
   - TWS: Full interface (good for monitoring)
   - IB Gateway: Lightweight (good for automated trading)
2. Install and log in

### Configuration:
1. **Enable API Access**:
   - TWS: Configure → API → Settings
   - Check "Enable ActiveX and Socket Clients"
   - Set port: 7497 (paper) or 7496 (live)
   - Add trusted IP: 127.0.0.1

2. **Paper Trading Account**:
   - Use paper trading for testing
   - Port: 7497
   - No real money at risk

3. **Live Trading** (After testing):
   - Port: 7496
   - Requires live account with funds
   - Enable API in account settings

### Test Connection:
```python
from ib_insync import IB
ib = IB()
await ib.connect('127.0.0.1', 7497, clientId=1)
print("Connected!")
```

---

## 6. Database Setup

### Automatic (Default):
The system creates SQLite database automatically on first run:
```bash
# Database will be created at: trading_system.db
python main.py
```

### Manual Setup:
```python
from database.models import create_database
engine = create_database('trading_system.db')
```

---

## 7. What's Currently Implemented vs Stubbed

### ✅ Fully Implemented:
- Agent architecture (all 7 agents)
- Message bus communication
- Risk management system
- 0DTE Iron Condors strategy
- Database models
- Configuration system
- Backtesting framework structure

### ⚠️ Partially Implemented (Stubs):
- **LLM API calls**: Structure ready, need actual API integration
- **Data provider APIs**: Interfaces ready, need implementations
- **Options pricing**: Basic structure, need pricing models
- **GEX data**: Placeholder, need SpotGamma/Tanuki integration
- **Historical data**: Framework ready, need data source

### ❌ Not Yet Implemented:
- Remaining 4 strategies (credit spreads, jade lizards, etc.)
- Regime detection (HMM)
- Full options chain parsing
- Execution via IBKR (structure ready)

---

## 8. Minimum Viable Setup

### To Just Run the System (No Trading):
```bash
# 1. Install core dependencies
pip install aiohttp numpy pandas sqlalchemy

# 2. Create minimal config
echo '{"account_size": 100000}' > config/config.json

# 3. Run (will use stubs for missing APIs)
python main.py
```

### To Test Agent Coordination:
- All agents will run
- They'll use placeholder data
- Message bus will work
- No actual trading

---

## 9. Full Production Setup

### Complete Checklist:
- [ ] Python 3.9+ with venv
- [ ] All dependencies installed
- [ ] LLM API key (OpenAI or Anthropic)
- [ ] Interactive Brokers account + TWS running
- [ ] ThetaData or options data source
- [ ] SpotGamma/Tanuki for GEX data
- [ ] Finnhub for news
- [ ] Reddit PRAW credentials (optional)
- [ ] Unusual Whales API (optional)
- [ ] Config file with all keys
- [ ] Database initialized
- [ ] Test connection to IBKR
- [ ] Paper trading account funded

---

## 10. Testing the Setup

### Test 1: Basic System
```bash
python main.py
# Should see: "Trading system initialized"
```

### Test 2: Agent Communication
```python
# Check message bus
from utils.message_bus import MessageBus
bus = MessageBus()
await bus.start()
# Should work without errors
```

### Test 3: IBKR Connection
```python
from data.data_provider import IBKRDataProvider
from config.config import Config

config = Config()
provider = IBKRDataProvider(config.config)
await provider.initialize()
# Should connect to TWS
```

### Test 4: LLM Integration
```python
# Test in an agent
from agents.fundamental_analyst import FundamentalAnalystAgent
# Should be able to call LLM (if API key set)
```

---

## 11. Common Issues & Solutions

### Issue: "Cannot connect to IBKR"
- **Solution**: Check TWS is running, API enabled, correct port

### Issue: "LLM API error"
- **Solution**: Verify API key, check quota/credits

### Issue: "TA-Lib not found"
- **Solution**: Install system library first, then pip install

### Issue: "Database locked"
- **Solution**: Close other connections, check file permissions

### Issue: "Import errors"
- **Solution**: Ensure virtual environment is activated

---

## 12. Cost Estimates

### Minimum Monthly Costs:
- **LLM API**: $10-50 (depending on usage)
- **IBKR**: Free (with account)
- **ThetaData**: $60/month (if used)
- **SpotGamma**: ~$50-100/month (if used)

### Total Minimum: ~$70-150/month
### Full Setup: ~$200-300/month

---

## 13. Next Steps After Setup

1. **Test in Paper Trading**: Run for 1-2 weeks
2. **Monitor Agent Activity**: Check logs for agent coordination
3. **Validate Risk Manager**: Ensure circuit breakers work
4. **Backtest Strategies**: Use backtesting framework
5. **Gradual Live Trading**: Start with small positions

---

## Need Help?

- Check logs: `trading_system.log`
- Review agent logs: Each agent logs separately
- Database: Inspect `trading_system.db` with SQLite browser
- Message bus: Monitor message history for debugging

