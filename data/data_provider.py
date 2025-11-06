"""
Data provider interface and implementations.
"""
import asyncio
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging


class DataProvider(ABC):
    """Base class for data providers."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(f"data.{self.__class__.__name__}")
    
    @abstractmethod
    async def get_underlying_price(self, symbol: str) -> float:
        """Get current underlying price."""
        pass
    
    @abstractmethod
    async def get_options_chain(self, symbol: str, expiration: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get options chain."""
        pass
    
    @abstractmethod
    async def get_iv_rank(self, symbol: str) -> float:
        """Get IV rank (0-100)."""
        pass


class IBKRDataProvider(DataProvider):
    """Interactive Brokers data provider."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.ib_config = config.get('interactive_brokers', {})
        self.client = None  # Will be set to ib_insync client
    
    async def initialize(self):
        """Initialize IBKR connection."""
        try:
            from ib_insync import IB
            self.client = IB()
            await self.client.connect(
                self.ib_config.get('host', '127.0.0.1'),
                self.ib_config.get('port', 7497),
                clientId=self.ib_config.get('client_id', 1)
            )
            self.logger.info("Connected to Interactive Brokers")
        except Exception as e:
            self.logger.error(f"Error connecting to IBKR: {e}")
    
    async def get_underlying_price(self, symbol: str) -> float:
        """Get current underlying price from IBKR."""
        if not self.client:
            await self.initialize()
        
        try:
            from ib_insync import Stock
            contract = Stock(symbol, 'SMART', 'USD')
            ticker = self.client.reqMktData(contract, '', False, False)
            await asyncio.sleep(1)  # Wait for data
            return ticker.last if ticker.last else 0.0
        except Exception as e:
            self.logger.error(f"Error getting price for {symbol}: {e}")
            return 0.0
    
    async def get_options_chain(self, symbol: str, expiration: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get options chain from IBKR."""
        # Implementation would fetch options chain
        return []
    
    async def get_iv_rank(self, symbol: str) -> float:
        """Get IV rank from IBKR."""
        # Implementation would calculate IV rank
        return 0.0


class ThetaDataProvider(DataProvider):
    """ThetaData provider."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.thetadata_config = config.get('data_providers', {}).get('thetadata', {})
        self.client = None
    
    async def initialize(self):
        """Initialize ThetaData connection."""
        # Would initialize ThetaData client
        pass
    
    async def get_underlying_price(self, symbol: str) -> float:
        """Get current underlying price from ThetaData."""
        # Implementation
        return 0.0
    
    async def get_options_chain(self, symbol: str, expiration: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get options chain from ThetaData."""
        # Implementation
        return []
    
    async def get_iv_rank(self, symbol: str) -> float:
        """Get IV rank from ThetaData."""
        # Implementation
        return 0.0

