"""
Custom Backtesting Engine for Multi-Agent Trading System
Designed to work with the existing agent architecture without refactoring.
"""
import asyncio
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import logging

from utils.message_bus import MessageBus
from config.config import Config
from database.models import create_database, get_session, Trade, Performance


@dataclass
class BacktestConfig:
    """Backtest configuration."""
    start_date: datetime
    end_date: datetime
    initial_capital: float = 100000
    commission_per_contract: float = 0.65
    slippage_model: str = 'linear'  # linear, sqrt, fixed
    enable_slippage: bool = True
    data_resolution: str = '1min'  # 1min, 5min, 1hour, 1day
    symbols: List[str] = None


class HistoricalDataProvider:
    """Provides historical data for backtesting."""
    
    def __init__(self, data_path: str):
        self.data_path = data_path
        self.data_cache: Dict[str, pd.DataFrame] = {}
    
    def load_underlying_data(self, symbol: str, start: datetime, end: datetime) -> pd.DataFrame:
        """Load historical underlying price data."""
        # Would load from CSV, database, or data provider
        # Format: datetime, open, high, low, close, volume
        return pd.DataFrame()
    
    def load_options_chain(self, symbol: str, date: datetime) -> pd.DataFrame:
        """Load options chain for a specific date."""
        # Would load from ThetaData or other provider
        # Format: strike, expiration, type (call/put), bid, ask, iv, greeks
        return pd.DataFrame()
    
    def get_gex_data(self, symbol: str, date: datetime) -> Dict[str, Any]:
        """Get historical GEX data."""
        # Would load from SpotGamma historical data
        return {
            'zero_gamma_level': 0.0,
            'max_pain': 0.0,
            'call_gex': 0.0,
            'put_gex': 0.0
        }


