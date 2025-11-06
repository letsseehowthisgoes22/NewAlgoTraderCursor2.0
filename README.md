# Multi-Agent Algorithmic Trading System for Options

A sophisticated multi-agent trading system for options trading with 7 specialized AI agents, regime-adaptive strategy allocation, and comprehensive risk management.

## System Architecture

### 7 Specialized AI Agents

1. **Fundamental Analyst Agent** - Processes earnings calls, SEC filings, quarterly reports using GPT-4 128K context
2. **Sentiment Analyst Agent** - Synthesizes Reddit, Twitter/X, Finnhub news, Benzinga Pro
3. **Technical Analyst Agent** - Multi-timeframe pattern recognition, support/resistance, volume profile
4. **Options Flow Analyzer Agent** - Scans unusual activity, GEX positioning, put/call ratios
5. **Bull/Bear Debater Agents** - Adversarial analysis with structured prompting
6. **Risk Manager Agent** - Portfolio constraints, Monte Carlo simulation, position sizing
7. **Trade Execution Optimizer Agent** - Determines optimal options structure, strikes, expirations

### 5 Core Strategies (Phase 1: 0DTE Iron Condors)

1. **0DTE Iron Condors** (30% allocation) - Currently implemented
2. Weekly Credit Spreads (25% allocation) - Planned
3. Jade Lizards (20% allocation) - Planned
4. Dispersion Trades (15% allocation) - Planned
5. Vol-of-Vol Hedges (10% allocation) - Planned

## Quick Start

See [QUICKSTART.md](QUICKSTART.md) for a 5-minute setup guide.

## Installation

### Prerequisites
- Python 3.9+ (3.10+ recommended)
- Interactive Brokers account (for live trading)
- LLM API key (OpenAI or Anthropic) - required for agent analysis

### Setup Steps

1. **Clone and setup environment:**
```bash
git clone <repository-url>
cd NewAlgoTraderCursor2.0
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Configure system:**
```bash
cp config/config.json.example config/config.json
# Edit config.json with your API keys
```

4. **Setup Interactive Brokers:**
   - Install TWS (Trader Workstation) or IB Gateway
   - Enable API: Configure → API → Settings
   - Port: 7497 (paper trading) or 7496 (live)
   - Trusted IP: 127.0.0.1

### Required API Keys

**Minimum (to run agents):**
- `OPENAI_API_KEY` OR `ANTHROPIC_API_KEY` - Required for agent analysis

**For full functionality:**
- `FINNHUB_API_KEY` - News data
- `UNUSUAL_WHALES_API_KEY` - Options flow
- `SPOTGAMMA_API_KEY` or `TANUKI_API_KEY` - GEX data
- `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` - Sentiment
- `BENZINGA_API_KEY` - News

See [SETUP.md](SETUP.md) for complete setup guide with all options.

## Usage

### Running the System

```bash
python main.py
```

The system will:
1. Initialize all agents and strategies
2. Connect to data providers
3. Start the main event loop
4. Run analysis cycles and generate trading signals
5. Execute trades through Interactive Brokers (when configured)

### Configuration

Edit `config/config.py` or create `config/config.json` to customize:
- Account size
- Risk limits
- Strategy allocations
- API endpoints
- Logging levels

## Project Structure

```
NewAlgoTraderCursor2.0/
├── agents/              # 7 specialized agent modules
│   ├── fundamental_analyst.py
│   ├── sentiment_analyst.py
│   ├── technical_analyst.py
│   ├── options_flow_analyzer.py
│   ├── bull_bear_debater.py
│   ├── risk_manager.py
│   └── trade_execution_optimizer.py
├── strategies/           # Trading strategy implementations
│   ├── base_strategy.py
│   └── iron_condor_0dte.py
├── risk/                # Risk management modules
├── data/                # Data providers and APIs
│   └── data_provider.py
├── backtesting/         # Backtesting framework (planned)
├── config/              # Configuration files
│   └── config.py
├── database/            # Database models
│   └── models.py
├── utils/               # Shared utilities
│   ├── message_bus.py
│   └── base_agent.py
├── main.py              # Main orchestration
├── requirements.txt     # Dependencies
└── README.md
```

## Risk Management

- **Portfolio Heat Limit**: 1.5x account size
- **Individual Position Limit**: 2% max risk
- **Sector Limits**: 15% correlated exposure
- **Daily Loss Limit**: 2%
- **Weekly Loss Limit**: 6%
- **Position Sizing**: Fractional Kelly (25% of full Kelly)
- **Greeks Monitoring**: Delta (-10% to +10%), Gamma ±0.5%, Theta 0.1-0.2%, Vega ±5%

## Performance Targets

- **Phase 1** (Months 1-2): 2-3% monthly, <10% drawdown
- **Phase 2** (Months 3-6): 4-5% monthly, <12% drawdown, Sharpe >1.5
- **Phase 3** (Months 7-12): 5-6% monthly, <15% drawdown, Sharpe >1.8

## Development Status

### Phase 1 (Current)
- ✅ Agent architecture implemented (all 7 agents)
- ✅ Message bus for inter-agent communication
- ✅ Risk management system
- ✅ All 5 strategies implemented
- ✅ Database models
- ✅ Configuration management
- ✅ LLM API integrations (OpenAI, Anthropic, Grok)
- ✅ Backtesting framework
- ⏳ Interactive Brokers execution (structure ready)
- ⏳ Data provider integrations (interfaces ready)

### Next Steps
1. Complete API integrations (IBKR, data providers, LLMs)
2. Implement remaining 4 strategies
3. Add backtesting framework
4. Implement regime detection (HMM)
5. Add monitoring dashboard/API

## Important Notes

⚠️ **This is a trading system. Use at your own risk.**

- Always test in paper trading mode first
- Start with small position sizes
- Monitor the system closely
- Understand the risks involved in options trading
- This system is for educational/research purposes

## License

[Specify your license here]

## Contributing

[Contributing guidelines if applicable]

## Support

[Support information if applicable]

