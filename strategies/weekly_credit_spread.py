"""
Weekly Credit Spreads Strategy
Mark Minervini SEPA for stock selection, Paul Tudor Jones 200-day MA filter.
60-90 DTE for time decay, reward-risk ratios exceeding 3:1.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta, time
import logging

from strategies.base_strategy import BaseStrategy


class WeeklyCreditSpreadStrategy(BaseStrategy):
    """Weekly credit spread strategy implementation."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("weekly_credit_spread", config)
        self.dte_min = config.get('dte_min', 60)
        self.dte_max = config.get('dte_max', 90)
        self.min_reward_risk = config.get('min_reward_risk', 3.0)  # 3:1 minimum
        self.ma_period = config.get('ma_period', 200)  # 200-day MA filter
        
    async def generate_signals(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate credit spread signals."""
        symbol = context.get('symbol')
        if not symbol:
            return []
        
        # Get market data
        market_data = context.get('market_data', {})
        underlying_price = market_data.get('underlying_price', 0)
        
        if underlying_price == 0:
            return []
        
        # Get technical analysis
        technical = context.get('technical_analysis', {})
        trend = technical.get('trend', 'neutral')
        
        # Check 200-day MA filter (Paul Tudor Jones)
        sma_200 = technical.get('indicators', {}).get('sma_200')
        if sma_200 and underlying_price < sma_200:
            self.logger.info(f"{symbol} below 200-day MA, skipping")
            return []
        
        # Get fundamental analysis (Mark Minervini SEPA criteria)
        fundamental = context.get('fundamental_analysis', {})
        llm_analysis = fundamental.get('llm_analysis', {})
        assessment = llm_analysis.get('assessment', 'neutral')
        
        # Only trade bullish assessments
        if assessment != 'bullish':
            return []
        
        # Determine direction
        direction = 'bullish'  # Credit spreads can be bullish (put spreads) or bearish (call spreads)
        
        # Calculate optimal strikes and DTE
        optimal_dte = (self.dte_min + self.dte_max) // 2
        
        signal = {
            'symbol': symbol,
            'strategy': self.strategy_name,
            'type': 'credit_spread',
            'direction': direction,
            'entry_time': datetime.now().isoformat(),
            'underlying_price': underlying_price,
            'optimal_dte': optimal_dte,
            'confidence': self._calculate_confidence(context),
            'entry_conditions_met': True
        }
        
        return [signal]
    
    def _calculate_confidence(self, context: Dict[str, Any]) -> float:
        """Calculate signal confidence."""
        confidence = 0.5
        
        # Increase confidence if strong bullish fundamentals
        fundamental = context.get('fundamental_analysis', {})
        llm_analysis = fundamental.get('llm_analysis', {})
        confidence_score = llm_analysis.get('confidence', 0.5)
        confidence += (confidence_score - 0.5) * 0.3
        
        # Increase confidence if above 200-day MA
        technical = context.get('technical_analysis', {})
        trend = technical.get('trend', 'neutral')
        if trend == 'bullish':
            confidence += 0.15
        
        # Increase confidence if IV rank is high (more premium)
        market_data = context.get('market_data', {})
        iv_rank = market_data.get('iv_rank', 0)
        if iv_rank > 60:
            confidence += 0.1
        
        return min(1.0, max(0.0, confidence))
    
    async def validate_entry(self, signal: Dict[str, Any]) -> bool:
        """Validate entry conditions."""
        confidence = signal.get('confidence', 0.0)
        if confidence < 0.6:  # Higher threshold for credit spreads
            return False
        
        # Check if reward-risk ratio can be met
        # This would be calculated when optimizing the structure
        return True
    
    async def validate_exit(self, position: Dict[str, Any]) -> bool:
        """Validate exit conditions."""
        # Exit at 50% profit target
        current_pnl = position.get('pnl', 0)
        max_profit = position.get('max_profit', 1)
        
        if max_profit > 0:
            profit_percentage = current_pnl / max_profit
            if profit_percentage >= 0.50:  # 50% profit target
                return True
        
        # Exit if max loss reached
        max_loss = position.get('max_loss', 1)
        if max_loss > 0:
            loss_percentage = abs(current_pnl) / max_loss
            if loss_percentage >= 1.0:  # 100% of max loss
                return True
        
        # Exit if DTE < 21 (roll or close)
        entry_time = datetime.fromisoformat(position.get('entry_time', datetime.now().isoformat()))
        days_held = (datetime.now() - entry_time).days
        dte_at_entry = position.get('dte', 60)
        current_dte = dte_at_entry - days_held
        
        if current_dte < 21:
            self.logger.info(f"DTE < 21, closing position")
            return True
        
        return False
    
    def get_strategy_beta_to_vix(self) -> float:
        """Get strategy beta to VIX."""
        # Credit spreads have moderate VIX sensitivity
        return 0.7

