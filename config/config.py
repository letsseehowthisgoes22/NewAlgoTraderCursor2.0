"""
Configuration management for the trading system.
"""
import json
import os
from typing import Dict, Any, Optional
from pathlib import Path


class Config:
    """Configuration manager."""
    
    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            config_path = os.path.join(
                Path(__file__).parent.parent,
                'config',
                'config.json'
            )
        
        self.config_path = config_path
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or environment variables."""
        # Try to load from file
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading config file: {e}")
        
        # Default configuration
        return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration."""
        return {
            'account_size': 100000,
            'database_path': 'trading_system.db',
            'log_level': 'INFO',
            'log_file': 'trading_system.log',
            
            'api_keys': {
                'interactive_brokers': os.getenv('IBKR_API_KEY', ''),
                'openai': os.getenv('OPENAI_API_KEY', ''),
                'anthropic': os.getenv('ANTHROPIC_API_KEY', ''),
                'finnhub': os.getenv('FINNHUB_API_KEY', ''),
                'benzinga': os.getenv('BENZINGA_API_KEY', ''),
                'unusual_whales': os.getenv('UNUSUAL_WHALES_API_KEY', ''),
                'spotgamma': os.getenv('SPOTGAMMA_API_KEY', ''),
                'tanuki': os.getenv('TANUKI_API_KEY', ''),
                'reddit': {
                    'client_id': os.getenv('REDDIT_CLIENT_ID', ''),
                    'client_secret': os.getenv('REDDIT_CLIENT_SECRET', ''),
                    'user_agent': 'TradingBot/1.0'
                },
                'twitter': {
                    'bearer_token': os.getenv('TWITTER_BEARER_TOKEN', '')
                }
            },
            
            'risk_management': {
                'max_position_risk': 0.02,  # 2%
                'max_sector_exposure': 0.15,  # 15%
                'daily_loss_limit': 0.02,  # 2%
                'weekly_loss_limit': 0.06,  # 6%
                'portfolio_heat_limit': 1.5,  # 1.5x account
                'kelly_fraction': 0.25,  # 25% of full Kelly
                'max_drawdown': 0.15  # 15%
            },
            
            'strategies': {
                'iron_condor_0dte': {
                    'enabled': True,
                    'allocation': 0.30,  # 30%
                    'target_width': 50,
                    'profit_target': 0.65,
                    'max_loss': 1.0,
                    'pinning_zone_tolerance': 0.02
                },
                'weekly_credit_spread': {
                    'enabled': False,
                    'allocation': 0.25
                },
                'jade_lizard': {
                    'enabled': False,
                    'allocation': 0.20
                },
                'dispersion_trade': {
                    'enabled': False,
                    'allocation': 0.15
                },
                'vol_of_vol_hedge': {
                    'enabled': False,
                    'allocation': 0.10
                }
            },
            
            'regime_detection': {
                'vix_threshold_low': 20,
                'vix_threshold_high': 22,
                'hmm_states': 3,
                'regime_accuracy_target': 0.70
            },
            
            'llm': {
                'provider': 'anthropic',  # or 'openai'
                'model': 'claude-sonnet-4',
                'temperature': 0.3,
                'max_tokens': 4000
            },
            
            'interactive_brokers': {
                'host': '127.0.0.1',
                'port': 7497,  # TWS paper trading port
                'client_id': 1
            },
            
            'data_providers': {
                'thetadata': {
                    'enabled': False,
                    'username': os.getenv('THETADATA_USERNAME', ''),
                    'password': os.getenv('THETADATA_PASSWORD', '')
                }
            },
            
            'user_agent': 'TradingBot/1.0 (contact@example.com)'
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        return value if value is not None else default
    
    def set(self, key: str, value: Any):
        """Set configuration value."""
        keys = key.split('.')
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
    
    def save(self):
        """Save configuration to file."""
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)

