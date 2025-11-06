"""
Dispersion Trades Strategy
Short SPY 0DTE straddle, long component straddles.
Deploy when implied correlation >70, vega-matched sizing on top 5 components.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from strategies.base_strategy import BaseStrategy


class DispersionTradeStrategy(BaseStrategy):
    """Dispersion trade strategy implementation."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("dispersion_trade", config)
        self.min_correlation = config.get('min_correlation', 0.70)  # 70% implied correlation
        self.top_components = config.get('top_components', 5)  # Top 5 components
        self.expected_win_rate = config.get('expected_win_rate', 0.60)  # 60-65% win rate
        
    async def generate_signals(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate dispersion trade signals."""
        # Dispersion trades require SPY and component stocks
        symbol = context.get('symbol', 'SPY')
        
        if symbol != 'SPY':
            return []  # Only trade SPY for dispersion
        
        # Get market data
        market_data = context.get('market_data', {})
        underlying_price = market_data.get('underlying_price', 0)
        
        if underlying_price == 0:
            return []
        
        # Get implied correlation (would come from options data)
        implied_correlation = context.get('implied_correlation', 0.0)
        
        # Check correlation requirement
        if implied_correlation < self.min_correlation:
            self.logger.info(f"Implied correlation {implied_correlation} below minimum {self.min_correlation}")
            return []
        
        # Get component data (top 5 SPY components)
        components = context.get('spy_components', [])
        if len(components) < self.top_components:
            self.logger.warning(f"Not enough component data for dispersion trade")
            return []
        
        signal = {
            'symbol': symbol,
            'strategy': self.strategy_name,
            'type': 'dispersion_trade',
            'direction': 'neutral',  # Market neutral
            'entry_time': datetime.now().isoformat(),
            'underlying_price': underlying_price,
            'implied_correlation': implied_correlation,
            'components': components[:self.top_components],
            'confidence': self._calculate_confidence(context),
            'entry_conditions_met': True
        }
        
        return [signal]
    
    def _calculate_confidence(self, context: Dict[str, Any]) -> float:
        """Calculate signal confidence."""
        confidence = 0.5
        
        # Higher correlation = higher confidence
        implied_correlation = context.get('implied_correlation', 0.0)
        if implied_correlation > 0.80:
            confidence += 0.2
        elif implied_correlation > 0.70:
            confidence += 0.1
        
        # Check if we have component data
        components = context.get('spy_components', [])
        if len(components) >= self.top_components:
            confidence += 0.15
        
        return min(1.0, max(0.0, confidence))
    
    async def validate_entry(self, signal: Dict[str, Any]) -> bool:
        """Validate entry conditions."""
        implied_correlation = signal.get('implied_correlation', 0.0)
        if implied_correlation < self.min_correlation:
            return False
        
        components = signal.get('components', [])
        if len(components) < self.top_components:
            return False
        
        confidence = signal.get('confidence', 0.0)
        if confidence < 0.6:
            return False
        
        return True
    
    async def validate_exit(self, position: Dict[str, Any]) -> bool:
        """Validate exit conditions."""
        # Exit at profit target or max loss
        current_pnl = position.get('pnl', 0)
        max_profit = position.get('max_profit', 1)
        max_loss = position.get('max_loss', 1)
        
        if max_profit > 0:
            profit_percentage = current_pnl / max_profit
            if profit_percentage >= 0.50:  # 50% profit target
                return True
        
        if max_loss > 0:
            loss_percentage = abs(current_pnl) / max_loss
            if loss_percentage >= 1.0:  # 100% of max loss
                return True
        
        return False
    
    def get_strategy_beta_to_vix(self) -> float:
        """Get strategy beta to VIX."""
        # Dispersion trades are vega-focused
        return 0.8