class BacktestEngine:
    """Backtesting engine that replays historical data through the agent system.
    
    This engine preserves the multi-agent architecture, allowing us to:
    - Test agent coordination and communication
    - Validate message bus interactions
    - Measure each agent's contribution to performance
    - Test regime detection and adaptive strategy allocation
    - Validate risk manager's veto power and circuit breakers
    """
    
    def __init__(self, config: BacktestConfig, trading_system):
        self.config = config
        self.trading_system = trading_system
        self.data_provider = HistoricalDataProvider('data/historical')
        self.logger = logging.getLogger('backtest_engine')
        
        # Backtest state
        self.current_time: Optional[datetime] = None
        self.positions: Dict[str, Dict] = {}
        self.trades: List[Dict] = []
        self.equity_curve: List[Dict] = []
        self.account_value = config.initial_capital
        
        # Performance tracking
        self.peak_equity = config.initial_capital
        self.max_drawdown = 0.0
        
        # Agent performance tracking (unique to multi-agent system)
        self.agent_contributions: Dict[str, List[Dict]] = {
            'fundamental_analyst': [],
            'sentiment_analyst': [],
            'technical_analyst': [],
            'options_flow_analyzer': [],
            'bull_debater': [],
            'bear_debater': [],
            'risk_manager': []
        }
        self.agent_decisions: Dict[str, Dict] = {
            'signals_generated': 0,
            'signals_accepted': 0,
            'signals_rejected': 0,
            'risk_vetoes': 0
        }
        
    async def run(self):
        """Run the backtest."""
        self.logger.info(f"Starting backtest from {self.config.start_date} to {self.config.end_date}")
        
        # Initialize trading system in backtest mode
        await self.trading_system.initialize()
        
        # Get date range
        current_date = self.config.start_date.date()
        end_date = self.config.end_date.date()
        
        # Load historical data for all symbols
        historical_data = {}
        for symbol in self.config.symbols or ['SPY']:
            data = self.data_provider.load_underlying_data(
                symbol, self.config.start_date, self.config.end_date
            )
            historical_data[symbol] = data
        
        # Iterate through each trading day
        while current_date <= end_date:
            # Skip weekends
            if current_date.weekday() >= 5:
                current_date += timedelta(days=1)
                continue
            
            await self._process_trading_day(current_date, historical_data)
            current_date += timedelta(days=1)
        
        # Generate performance report
        report = await self._generate_report()
        return report
    
    async def _process_trading_day(self, date, historical_data: Dict[str, pd.DataFrame]):
        """Process a single trading day."""
        self.logger.info(f"Processing trading day: {date}")
        
        # Market hours: 9:30 AM - 4:00 PM
        market_open = datetime.combine(date, datetime.min.time().replace(hour=9, minute=30))
        market_close = datetime.combine(date, datetime.min.time().replace(hour=16, minute=0))
        
        # Process minute-by-minute (or configured resolution)
        current_time = market_open
        resolution = pd.Timedelta(self.config.data_resolution)
        
        while current_time <= market_close:
            self.current_time = current_time
            
            # Update market data for all symbols
            for symbol, data in historical_data.items():
                # Get data point for current time
                market_data = self._get_market_data_at_time(symbol, data, current_time)
                
                if market_data is None:
                    continue
                
                # Update data provider with historical data
                await self._update_data_provider(symbol, market_data, current_time)
                
                # Trigger analysis cycle - this activates all 7 agents
                # Agents will communicate via message bus as in live trading
                await self.trading_system.run_analysis_cycle(symbol)
                
                # Track agent activity
                await self._track_agent_activity(symbol, current_time)
                
                # Check for exit conditions on existing positions
                await self._check_exits(symbol, market_data, current_time)
            
            # Run strategy cycle - uses agent analyses to generate signals
            await self.trading_system.run_strategy_cycle()
            
            # Track agent coordination metrics
            await self._track_agent_coordination()
            
            # Update equity curve
            await self._update_equity_curve(current_time)
            
            current_time += resolution
    
    def _get_market_data_at_time(self, symbol: str, data: pd.DataFrame, 
                                 timestamp: datetime) -> Optional[Dict[str, Any]]:
        """Get market data at a specific timestamp."""
        # Find closest data point
        mask = data.index <= timestamp
        if not mask.any():
            return None
        
        row = data[mask].iloc[-1]
        return {
            'underlying_price': row['close'],
            'open': row['open'],
            'high': row['high'],
            'low': row['low'],
            'volume': row['volume'],
            'timestamp': timestamp
        }
    
    async def _update_data_provider(self, symbol: str, market_data: Dict, timestamp: datetime):
        """Update data provider with historical data."""
        # Override data provider methods to return historical data
        # This allows agents to work without modification
        original_get_price = self.trading_system.data_provider.get_underlying_price
        
        async def historical_get_price(sym: str) -> float:
            if sym == symbol:
                return market_data['underlying_price']
            return await original_get_price(sym)
        
        self.trading_system.data_provider.get_underlying_price = historical_get_price
        
        # Get options chain for this timestamp
        options_chain = self.data_provider.load_options_chain(symbol, timestamp)
        
        # Get GEX data
        gex_data = self.data_provider.get_gex_data(symbol, timestamp)
        
        # Store in context for strategies
        self._historical_context = {
            'market_data': market_data,
            'options_chain': options_chain,
            'gex_data': gex_data,
            'timestamp': timestamp
        }
    
    async def _check_exits(self, symbol: str, market_data: Dict, timestamp: datetime):
        """Check exit conditions for open positions."""
        for position_id, position in list(self.positions.items()):
            if position['symbol'] != symbol:
                continue
            
            # Calculate current P&L
            current_pnl = await self._calculate_position_pnl(position, market_data)
            position['current_pnl'] = current_pnl
            position['current_price'] = market_data['underlying_price']
            
            # Check exit conditions via strategy
            strategy = self.trading_system.strategies.get(position['strategy'])
            if strategy:
                should_exit = await strategy.validate_exit(position)
                if should_exit:
                    await self._close_position(position_id, position, timestamp, 'strategy_exit')
    
    async def _calculate_position_pnl(self, position: Dict, market_data: Dict) -> float:
        """Calculate current P&L for a position."""
        # Simplified P&L calculation
        # In production, would use actual options pricing with Greeks
        entry_price = position.get('entry_price', 0)
        current_price = market_data['underlying_price']
        
        # For iron condor, P&L depends on where price is relative to strikes
        structure = position.get('structure', {})
        if structure.get('type') == 'iron_condor':
            # Calculate based on strikes and current price
            # This is simplified - would use actual options pricing
            pnl = position.get('premium_collected', 0)  # Placeholder
            return pnl
        
        return 0.0
    
    async def _close_position(self, position_id: str, position: Dict, 
                             timestamp: datetime, reason: str):
        """Close a position and record trade."""
        # Calculate final P&L
        final_pnl = position.get('current_pnl', 0)
        
        # Apply slippage and commissions
        commission = position.get('quantity', 0) * self.config.commission_per_contract * 2  # Entry + exit
        if self.config.enable_slippage:
            slippage = self._calculate_slippage(position)
            final_pnl -= slippage
        
        final_pnl -= commission
        
        # Update account value
        self.account_value += final_pnl
        
        # Record trade
        trade = {
            'position_id': position_id,
            'symbol': position['symbol'],
            'strategy': position['strategy'],
            'entry_time': position['entry_time'],
            'exit_time': timestamp,
            'entry_price': position.get('entry_price', 0),
            'exit_price': position.get('current_price', 0),
            'pnl': final_pnl,
            'pnl_percentage': (final_pnl / self.config.initial_capital) * 100,
            'exit_reason': reason,
            'commission': commission
        }
        self.trades.append(trade)
        
        # Remove from positions
        del self.positions[position_id]
        
        self.logger.info(f"Closed position {position_id}: P&L = ${final_pnl:.2f}")
    
    def _calculate_slippage(self, position: Dict) -> float:
        """Calculate slippage cost."""
        if self.config.slippage_model == 'linear':
            # Linear slippage: 0.1% per $10k notional
            notional = position.get('notional', 0)
            return notional * 0.001 * (notional / 10000)
        elif self.config.slippage_model == 'sqrt':
            # Square root model
            notional = position.get('notional', 0)
            return np.sqrt(notional) * 0.1
        else:  # fixed
            return 5.0  # $5 per trade
    
    async def _update_equity_curve(self, timestamp: datetime):
        """Update equity curve."""
        # Calculate current portfolio value
        open_positions_value = sum(
            p.get('current_pnl', 0) for p in self.positions.values()
        )
        current_equity = self.account_value + open_positions_value
        
        # Update peak and drawdown
        if current_equity > self.peak_equity:
            self.peak_equity = current_equity
        
        drawdown = (self.peak_equity - current_equity) / self.peak_equity
        if drawdown > self.max_drawdown:
            self.max_drawdown = drawdown
        
        self.equity_curve.append({
            'timestamp': timestamp,
            'equity': current_equity,
            'drawdown': drawdown,
            'open_positions': len(self.positions)
        })
    
    async def _track_agent_activity(self, symbol: str, timestamp: datetime):
        """Track individual agent activity and decisions."""
        # Monitor message bus for agent communications
        message_history = self.trading_system.message_bus.get_history()
        
        # Track recent agent messages
        for message in message_history[-50:]:  # Last 50 messages
            agent_name = message.sender
            if agent_name in self.agent_contributions:
                self.agent_contributions[agent_name].append({
                    'timestamp': timestamp,
                    'symbol': symbol,
                    'message_type': message.message_type,
                    'payload_summary': str(message.payload)[:100]  # Truncate for storage
                })
    
    async def _track_agent_coordination(self):
        """Track how agents coordinate and make decisions together."""
        # Count signals generated vs accepted
        message_history = self.trading_system.message_bus.get_history()
        
        for message in message_history[-20:]:  # Recent messages
            if message.message_type == 'trade_request':
                self.agent_decisions['signals_generated'] += 1
            elif message.message_type == 'risk_evaluation':
                evaluation = message.payload.get('evaluation', {})
                if evaluation.get('approved', False):
                    self.agent_decisions['signals_accepted'] += 1
                else:
                    self.agent_decisions['signals_rejected'] += 1
                    if 'risk' in str(evaluation.get('reason', '')).lower():
                        self.agent_decisions['risk_vetoes'] += 1
    
    async def _generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive backtest performance report with agent attribution."""
        if not self.trades:
            return {'error': 'No trades executed'}
        
        trades_df = pd.DataFrame(self.trades)
        
        # Calculate metrics
        total_pnl = trades_df['pnl'].sum()
        total_return = (self.account_value - self.config.initial_capital) / self.config.initial_capital
        
        winning_trades = trades_df[trades_df['pnl'] > 0]
        losing_trades = trades_df[trades_df['pnl'] <= 0]
        
        win_rate = len(winning_trades) / len(trades_df) if len(trades_df) > 0 else 0
        avg_win = winning_trades['pnl'].mean() if len(winning_trades) > 0 else 0
        avg_loss = losing_trades['pnl'].mean() if len(losing_trades) > 0 else 0
        
        # Sharpe ratio (simplified)
        returns = trades_df['pnl'] / self.config.initial_capital
        sharpe = returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0
        
        # Sortino ratio
        downside_returns = returns[returns < 0]
        sortino = returns.mean() / downside_returns.std() * np.sqrt(252) if len(downside_returns) > 0 and downside_returns.std() > 0 else 0
        
        # Agent activity summary
        agent_activity = {}
        for agent_name, contributions in self.agent_contributions.items():
            agent_activity[agent_name] = {
                'total_analyses': len(contributions),
                'analyses_per_day': len(contributions) / max(1, (self.config.end_date - self.config.start_date).days)
            }
        
        report = {
            'summary': {
                'start_date': self.config.start_date.isoformat(),
                'end_date': self.config.end_date.isoformat(),
                'initial_capital': self.config.initial_capital,
                'final_capital': self.account_value,
                'total_return': total_return,
                'total_return_pct': total_return * 100,
                'total_pnl': total_pnl,
                'max_drawdown': self.max_drawdown,
                'max_drawdown_pct': self.max_drawdown * 100
            },
            'trades': {
                'total_trades': len(trades_df),
                'winning_trades': len(winning_trades),
                'losing_trades': len(losing_trades),
                'win_rate': win_rate,
                'avg_win': avg_win,
                'avg_loss': avg_loss,
                'profit_factor': abs(winning_trades['pnl'].sum() / losing_trades['pnl'].sum()) if losing_trades['pnl'].sum() != 0 else float('inf')
            },
            'performance': {
                'sharpe_ratio': sharpe,
                'sortino_ratio': sortino,
                'total_commission': trades_df['commission'].sum() if 'commission' in trades_df.columns else 0
            },
            'agent_coordination': {
                'signals_generated': self.agent_decisions['signals_generated'],
                'signals_accepted': self.agent_decisions['signals_accepted'],
                'signals_rejected': self.agent_decisions['signals_rejected'],
                'risk_vetoes': self.agent_decisions['risk_vetoes'],
                'acceptance_rate': self.agent_decisions['signals_accepted'] / max(1, self.agent_decisions['signals_generated'])
            },
            'agent_activity': agent_activity,
            'equity_curve': self.equity_curve,
            'trades_detail': trades_df.to_dict('records')
        }
        
        return report


async def run_backtest(config: BacktestConfig, trading_system):
    """Run a backtest."""
    engine = BacktestEngine(config, trading_system)
    return await engine.run()

