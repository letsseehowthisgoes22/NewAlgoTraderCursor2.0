"""
Message Bus for inter-agent communication.
Implements pub/sub pattern for agent coordination.
"""
import asyncio
from typing import Dict, List, Callable, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import json


@dataclass
class Message:
    """Structured message for agent communication."""
    sender: str
    receiver: Optional[str]  # None for broadcast
    message_type: str
    payload: Dict[str, Any]
    timestamp: datetime
    correlation_id: Optional[str] = None

    def to_json(self) -> str:
        """Serialize message to JSON."""
        return json.dumps({
            'sender': self.sender,
            'receiver': self.receiver,
            'message_type': self.message_type,
            'payload': self.payload,
            'timestamp': self.timestamp.isoformat(),
            'correlation_id': self.correlation_id
        })


class MessageBus:
    """Event bus for agent communication."""
    
    def __init__(self):
        self._subscribers: Dict[str, List[Callable]] = {}
        self._message_queue: asyncio.Queue = asyncio.Queue()
        self._running = False
        self._message_history: List[Message] = []
        self._max_history = 1000

    async def publish(self, message: Message):
        """Publish a message to the bus."""
        await self._message_queue.put(message)
        self._message_history.append(message)
        if len(self._message_history) > self._max_history:
            self._message_history.pop(0)

    async def subscribe(self, message_type: str, callback: Callable):
        """Subscribe to a message type."""
        if message_type not in self._subscribers:
            self._subscribers[message_type] = []
        self._subscribers[message_type].append(callback)

    async def unsubscribe(self, message_type: str, callback: Callable):
        """Unsubscribe from a message type."""
        if message_type in self._subscribers:
            self._subscribers[message_type].remove(callback)

    async def _process_messages(self):
        """Process messages from the queue."""
        while self._running:
            try:
                message = await asyncio.wait_for(
                    self._message_queue.get(), timeout=1.0
                )
                
                # Deliver to specific receiver if specified
                if message.receiver:
                    if message.receiver in self._subscribers:
                        for callback in self._subscribers[message.receiver]:
                            await callback(message)
                
                # Deliver to message type subscribers
                if message.message_type in self._subscribers:
                    for callback in self._subscribers[message.message_type]:
                        await callback(message)
                
                # Deliver to 'all' subscribers
                if 'all' in self._subscribers:
                    for callback in self._subscribers['all']:
                        await callback(message)
                        
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                print(f"Error processing message: {e}")

    async def start(self):
        """Start the message bus."""
        self._running = True
        asyncio.create_task(self._process_messages())

    async def stop(self):
        """Stop the message bus."""
        self._running = False

    def get_history(self, message_type: Optional[str] = None) -> List[Message]:
        """Get message history, optionally filtered by type."""
        if message_type:
            return [m for m in self._message_history if m.message_type == message_type]
        return self._message_history.copy()

