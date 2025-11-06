"""
Base Strategy class for all trading strategies.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from datetime import datetime
import logging


class BaseStrategy(ABC):
    """Base class for all trading strategies."""
    
    def __init__(self, strategy_name: str, config: Dict[str, Any]):
        self.strategy_name = strategy_name
        self.config = config
        self.logger = logging.getLogger(f"strategy.{strategy_name}")
        self.allocation = config.get('allocation', 0.0)  # Portfolio allocation percentage
        self.enabled = config.get('enabled', True)
        
    @abstractmethod
    async def generate_signals(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate trading signals."""
        pass
    
    @abstractmethod
    async def validate_entry(self, signal: Dict[str, Any]) -> bool:
        """Validate if entry conditions are met."""
        pass
    
    @abstractmethod
    async def validate_exit(self, position: Dict[str, Any]) -> bool:
        """Validate if exit conditions are met."""
        pass
    
    @abstractmethod
    def get_strategy_beta_to_vix(self) -> float:
        """Get strategy's beta to VIX for portfolio heat calculation."""
        pass
    
    def get_allocation(self) -> float:
        """Get current portfolio allocation for this strategy."""
        return self.allocation
    
    def set_allocation(self, allocation: float):
        """Set portfolio allocation for this strategy."""
        self.allocation = allocation

