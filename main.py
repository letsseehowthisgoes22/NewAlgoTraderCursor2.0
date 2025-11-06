"""
Main orchestration file for the multi-agent trading system.
"""
import asyncio
import logging
import signal
import sys
from datetime import datetime
from typing import Dict, Any, List

from utils.message_bus import MessageBus
from utils.base_agent import BaseAgent
from config.config import Config
from database.models import create_database, get_session

# Import agents
from agents.fundamental_analyst import FundamentalAnalystAgent
from agents.sentiment_analyst import SentimentAnalystAgent
from agents.technical_analyst import TechnicalAnalystAgent
from agents.options_flow_analyzer import OptionsFlowAnalyzerAgent
from agents.bull_bear_debater import BullDebaterAgent, BearDebaterAgent
from agents.risk_manager import RiskManagerAgent
from agents.trade_execution_optimizer import TradeExecutionOptimizerAgent

# Import strategies
from strategies.iron_condor_0dte import IronCondor0DTEStrategy
from strategies.weekly_credit_spread import WeeklyCreditSpreadStrategy
from strategies.jade_lizard import JadeLizardStrategy
from strategies.dispersion_trade import DispersionTradeStrategy
from strategies.vol_of_vol_hedge import VolOfVolHedgeStrategy

# Import data provider
from data.data_provider import IBKRDataProvider


