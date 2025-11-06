"""
Bull/Bear Debater Agents
Two adversarial agents that debate trading thesis and expose risks.
"""
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
import json

from utils.base_agent import BaseAgent
from utils.message_bus import Message


class BullDebaterAgent(BaseAgent):
    """Bull agent that identifies supportive evidence."""
    
    def __init__(self, message_bus, config: Dict[str, Any]):
        super().__init__("bull_debater", message_bus, config)
        self.api_keys = config.get('api_keys', {})
        self.llm_config = config.get('llm', {})
        
    async def initialize(self):
        """Initialize the agent."""
        await super().initialize()
        await self.message_bus.subscribe('debate_request', self._handle_debate_request)
    
    async def _handle_debate_request(self, message: Message):
        """Handle debate requests."""
        symbol = message.payload.get('symbol')
        context = message.payload.get('context', {})
        
        if symbol:
            result = await self.analyze({'symbol': symbol, 'context': context})
            await self.publish(
                'bull_argument',
                {'symbol': symbol, 'argument': result},
                receiver='bear_debater',
                correlation_id=message.correlation_id
            )
    
    async def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate bull argument."""
        symbol = context.get('symbol')
        analysis_context = context.get('context', {})
        
        self.logger.info(f"Generating bull argument for {symbol}")
        
        # Gather supportive evidence
        fundamental = analysis_context.get('fundamental', {})
        sentiment = analysis_context.get('sentiment', {})
        technical = analysis_context.get('technical', {})
        options_flow = analysis_context.get('options_flow', {})
        
        # Generate structured bull argument
        argument = await self._generate_bull_argument(
            symbol, fundamental, sentiment, technical, options_flow
        )
        
        return {
            'symbol': symbol,
            'timestamp': datetime.now().isoformat(),
            'position': 'bullish',
            'key_points': argument.get('key_points', []),
            'supporting_evidence': argument.get('evidence', []),
            'price_target': argument.get('price_target', None),
            'time_horizon': argument.get('time_horizon', None),
            'confidence': argument.get('confidence', 0.5),
            'risk_factors': argument.get('risk_factors', [])
        }
    
    async def _generate_bull_argument(self, symbol: str, fundamental: Dict,
                                     sentiment: Dict, technical: Dict,
                                     options_flow: Dict) -> Dict[str, Any]:
        """Generate bull argument using LLM."""
        prompt = f"""
        As a bullish analyst, construct a compelling argument for {symbol} based on:
        
        Fundamental Analysis: {json.dumps(fundamental, indent=2)}
        Sentiment Analysis: {json.dumps(sentiment, indent=2)}
        Technical Analysis: {json.dumps(technical, indent=2)}
        Options Flow: {json.dumps(options_flow, indent=2)}
        
        Provide:
        1. Key bullish points (3-5 points)
        2. Supporting evidence from each analysis
        3. Price target with rationale
        4. Time horizon
        5. Confidence level (0-1)
        6. Acknowledged risk factors
        
        Return JSON:
        {{
            "key_points": ["point1", "point2"],
            "evidence": ["evidence1", "evidence2"],
            "price_target": target_price,
            "time_horizon": "days/weeks",
            "confidence": 0.0-1.0,
            "risk_factors": ["risk1", "risk2"]
        }}
        """
        
        try:
            argument = await self._call_llm(prompt)
            return json.loads(argument) if isinstance(argument, str) else argument
        except Exception as e:
            self.logger.error(f"Error generating bull argument: {e}")
            return {
                'key_points': [],
                'evidence': [],
                'price_target': None,
                'time_horizon': None,
                'confidence': 0.5,
                'risk_factors': []
            }
    
    async def _call_llm(self, prompt: str) -> str:
        """Call LLM for argument generation."""
        try:
            from utils.llm_provider import LLMProvider
            llm = LLMProvider({
                'api_keys': self.api_keys,
                'llm': self.llm_config
            })
            
            system_prompt = """You are a bullish analyst. Construct compelling arguments
            with key points, evidence, price targets, and acknowledged risk factors. Return JSON."""
            
            response = await llm.call(
                prompt,
                system_prompt=system_prompt,
                temperature=0.4  # Slightly higher for creative arguments
            )
            return response
        except Exception as e:
            self.logger.error(f"Error calling LLM: {e}")
            return '{"key_points": [], "evidence": [], "confidence": 0.5}'


class BearDebaterAgent(BaseAgent):
    """Bear agent that exposes logical flaws and risks."""
    
    def __init__(self, message_bus, config: Dict[str, Any]):
        super().__init__("bear_debater", message_bus, config)
        self.api_keys = config.get('api_keys', {})
        self.llm_config = config.get('llm', {})
        
    async def initialize(self):
        """Initialize the agent."""
        await super().initialize()
        await self.message_bus.subscribe('debate_request', self._handle_debate_request)
        await self.message_bus.subscribe('bull_argument', self._handle_bull_argument)
    
    async def _handle_debate_request(self, message: Message):
        """Handle debate requests."""
        symbol = message.payload.get('symbol')
        context = message.payload.get('context', {})
        
        if symbol:
            result = await self.analyze({'symbol': symbol, 'context': context})
            await self.publish(
                'bear_argument',
                {'symbol': symbol, 'argument': result},
                receiver='bull_debater',
                correlation_id=message.correlation_id
            )
    
    async def _handle_bull_argument(self, message: Message):
        """Counter bull argument with bear perspective."""
        symbol = message.payload.get('symbol')
        bull_argument = message.payload.get('argument', {})
        
        counter = await self._counter_bull_argument(symbol, bull_argument)
        await self.publish(
            'bear_counter',
            {'symbol': symbol, 'counter': counter},
            receiver=message.sender,
            correlation_id=message.correlation_id
        )
    
    async def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate bear argument."""
        symbol = context.get('symbol')
        analysis_context = context.get('context', {})
        
        self.logger.info(f"Generating bear argument for {symbol}")
        
        # Gather bearish evidence
        fundamental = analysis_context.get('fundamental', {})
        sentiment = analysis_context.get('sentiment', {})
        technical = analysis_context.get('technical', {})
        options_flow = analysis_context.get('options_flow', {})
        
        # Generate structured bear argument
        argument = await self._generate_bear_argument(
            symbol, fundamental, sentiment, technical, options_flow
        )
        
        return {
            'symbol': symbol,
            'timestamp': datetime.now().isoformat(),
            'position': 'bearish',
            'key_points': argument.get('key_points', []),
            'risk_factors': argument.get('risk_factors', []),
            'logical_flaws': argument.get('flaws', []),
            'price_target': argument.get('price_target', None),
            'time_horizon': argument.get('time_horizon', None),
            'confidence': argument.get('confidence', 0.5)
        }
    
    async def _generate_bear_argument(self, symbol: str, fundamental: Dict,
                                     sentiment: Dict, technical: Dict,
                                     options_flow: Dict) -> Dict[str, Any]:
        """Generate bear argument using LLM."""
        prompt = f"""
        As a bearish analyst, construct a critical argument against {symbol} based on:
        
        Fundamental Analysis: {json.dumps(fundamental, indent=2)}
        Sentiment Analysis: {json.dumps(sentiment, indent=2)}
        Technical Analysis: {json.dumps(technical, indent=2)}
        Options Flow: {json.dumps(options_flow, indent=2)}
        
        Provide:
        1. Key bearish points (3-5 points)
        2. Risk factors and weaknesses
        3. Logical flaws in bullish thesis
        4. Price target (downside)
        5. Time horizon
        6. Confidence level (0-1)
        
        Return JSON:
        {{
            "key_points": ["point1", "point2"],
            "risk_factors": ["risk1", "risk2"],
            "flaws": ["flaw1", "flaw2"],
            "price_target": target_price,
            "time_horizon": "days/weeks",
            "confidence": 0.0-1.0
        }}
        """
        
        try:
            argument = await self._call_llm(prompt)
            return json.loads(argument) if isinstance(argument, str) else argument
        except Exception as e:
            self.logger.error(f"Error generating bear argument: {e}")
            return {
                'key_points': [],
                'risk_factors': [],
                'flaws': [],
                'price_target': None,
                'time_horizon': None,
                'confidence': 0.5
            }
    
    async def _counter_bull_argument(self, symbol: str, bull_argument: Dict) -> Dict[str, Any]:
        """Counter a bull argument with bear perspective."""
        prompt = f"""
        Counter this bullish argument for {symbol}:
        {json.dumps(bull_argument, indent=2)}
        
        Identify:
        1. Logical flaws in the argument
        2. Overlooked risk factors
        3. Weaknesses in supporting evidence
        4. Alternative bearish interpretation
        
        Return JSON with counter-arguments.
        """
        
        try:
            counter = await self._call_llm(prompt)
            return json.loads(counter) if isinstance(counter, str) else counter
        except Exception as e:
            self.logger.error(f"Error countering bull argument: {e}")
            return {'counter_points': [], 'flaws': []}
    
    async def _call_llm(self, prompt: str) -> str:
        """Call LLM for argument generation."""
        try:
            from utils.llm_provider import LLMProvider
            llm = LLMProvider({
                'api_keys': self.api_keys,
                'llm': self.llm_config
            })
            
            system_prompt = """You are a bearish analyst. Construct critical arguments
            identifying risks, logical flaws, and bearish scenarios. Return JSON."""
            
            response = await llm.call(
                prompt,
                system_prompt=system_prompt,
                temperature=0.4
            )
            return response
        except Exception as e:
            self.logger.error(f"Error calling LLM: {e}")
            return '{"key_points": [], "risk_factors": [], "confidence": 0.5}'

