# Backtesting Framework

## Why Custom Engine Over LEAN

### Our Architecture Requirements:
1. **Multi-Agent System**: 7 agents that coordinate asynchronously via message bus
2. **Async/Await Patterns**: Essential for LLM calls and real-time data
3. **Custom Data Sources**: GEX (SpotGamma), unusual flow (Unusual Whales), sentiment (Reddit/Twitter)
4. **Portfolio Heat**: Custom risk metric not in standard frameworks
5. **Regime Detection**: HMM-based regime switching

### LEAN Limitations:
- Single algorithm model (we have 7 independent agents)
- Synchronous Python (we're heavily async)
- No support for our custom data sources
- Would require significant refactoring

## Custom Engine Benefits

1. **No Refactoring**: Works with existing agent code
2. **Historical Replay**: Replays data through message bus
3. **Agent Testing**: Validates multi-agent coordination
4. **Custom Features**: GEX, unusual flow, sentiment in backtests
5. **Realistic Simulation**: Slippage, commissions, bid-ask spreads

## Usage

```python
from backtesting.backtest_engine import BacktestEngine, BacktestConfig
from datetime import datetime

config = BacktestConfig(
    start_date=datetime(2024, 1, 1),
    end_date=datetime(2024, 3, 31),
    initial_capital=100000,
    commission_per_contract=0.65,
    slippage_model='linear',
    symbols=['SPY']
)

# Initialize your trading system
trading_system = TradingSystem()

# Run backtest
report = await run_backtest(config, trading_system)

print(f"Total Return: {report['summary']['total_return_pct']:.2f}%")
print(f"Sharpe Ratio: {report['performance']['sharpe_ratio']:.2f}")
print(f"Max Drawdown: {report['summary']['max_drawdown_pct']:.2f}%")
```

## Features

### Core Backtesting:
- **Historical Data Replay**: Minute-by-minute (or configurable resolution)
- **Options Pricing**: Integrates with pricing models for accurate P&L
- **Slippage Modeling**: Linear, square root, or fixed models
- **Commission Tracking**: Per-contract commissions
- **Performance Metrics**: Sharpe, Sortino, drawdown, win rate
- **Equity Curve**: Track portfolio value over time
- **Trade Logging**: Detailed trade records

### Multi-Agent Specific:
- **Agent Coordination Testing**: Validates message bus communication
- **Agent Attribution**: Measures each agent's contribution to performance
- **Risk Manager Analysis**: Tracks veto effectiveness and circuit breakers
- **Signal Quality**: Measures agent consensus and decision quality
- **Agent Activity Tracking**: Logs all agent analyses and decisions
- **Regime Detection Validation**: Tests HMM regime switching in historical data

## Agent Attribution Analysis

The backtest engine tracks how each agent contributes to trading decisions:

```python
from backtesting.agent_attribution import AgentAttributionAnalyzer

# After running backtest
report = await run_backtest(config, trading_system)

# Analyze agent contributions
attribution = AgentAttributionAnalyzer(report)
attribution_report = attribution.generate_attribution_report()

print(f"Most Active Agent: {attribution_report['summary']['most_active_agent']}")
print(f"Coordination Quality: {attribution_report['agent_coordination']['coordination_quality']}")
print(f"Risk Manager Vetoes: {attribution_report['risk_manager_effectiveness']['total_vetoes']}")
```

This helps you:
- Identify which agents are most valuable
- Optimize agent weights/allocations
- Improve agent coordination
- Validate risk manager effectiveness

## Future Enhancements

1. **LEAN Pricing Library**: Use LEAN's options pricing for more accurate Greeks
2. **Monte Carlo**: Add Monte Carlo simulation for robustness testing
3. **Walk-Forward Analysis**: Automated walk-forward optimization
4. **Regime-Specific Backtests**: Test performance in different VIX regimes
5. **Agent A/B Testing**: Compare different agent configurations
6. **Message Bus Analysis**: Deep dive into agent communication patterns

