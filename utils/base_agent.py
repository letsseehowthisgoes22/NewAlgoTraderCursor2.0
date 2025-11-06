"""
Base Agent class for all specialized agents.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime
import asyncio
import logging

from utils.message_bus import MessageBus, Message


class BaseAgent(ABC):
    """Base class for all trading agents."""
    
    def __init__(self, agent_name: str, message_bus: MessageBus, config: Dict[str, Any]):
        self.agent_name = agent_name
        self.message_bus = message_bus
        self.config = config
        self.logger = logging.getLogger(f"agent.{agent_name}")
        self._running = False
        self._last_update = None
        
    async def initialize(self):
        """Initialize the agent."""
        await self.message_bus.subscribe('all', self._handle_message)
        self.logger.info(f"{self.agent_name} initialized")
        
    async def _handle_message(self, message: Message):
        """Handle incoming messages."""
        # Override in subclasses for specific message handling
        pass
    
    async def start(self):
        """Start the agent."""
        self._running = True
        await self.initialize()
        self.logger.info(f"{self.agent_name} started")
        
    async def stop(self):
        """Stop the agent."""
        self._running = False
        self.logger.info(f"{self.agent_name} stopped")
    
    async def publish(self, message_type: str, payload: Dict[str, Any], 
                     receiver: Optional[str] = None, correlation_id: Optional[str] = None):
        """Publish a message to the bus."""
        message = Message(
            sender=self.agent_name,
            receiver=receiver,
            message_type=message_type,
            payload=payload,
            timestamp=datetime.now(),
            correlation_id=correlation_id
        )
        await self.message_bus.publish(message)
    
    @abstractmethod
    async def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform analysis and return results."""
        pass
    
    def is_running(self) -> bool:
        """Check if agent is running."""
        return self._running

