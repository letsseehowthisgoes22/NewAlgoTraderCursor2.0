"""
Jade Lizard Strategy
Zero upside risk structure, credit collected exceeds call spread width.
Deploy when IV rank >60, collect 70% credit from put, 30% from call spread.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from strategies.base_strategy import BaseStrategy


class JadeLizardStrategy(BaseStrategy):
    """Jade Lizard strategy implementation."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("jade_lizard", config)
        self.min_iv_rank = config.get('min_iv_rank', 60)
        self.put_credit_ratio = config.get('put_credit_ratio', 0.70)  # 70% from put
        self.call_credit_ratio = config.get('call_credit_ratio', 0.30)  # 30% from call spread
        self.profit_target = config.get('profit_target', 0.50)  # 50% profit target
        
    async def generate_signals(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate jade lizard signals."""
        symbol = context.get('symbol')
        if not symbol:
            return []
        
        # Get market data
        market_data = context.get('market_data', {})
        underlying_price = market_data.get('underlying_price', 0)
        iv_rank = market_data.get('iv_rank', 0)
        
        if underlying_price == 0:
            return []
        
        # Check IV rank requirement
        if iv_rank < self.min_iv_rank:
            self.logger.info(f"{symbol} IV rank {iv_rank} below minimum {self.min_iv_rank}")
            return []
        
        # Get technical analysis
        technical = context.get('technical_analysis', {})
        trend = technical.get('trend', 'neutral')
        
        # Jade lizards work best in neutral to slightly bullish conditions
        if trend == 'strong_bearish':
            return []
        
        signal = {
            'symbol': symbol,
            'strategy': self.strategy_name,
            'type': 'jade_lizard',
            'direction': 'neutral',  # Market neutral structure
            'entry_time': datetime.now().isoformat(),
            'underlying_price': underlying_price,
            'iv_rank': iv_rank,
            'confidence': self._calculate_confidence(context),
            'entry_conditions_met': True
        }
        
        return [signal]
    
    def _calculate_confidence(self, context: Dict[str, Any]) -> float:
        """Calculate signal confidence."""
        confidence = 0.5
        
        # Higher IV rank = higher confidence
        market_data = context.get('market_data', {})
        iv_rank = market_data.get('iv_rank', 0)
        if iv_rank > 70:
            confidence += 0.2
        elif iv_rank > 60:
            confidence += 0.1
        
        # Neutral trend is good for jade lizards
        technical = context.get('technical_analysis', {})
        trend = technical.get('trend', 'neutral')
        if trend == 'neutral':
            confidence += 0.15
        
        return min(1.0, max(0.0, confidence))
    
    async def validate_entry(self, signal: Dict[str, Any]) -> bool:
        """Validate entry conditions."""
        # Check IV rank
        iv_rank = signal.get('iv_rank', 0)
        if iv_rank < self.min_iv_rank:
            return False
        
        # Check confidence
        confidence = signal.get('confidence', 0.0)
        if confidence < 0.55:
            return False
        
        return True
    
    async def validate_exit(self, position: Dict[str, Any]) -> bool:
        """Validate exit conditions."""
        # Exit at 50% profit target
        current_pnl = position.get('pnl', 0)
        max_profit = position.get('max_profit', 1)
        
        if max_profit > 0:
            profit_percentage = current_pnl / max_profit
            if profit_percentage >= self.profit_target:
                return True
        
        # Exit if max loss reached
        max_loss = position.get('max_loss', 1)
        if max_loss > 0:
            loss_percentage = abs(current_pnl) / max_loss
            if loss_percentage >= 1.0:
                return True
        
        return False
    
    def get_strategy_beta_to_vix(self) -> float:
        """Get strategy beta to VIX."""
        # Jade lizards benefit from high IV (collect more premium)
        return 0.5