class TradingSystem:
    """Main trading system orchestrator."""
    
    def __init__(self, config_path: str = None):
        self.config = Config(config_path)
        self.message_bus = MessageBus()
        self.agents: Dict[str, BaseAgent] = {}
        self.strategies: Dict[str, Any] = {}
        self.data_provider = None
        self.running = False
        
        # Setup logging
        self._setup_logging()
        
        # Initialize database
        self.db_engine = create_database(self.config.get('database_path', 'trading_system.db'))
        self.db_session = get_session(self.db_engine)
        
        self.logger = logging.getLogger('trading_system')
    
    def _setup_logging(self):
        """Setup logging configuration."""
        log_level = getattr(logging, self.config.get('log_level', 'INFO'))
        log_file = self.config.get('log_file', 'trading_system.log')
        
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
    
    async def initialize(self):
        """Initialize all components."""
        self.logger.info("Initializing trading system...")
        
        # Initialize message bus
        await self.message_bus.start()
        
        # Initialize data provider
        self.data_provider = IBKRDataProvider(self.config.config)
        await self.data_provider.initialize()
        
        # Initialize agents
        await self._initialize_agents()
        
        # Initialize strategies
        await self._initialize_strategies()
        
        # Setup message subscriptions
        await self._setup_subscriptions()
        
        self.logger.info("Trading system initialized")
    
    async def _initialize_agents(self):
        """Initialize all agents."""
        agent_config = {
            'api_keys': self.config.get('api_keys', {}),
            'llm': self.config.get('llm', {}),
            'user_agent': self.config.get('user_agent', 'TradingBot/1.0')
        }
        
        # Add risk management config
        risk_config = self.config.get('risk_management', {})
        risk_config.update({
            'account_size': self.config.get('account_size', 100000)
        })
        agent_config['risk_management'] = risk_config
        
        # Create agents
        self.agents['fundamental_analyst'] = FundamentalAnalystAgent(
            self.message_bus, agent_config
        )
        self.agents['sentiment_analyst'] = SentimentAnalystAgent(
            self.message_bus, agent_config
        )
        self.agents['technical_analyst'] = TechnicalAnalystAgent(
            self.message_bus, agent_config
        )
        self.agents['options_flow_analyzer'] = OptionsFlowAnalyzerAgent(
            self.message_bus, agent_config
        )
        self.agents['bull_debater'] = BullDebaterAgent(
            self.message_bus, agent_config
        )
        self.agents['bear_debater'] = BearDebaterAgent(
            self.message_bus, agent_config
        )
        self.agents['risk_manager'] = RiskManagerAgent(
            self.message_bus, agent_config
        )
        self.agents['trade_execution_optimizer'] = TradeExecutionOptimizerAgent(
            self.message_bus, agent_config
        )
        
        # Start all agents
        for agent_name, agent in self.agents.items():
            await agent.start()
            self.logger.info(f"Agent {agent_name} started")
    
    async def _initialize_strategies(self):
        """Initialize all strategies."""
        strategies_config = self.config.get('strategies', {})
        
        # Initialize 0DTE Iron Condor strategy
        if strategies_config.get('iron_condor_0dte', {}).get('enabled', False):
            strategy_config = strategies_config['iron_condor_0dte']
            self.strategies['iron_condor_0dte'] = IronCondor0DTEStrategy(strategy_config)
            self.logger.info("Strategy iron_condor_0dte initialized")
        
        # Initialize Weekly Credit Spread strategy
        if strategies_config.get('weekly_credit_spread', {}).get('enabled', False):
            strategy_config = strategies_config['weekly_credit_spread']
            self.strategies['weekly_credit_spread'] = WeeklyCreditSpreadStrategy(strategy_config)
            self.logger.info("Strategy weekly_credit_spread initialized")
        
        # Initialize Jade Lizard strategy
        if strategies_config.get('jade_lizard', {}).get('enabled', False):
            strategy_config = strategies_config['jade_lizard']
            self.strategies['jade_lizard'] = JadeLizardStrategy(strategy_config)
            self.logger.info("Strategy jade_lizard initialized")
        
        # Initialize Dispersion Trade strategy
        if strategies_config.get('dispersion_trade', {}).get('enabled', False):
            strategy_config = strategies_config['dispersion_trade']
            self.strategies['dispersion_trade'] = DispersionTradeStrategy(strategy_config)
            self.logger.info("Strategy dispersion_trade initialized")
        
        # Initialize Vol-of-Vol Hedge strategy
        if strategies_config.get('vol_of_vol_hedge', {}).get('enabled', False):
            strategy_config = strategies_config['vol_of_vol_hedge']
            self.strategies['vol_of_vol_hedge'] = VolOfVolHedgeStrategy(strategy_config)
            self.logger.info("Strategy vol_of_vol_hedge initialized")
    
    async def _setup_subscriptions(self):
        """Setup inter-agent message subscriptions."""
        # Agents will handle their own subscriptions, but we can add system-wide ones here
        pass
    
    async def run_analysis_cycle(self, symbol: str):
        """Run a complete analysis cycle for a symbol."""
        self.logger.info(f"Running analysis cycle for {symbol}")
        
        # Gather market data
        market_data = {
            'underlying_price': await self.data_provider.get_underlying_price(symbol),
            'iv_rank': await self.data_provider.get_iv_rank(symbol)
        }
        
        # Request analyses from all agents
        correlation_id = f"analysis_{symbol}_{datetime.now().isoformat()}"
        
        # Fundamental analysis
        await self.agents['fundamental_analyst'].publish(
            'fundamental_analysis_request',
            {'symbol': symbol},
            correlation_id=correlation_id
        )
        
        # Sentiment analysis
        await self.agents['sentiment_analyst'].publish(
            'sentiment_analysis_request',
            {'symbol': symbol},
            correlation_id=correlation_id
        )
        
        # Technical analysis
        await self.agents['technical_analyst'].publish(
            'technical_analysis_request',
            {'symbol': symbol},
            correlation_id=correlation_id
        )
        
        # Options flow analysis
        await self.agents['options_flow_analyzer'].publish(
            'options_flow_request',
            {'symbol': symbol},
            correlation_id=correlation_id
        )
        
        # Wait for analyses (in production, would use proper async coordination)
        await asyncio.sleep(2)
        
        # Collect results (would be done via message bus in production)
        # For now, this is a placeholder
        
        # Trigger debate
        context = {
            'fundamental': {},  # Would contain actual results
            'sentiment': {},
            'technical': {},
            'options_flow': {}
        }
        
        await self.agents['bull_debater'].publish(
            'debate_request',
            {'symbol': symbol, 'context': context},
            correlation_id=correlation_id
        )
        
        await self.agents['bear_debater'].publish(
            'debate_request',
            {'symbol': symbol, 'context': context},
            correlation_id=correlation_id
        )
    
    async def run_strategy_cycle(self):
        """Run strategy signal generation cycle."""
        self.logger.info("Running strategy cycle")
        
        # For each enabled strategy
        for strategy_name, strategy in self.strategies.items():
            if not strategy.enabled:
                continue
            
            # Generate signals
            context = {
                'symbol': 'SPY',  # Default symbol for 0DTE
                'market_data': {
                    'underlying_price': await self.data_provider.get_underlying_price('SPY'),
                    'iv_rank': await self.data_provider.get_iv_rank('SPY')
                },
                'gex_data': {},  # Would fetch from SpotGamma
                'technical_analysis': {}  # Would have actual analysis
            }
            
            signals = await strategy.generate_signals(context)
            
            for signal in signals:
                # Validate entry
                if await strategy.validate_entry(signal):
                    # Request risk evaluation
                    await self.agents['risk_manager'].publish(
                        'trade_request',
                        {'trade': signal},
                        correlation_id=f"trade_{strategy_name}_{datetime.now().isoformat()}"
                    )
    
    async def run(self):
        """Main event loop."""
        self.running = True
        self.logger.info("Trading system started")
        
        try:
            while self.running:
                # Run analysis cycle for symbols of interest
                symbols = ['SPY']  # Would be configurable
                
                for symbol in symbols:
                    await self.run_analysis_cycle(symbol)
                
                # Run strategy cycle
                await self.run_strategy_cycle()
                
                # Sleep before next cycle
                await asyncio.sleep(60)  # Run every minute
                
        except KeyboardInterrupt:
            self.logger.info("Received shutdown signal")
        except Exception as e:
            self.logger.error(f"Error in main loop: {e}", exc_info=True)
        finally:
            await self.shutdown()
    
    async def shutdown(self):
        """Shutdown the system gracefully."""
        self.logger.info("Shutting down trading system...")
        self.running = False
        
        # Stop all agents
        for agent_name, agent in self.agents.items():
            await agent.stop()
        
        # Stop message bus
        await self.message_bus.stop()
        
        # Close database session
        if self.db_session:
            self.db_session.close()
        
        self.logger.info("Trading system shut down")


async def main():
    """Main entry point."""
    system = TradingSystem()
    await system.initialize()
    
    # Setup signal handlers
    def signal_handler(sig, frame):
        asyncio.create_task(system.shutdown())
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Run the system
    await system.run()


if __name__ == '__main__':
    asyncio.run(main())

