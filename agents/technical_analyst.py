"""
Technical Analyst Agent
Multi-timeframe pattern recognition, support/resistance, volume profile analysis.
"""
import asyncio
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json

from utils.base_agent import BaseAgent
from utils.message_bus import Message


class TechnicalAnalystAgent(BaseAgent):
    """Performs technical analysis using multiple indicators and timeframes."""
    
    def __init__(self, message_bus, config: Dict[str, Any]):
        super().__init__("technical_analyst", message_bus, config)
        self.data_provider = None  # Will be set to data provider instance
        self.timeframes = ['1h', '4h', '1d', '1w']
        
    async def initialize(self):
        """Initialize the agent."""
        await super().initialize()
        await self.message_bus.subscribe('technical_analysis_request', self._handle_analysis_request)
    
    async def _handle_analysis_request(self, message: Message):
        """Handle requests for technical analysis."""
        symbol = message.payload.get('symbol')
        if symbol:
            result = await self.analyze({'symbol': symbol})
            await self.publish(
                'technical_analysis_result',
                {'symbol': symbol, 'analysis': result},
                receiver=message.sender,
                correlation_id=message.correlation_id
            )
    
    async def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform technical analysis."""
        symbol = context.get('symbol')
        if not symbol:
            return {'error': 'Symbol required'}
        
        self.logger.info(f"Analyzing technicals for {symbol}")
        
        # Analyze multiple timeframes
        analyses = {}
        for timeframe in self.timeframes:
            analyses[timeframe] = await self._analyze_timeframe(symbol, timeframe)
        
        # Multi-timeframe confluence
        confluence = self._calculate_confluence(analyses)
        
        # Pattern recognition
        patterns = await self._identify_patterns(symbol, analyses)
        
        return {
            'symbol': symbol,
            'timestamp': datetime.now().isoformat(),
            'timeframe_analyses': analyses,
            'confluence': confluence,
            'patterns': patterns,
            'support_levels': confluence.get('support_levels', []),
            'resistance_levels': confluence.get('resistance_levels', []),
            'trend': confluence.get('trend', 'neutral'),
            'momentum': confluence.get('momentum', 'neutral'),
            'recommendation': confluence.get('recommendation', 'hold')
        }
    
    async def _analyze_timeframe(self, symbol: str, timeframe: str) -> Dict[str, Any]:
        """Analyze a specific timeframe."""
        # Fetch price data (would integrate with data provider)
        # For now, return placeholder structure
        
        # Calculate indicators
        indicators = {
            'sma_50': None,
            'sma_150': None,
            'sma_200': None,
            'williams_r': None,
            'volume_profile': None,
            'rsi': None,
            'macd': None
        }
        
        # Support/Resistance levels
        support_resistance = {
            'support': [],
            'resistance': []
        }
        
        return {
            'timeframe': timeframe,
            'indicators': indicators,
            'support_resistance': support_resistance,
            'trend': 'neutral',
            'momentum': 'neutral'
        }
    
    def _calculate_confluence(self, analyses: Dict[str, Dict]) -> Dict[str, Any]:
        """Calculate multi-timeframe confluence."""
        # Aggregate support/resistance levels across timeframes
        all_support = []
        all_resistance = []
        
        for tf, analysis in analyses.items():
            sr = analysis.get('support_resistance', {})
            all_support.extend(sr.get('support', []))
            all_resistance.extend(sr.get('resistance', []))
        
        # Find confluence zones (levels that appear in multiple timeframes)
        support_confluence = self._find_confluence_zones(all_support)
        resistance_confluence = self._find_confluence_zones(all_resistance)
        
        # Determine overall trend
        trends = [a.get('trend', 'neutral') for a in analyses.values()]
        overall_trend = self._aggregate_trends(trends)
        
        return {
            'support_levels': support_confluence,
            'resistance_levels': resistance_confluence,
            'trend': overall_trend,
            'momentum': 'neutral',  # Would calculate from indicators
            'recommendation': self._generate_recommendation(overall_trend, support_confluence, resistance_confluence)
        }
    
    def _find_confluence_zones(self, levels: List[float], threshold: float = 0.02) -> List[float]:
        """Find price levels that cluster together (confluence zones)."""
        if not levels:
            return []
        
        levels = sorted(levels)
        clusters = []
        current_cluster = [levels[0]]
        
        for level in levels[1:]:
            if abs(level - current_cluster[-1]) / current_cluster[-1] <= threshold:
                current_cluster.append(level)
            else:
                if len(current_cluster) >= 2:  # Confluence requires multiple touches
                    clusters.append(np.mean(current_cluster))
                current_cluster = [level]
        
        if len(current_cluster) >= 2:
            clusters.append(np.mean(current_cluster))
        
        return clusters
    
    def _aggregate_trends(self, trends: List[str]) -> str:
        """Aggregate trends from multiple timeframes."""
        bullish = trends.count('bullish')
        bearish = trends.count('bearish')
        neutral = trends.count('neutral')
        
        if bullish > bearish and bullish > neutral:
            return 'bullish'
        elif bearish > bullish and bearish > neutral:
            return 'bearish'
        return 'neutral'
    
    def _generate_recommendation(self, trend: str, support: List[float], 
                                resistance: List[float]) -> str:
        """Generate trading recommendation."""
        if trend == 'bullish' and support:
            return 'buy'
        elif trend == 'bearish' and resistance:
            return 'sell'
        return 'hold'
    
    async def _identify_patterns(self, symbol: str, analyses: Dict) -> List[Dict[str, Any]]:
        """Identify chart patterns."""
        patterns = []
        
        # Would implement pattern recognition for:
        # - Head and shoulders
        # - Double tops/bottoms
        # - Triangles
        # - Flags and pennants
        # - Cup and handle
        
        return patterns
    
    def _calculate_williams_r(self, high: pd.Series, low: pd.Series, 
                             close: pd.Series, period: int = 14) -> pd.Series:
        """Calculate Williams %R indicator."""
        highest_high = high.rolling(window=period).max()
        lowest_low = low.rolling(window=period).min()
        wr = -100 * (highest_high - close) / (highest_high - lowest_low)
        return wr
    
    def _calculate_volume_profile(self, price: pd.Series, volume: pd.Series, 
                                 bins: int = 20) -> Dict[str, Any]:
        """Calculate volume profile."""
        # Price-volume distribution
        price_bins = pd.cut(price, bins=bins)
        volume_by_price = volume.groupby(price_bins).sum()
        
        poc = volume_by_price.idxmax()  # Point of Control (highest volume)
        value_area = volume_by_price.nlargest(int(bins * 0.7)).index  # 70% value area
        
        return {
            'poc': poc,
            'value_area': value_area.tolist(),
            'distribution': volume_by_price.to_dict()
        }

