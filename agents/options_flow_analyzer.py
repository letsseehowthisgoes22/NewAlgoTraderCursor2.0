"""
Options Flow Analyzer Agent
Scans unusual activity via Unusual Whales API, GEX positioning, put/call ratios.
"""
import asyncio
import aiohttp
from typing import Dict, Any, List, Optional
from datetime import datetime
import json
import numpy as np

from utils.base_agent import BaseAgent
from utils.message_bus import Message


class OptionsFlowAnalyzerAgent(BaseAgent):
    """Analyzes options flow, GEX, and unusual activity."""
    
    def __init__(self, message_bus, config: Dict[str, Any]):
        super().__init__("options_flow_analyzer", message_bus, config)
        self.api_keys = config.get('api_keys', {})
        self.unusual_whales_key = self.api_keys.get('unusual_whales')
        self.spotgamma_key = self.api_keys.get('spotgamma')
        self.tanuki_key = self.api_keys.get('tanuki')
        
    async def initialize(self):
        """Initialize the agent."""
        await super().initialize()
        await self.message_bus.subscribe('options_flow_request', self._handle_analysis_request)
    
    async def _handle_analysis_request(self, message: Message):
        """Handle requests for options flow analysis."""
        symbol = message.payload.get('symbol')
        if symbol:
            result = await self.analyze({'symbol': symbol})
            await self.publish(
                'options_flow_result',
                {'symbol': symbol, 'analysis': result},
                receiver=message.sender,
                correlation_id=message.correlation_id
            )
    
    async def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform options flow analysis."""
        symbol = context.get('symbol')
        if not symbol:
            return {'error': 'Symbol required'}
        
        self.logger.info(f"Analyzing options flow for {symbol}")
        
        # Gather data from multiple sources
        unusual_activity = await self._fetch_unusual_activity(symbol)
        gex_data = await self._fetch_gex_positioning(symbol)
        put_call_ratio = await self._calculate_put_call_ratio(symbol)
        dark_pool_data = await self._fetch_dark_pool_prints(symbol)
        
        # Bayesian filtering for signal quality
        signal_quality = self._assess_signal_quality(
            unusual_activity, gex_data, put_call_ratio, dark_pool_data
        )
        
        return {
            'symbol': symbol,
            'timestamp': datetime.now().isoformat(),
            'unusual_activity': unusual_activity,
            'gex_positioning': gex_data,
            'put_call_ratio': put_call_ratio,
            'dark_pool_prints': dark_pool_data,
            'signal_quality': signal_quality,
            'recommendation': signal_quality.get('recommendation', 'neutral'),
            'confidence': signal_quality.get('confidence', 0.5)
        }
    
    async def _fetch_unusual_activity(self, symbol: str) -> Dict[str, Any]:
        """Fetch unusual options activity from Unusual Whales API."""
        if not self.unusual_whales_key:
            return {'activities': [], 'signal_strength': 0.5}
        
        try:
            url = f"https://api.unusualwhales.com/api/v1/options/flow"
            headers = {'Authorization': f'Bearer {self.unusual_whales_key}'}
            params = {'symbol': symbol, 'limit': 50}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return {
                            'activities': data.get('data', [])[:20],
                            'signal_strength': self._calculate_signal_strength(data.get('data', []))
                        }
        except Exception as e:
            self.logger.error(f"Error fetching unusual activity: {e}")
        
        return {'activities': [], 'signal_strength': 0.5}
    
    async def _fetch_gex_positioning(self, symbol: str) -> Dict[str, Any]:
        """Fetch Gamma Exposure (GEX) data from SpotGamma or TanukiTrade."""
        # SpotGamma API integration
        if self.spotgamma_key:
            try:
                # Would integrate with SpotGamma API
                pass
            except Exception as e:
                self.logger.error(f"Error fetching SpotGamma data: {e}")
        
        # TanukiTrade API integration
        if self.tanuki_key:
            try:
                # Would integrate with TanukiTrade API
                pass
            except Exception as e:
                self.logger.error(f"Error fetching TanukiTrade data: {e}")
        
        # Return placeholder structure
        return {
            'call_gex': 0,
            'put_gex': 0,
            'net_gex': 0,
            'zero_gamma_level': None,
            'max_pain': None
        }
    
    async def _calculate_put_call_ratio(self, symbol: str) -> Dict[str, Any]:
        """Calculate put/call ratio."""
        # Would fetch from options data provider
        return {
            'total_put_call_ratio': 1.0,
            'volume_put_call_ratio': 1.0,
            'open_interest_put_call_ratio': 1.0,
            'interpretation': 'neutral'
        }
    
    async def _fetch_dark_pool_prints(self, symbol: str) -> Dict[str, Any]:
        """Fetch dark pool print data."""
        # Dark pool data integration
        return {
            'prints': [],
            'total_volume': 0,
            'average_size': 0
        }
    
    def _calculate_signal_strength(self, activities: List[Dict]) -> float:
        """Calculate signal strength from unusual activities."""
        if not activities:
            return 0.5
        
        # Weight by volume, premium, and recency
        total_premium = sum(a.get('premium', 0) for a in activities)
        total_volume = sum(a.get('volume', 0) for a in activities)
        
        # Normalize to 0-1 scale
        strength = min(1.0, (total_premium / 1000000) * 0.5 + (total_volume / 10000) * 0.5)
        return strength
    
    def _assess_signal_quality(self, unusual: Dict, gex: Dict, 
                              pcr: Dict, dark_pool: Dict) -> Dict[str, Any]:
        """Use Bayesian filtering to assess signal quality."""
        # Bayesian approach: combine multiple signals with prior probabilities
        
        # Prior: neutral signal
        prior_bullish = 0.5
        prior_bearish = 0.5
        
        # Evidence from unusual activity
        unusual_signal = unusual.get('signal_strength', 0.5)
        if unusual_signal > 0.6:
            likelihood_bullish = 0.7
            likelihood_bearish = 0.3
        elif unusual_signal < 0.4:
            likelihood_bullish = 0.3
            likelihood_bearish = 0.7
        else:
            likelihood_bullish = 0.5
            likelihood_bearish = 0.5
        
        # Evidence from GEX
        net_gex = gex.get('net_gex', 0)
        if net_gex > 0:
            gex_likelihood_bullish = 0.6
            gex_likelihood_bearish = 0.4
        else:
            gex_likelihood_bullish = 0.4
            gex_likelihood_bearish = 0.6
        
        # Evidence from put/call ratio
        pcr_value = pcr.get('total_put_call_ratio', 1.0)
        if pcr_value < 0.8:  # More calls than puts
            pcr_likelihood_bullish = 0.65
            pcr_likelihood_bearish = 0.35
        elif pcr_value > 1.2:  # More puts than calls
            pcr_likelihood_bullish = 0.35
            pcr_likelihood_bearish = 0.65
        else:
            pcr_likelihood_bullish = 0.5
            pcr_likelihood_bearish = 0.5
        
        # Combine evidence (simplified Bayesian update)
        posterior_bullish = (prior_bullish * likelihood_bullish * 
                            gex_likelihood_bullish * pcr_likelihood_bullish)
        posterior_bearish = (prior_bearish * likelihood_bearish * 
                            gex_likelihood_bearish * pcr_likelihood_bearish)
        
        # Normalize
        total = posterior_bullish + posterior_bearish
        if total > 0:
            posterior_bullish /= total
            posterior_bearish /= total
        
        # Determine recommendation
        if posterior_bullish > 0.6:
            recommendation = 'bullish'
            confidence = posterior_bullish
        elif posterior_bearish > 0.6:
            recommendation = 'bearish'
            confidence = posterior_bearish
        else:
            recommendation = 'neutral'
            confidence = 0.5
        
        return {
            'recommendation': recommendation,
            'confidence': confidence,
            'bullish_probability': posterior_bullish,
            'bearish_probability': posterior_bearish,
            'signal_quality': 'high' if confidence > 0.7 else 'medium' if confidence > 0.55 else 'low'
        }

