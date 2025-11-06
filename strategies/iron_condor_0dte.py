"""
0DTE Iron Condors Strategy
Enter 2-3 PM when probabilities favor range-bound behavior.
Use SpotGamma to identify concentrated gamma levels.
"""
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime, time
import logging

from strategies.base_strategy import BaseStrategy


class IronCondor0DTEStrategy(BaseStrategy):
    """0DTE Iron Condor strategy implementation."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("iron_condor_0dte", config)
        self.entry_time_start = time(14, 0)  # 2 PM
        self.entry_time_end = time(15, 0)    # 3 PM
        self.target_width = config.get('target_width', 50)  # ±50 points
        self.profit_target = config.get('profit_target', 0.65)  # 65% of max profit
        self.max_loss = config.get('max_loss', 1.0)  # 100% of max loss
        self.pinning_zone_tolerance = config.get('pinning_zone_tolerance', 0.02)  # 2%
        
    async def generate_signals(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate 0DTE iron condor signals."""
        symbol = context.get('symbol', 'SPY')
        current_time = datetime.now().time()
        
        # Check if within entry window
        if not (self.entry_time_start <= current_time <= self.entry_time_end):
            return []
        
        # Get market data
        market_data = context.get('market_data', {})
        underlying_price = market_data.get('underlying_price', 0)
        
        if underlying_price == 0:
            self.logger.warning("No underlying price available")
            return []
        
        # Get GEX data for pinning zone
        gex_data = context.get('gex_data', {})
        zero_gamma_level = gex_data.get('zero_gamma_level', underlying_price)
        max_pain = gex_data.get('max_pain', underlying_price)
        
        # Determine pinning zone
        pinning_zone_center = (zero_gamma_level + max_pain) / 2
        pinning_zone_range = abs(zero_gamma_level - max_pain) / 2
        
        # Check if current price is near pinning zone
        price_distance_from_zone = abs(underlying_price - pinning_zone_center) / underlying_price
        
        if price_distance_from_zone > self.pinning_zone_tolerance:
            self.logger.info(f"Price {underlying_price} too far from pinning zone {pinning_zone_center}")
            return []
        
        # Get IV rank
        iv_rank = market_data.get('iv_rank', 0)
        
        # Get technical analysis
        technical = context.get('technical_analysis', {})
        trend = technical.get('trend', 'neutral')
        
        # Generate signal if conditions are met
        signal = {
            'symbol': symbol,
            'strategy': self.strategy_name,
            'type': 'iron_condor',
            'direction': 'neutral',  # Iron condors are market neutral
            'entry_time': datetime.now().isoformat(),
            'underlying_price': underlying_price,
            'pinning_zone_center': pinning_zone_center,
            'pinning_zone_range': pinning_zone_range,
            'target_width': self.target_width,
            'iv_rank': iv_rank,
            'trend': trend,
            'confidence': self._calculate_confidence(context),
            'entry_conditions_met': True
        }
        
        return [signal]
    
    def _calculate_confidence(self, context: Dict[str, Any]) -> float:
        """Calculate signal confidence."""
        confidence = 0.5  # Base confidence
        
        # Increase confidence if IV rank is high
        market_data = context.get('market_data', {})
        iv_rank = market_data.get('iv_rank', 0)
        if iv_rank > 60:
            confidence += 0.1
        elif iv_rank > 40:
            confidence += 0.05
        
        # Increase confidence if price is in pinning zone
        gex_data = context.get('gex_data', {})
        underlying_price = market_data.get('underlying_price', 0)
        zero_gamma = gex_data.get('zero_gamma_level', underlying_price)
        
        if abs(underlying_price - zero_gamma) / underlying_price < 0.01:
            confidence += 0.15
        
        # Decrease confidence if strong trend
        technical = context.get('technical_analysis', {})
        trend = technical.get('trend', 'neutral')
        if trend in ['strong_bullish', 'strong_bearish']:
            confidence -= 0.2
        
        return min(1.0, max(0.0, confidence))
    
    async def validate_entry(self, signal: Dict[str, Any]) -> bool:
        """Validate entry conditions."""
        # Check if still within entry window
        current_time = datetime.now().time()
        if not (self.entry_time_start <= current_time <= self.entry_time_end):
            return False
        
        # Check if pinning zone still valid
        underlying_price = signal.get('underlying_price', 0)
        pinning_zone_center = signal.get('pinning_zone_center', underlying_price)
        
        price_distance = abs(underlying_price - pinning_zone_center) / underlying_price
        if price_distance > self.pinning_zone_tolerance:
            return False
        
        # Check confidence threshold
        confidence = signal.get('confidence', 0.0)
        if confidence < 0.5:
            return False
        
        return True
    
    async def validate_exit(self, position: Dict[str, Any]) -> bool:
        """Validate exit conditions."""
        # Check profit target
        current_pnl = position.get('pnl', 0)
        max_profit = position.get('max_profit', 1)
        
        if max_profit > 0:
            profit_percentage = current_pnl / max_profit
            if profit_percentage >= self.profit_target:
                self.logger.info(f"Profit target reached: {profit_percentage * 100:.2f}%")
                return True
        
        # Check max loss
        max_loss = position.get('max_loss', 1)
        if max_loss > 0:
            loss_percentage = abs(current_pnl) / max_loss
            if loss_percentage >= self.max_loss:
                self.logger.warning(f"Max loss reached: {loss_percentage * 100:.2f}%")
                return True
        
        # Check time-based exit (close before market close)
        current_time = datetime.now().time()
        market_close = time(16, 0)  # 4 PM
        
        # Close 15 minutes before market close
        if current_time >= time(15, 45):
            self.logger.info("Closing position before market close")
            return True
        
        return False
    
    def get_strategy_beta_to_vix(self) -> float:
        """Get strategy beta to VIX."""
        # 0DTE iron condors have moderate sensitivity to VIX
        # Higher VIX = higher premium collected, but also higher risk
        return 0.6
    
    async def calculate_structure(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate optimal iron condor structure."""
        underlying_price = signal.get('underlying_price', 0)
        target_width = signal.get('target_width', self.target_width)
        
        # Calculate strikes
        put_short_strike = underlying_price - target_width
        put_long_strike = put_short_strike - 10  # 10 point wing
        call_short_strike = underlying_price + target_width
        call_long_strike = call_short_strike + 10  # 10 point wing
        
        return {
            'put_long_strike': put_long_strike,
            'put_short_strike': put_short_strike,
            'call_short_strike': call_short_strike,
            'call_long_strike': call_long_strike,
            'expiration': '0DTE',
            'structure_type': 'iron_condor'
        }

