"""
Fundamental Analyst Agent
Processes earnings calls, SEC filings, quarterly reports using GPT-4 128K context.
"""
import asyncio
import aiohttp
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json

from utils.base_agent import BaseAgent
from utils.message_bus import Message


class FundamentalAnalystAgent(BaseAgent):
    """Analyzes fundamental data from SEC filings, earnings, and reports."""
    
    def __init__(self, message_bus, config: Dict[str, Any]):
        super().__init__("fundamental_analyst", message_bus, config)
        self.api_keys = config.get('api_keys', {})
        self.llm_config = config.get('llm', {})
        self.edgar_base_url = "https://data.sec.gov/api/xbrl"
        self.user_agent = config.get('user_agent', 'TradingBot/1.0')
        
    async def initialize(self):
        """Initialize the agent."""
        await super().initialize()
        await self.message_bus.subscribe('fundamental_analysis_request', self._handle_analysis_request)
        
    async def _handle_analysis_request(self, message: Message):
        """Handle requests for fundamental analysis."""
        symbol = message.payload.get('symbol')
        if symbol:
            result = await self.analyze({'symbol': symbol})
            await self.publish(
                'fundamental_analysis_result',
                {'symbol': symbol, 'analysis': result},
                receiver=message.sender,
                correlation_id=message.correlation_id
            )
    
    async def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform fundamental analysis."""
        symbol = context.get('symbol')
        if not symbol:
            return {'error': 'Symbol required'}
        
        self.logger.info(f"Analyzing fundamentals for {symbol}")
        
        # Gather data from multiple sources
        sec_filings = await self._fetch_sec_filings(symbol)
        earnings_data = await self._fetch_earnings_data(symbol)
        financial_metrics = await self._extract_financial_metrics(sec_filings)
        
        # Generate LLM analysis
        analysis = await self._generate_llm_analysis(
            symbol, sec_filings, earnings_data, financial_metrics
        )
        
        return {
            'symbol': symbol,
            'timestamp': datetime.now().isoformat(),
            'sec_filings': sec_filings,
            'earnings_data': earnings_data,
            'financial_metrics': financial_metrics,
            'llm_analysis': analysis,
            'confidence_score': analysis.get('confidence', 0.5),
            'scenarios': analysis.get('scenarios', [])
        }
    
    async def _fetch_sec_filings(self, symbol: str) -> List[Dict[str, Any]]:
        """Fetch recent SEC filings from EDGAR API."""
        try:
            # EDGAR API requires proper user agent
            headers = {'User-Agent': self.user_agent}
            cik = await self._get_cik_from_symbol(symbol)
            
            if not cik:
                return []
            
            # Fetch recent 10-K and 10-Q filings
            url = f"{self.edgar_base_url}/companyconcept/CIK{cik.zfill(10)}/us-gaap/Revenues.json"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._parse_filings(data)
        except Exception as e:
            self.logger.error(f"Error fetching SEC filings: {e}")
        return []
    
    async def _get_cik_from_symbol(self, symbol: str) -> Optional[str]:
        """Get CIK number from ticker symbol."""
        # In production, use SEC company tickers JSON or maintain mapping
        # For now, return None (would need actual CIK lookup)
        return None
    
    def _parse_filings(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Parse SEC filing data."""
        # Parse and structure filing data
        return []
    
    async def _fetch_earnings_data(self, symbol: str) -> Dict[str, Any]:
        """Fetch earnings data from earnings calendar API."""
        # Integrate with earnings calendar API
        # For now, return placeholder
        return {
            'next_earnings_date': None,
            'estimated_eps': None,
            'previous_eps': None
        }
    
    def _extract_financial_metrics(self, filings: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract key financial metrics from filings."""
        return {
            'revenue_growth': None,
            'earnings_growth': None,
            'debt_to_equity': None,
            'current_ratio': None,
            'roe': None,
            'roa': None
        }
    
    async def _generate_llm_analysis(self, symbol: str, filings: List[Dict], 
                                    earnings: Dict, metrics: Dict) -> Dict[str, Any]:
        """Generate analysis using GPT-4 with structured output."""
        prompt = f"""
        Analyze the fundamental data for {symbol} and provide a structured analysis.
        
        Financial Metrics:
        {json.dumps(metrics, indent=2)}
        
        Earnings Data:
        {json.dumps(earnings, indent=2)}
        
        Provide:
        1. Overall assessment (bullish/bearish/neutral)
        2. Probability-weighted scenarios (3 scenarios with probabilities)
        3. Key risk factors
        4. Confidence score (0-1)
        5. Recommendation for options trading strategy
        
        Return as JSON with this structure:
        {{
            "assessment": "bullish|bearish|neutral",
            "confidence": 0.0-1.0,
            "scenarios": [
                {{"name": "scenario_name", "probability": 0.0-1.0, "description": "..."}}
            ],
            "risk_factors": ["risk1", "risk2"],
            "trading_recommendation": "call|put|neutral",
            "rationale": "..."
        }}
        """
        
        # Call GPT-4 API
        try:
            analysis = await self._call_llm(prompt)
            return json.loads(analysis) if isinstance(analysis, str) else analysis
        except Exception as e:
            self.logger.error(f"Error generating LLM analysis: {e}")
            return {
                'assessment': 'neutral',
                'confidence': 0.5,
                'scenarios': [],
                'risk_factors': [],
                'trading_recommendation': 'neutral',
                'rationale': 'Analysis unavailable'
            }
    
    async def _call_llm(self, prompt: str) -> str:
        """Call LLM API for analysis."""
        try:
            from utils.llm_provider import LLMProvider
            llm = LLMProvider({
                'api_keys': self.api_keys,
                'llm': self.llm_config
            })
            
            system_prompt = """You are a financial analyst specializing in fundamental analysis.
            Analyze the provided data and return structured JSON with assessment, confidence, scenarios, and risk factors."""
            
            response = await llm.call(
                prompt,
                system_prompt=system_prompt,
                temperature=0.3
            )
            return response
        except Exception as e:
            self.logger.error(f"Error calling LLM: {e}")
            return '{"assessment": "neutral", "confidence": 0.5, "scenarios": []}'

