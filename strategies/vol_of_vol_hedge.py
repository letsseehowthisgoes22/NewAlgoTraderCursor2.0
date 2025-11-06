"""
Vol-of-Vol Hedges Strategy
VIX call spreads (30/45 strikes) for tail risk protection.
Spend ~1% quarterly for volga and vanna exposure hedge.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import logging

from strategies.base_strategy import BaseStrategy


class VolOfVolHedgeStrategy(BaseStrategy):
    """Vol-of-vol hedge strategy implementation."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("vol_of_vol_hedge", config)
        self.call_strike_low = config.get('call_strike_low', 30)  # 30 strike
        self.call_strike_high = config.get('call_strike_high', 45)  # 45 strike
        self.quarterly_budget = config.get('quarterly_budget', 0.01)  # 1% of account
        self.hedge_duration_days = config.get('hedge_duration_days', 90)  # Quarterly
        
    async def generate_signals(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate vol-of-vol hedge signals."""
        # This is a hedging strategy, not a primary trading strategy
        # Check if we need to establish or roll the hedge
        
        # Get VIX data
        vix_data = context.get('vix_data', {})
        vix_level = vix_data.get('current_level', 0)
        
        if vix_level == 0:
            return []
        
        # Check if we have an existing hedge
        existing_hedge = context.get('existing_vol_hedge', None)
        
        # If no hedge exists or it's expiring soon, establish new hedge
        needs_hedge = existing_hedge is None
        
        if existing_hedge:
            # Check if hedge is expiring (within 30 days)
            hedge_expiry = existing_hedge.get('expiry_date')
            if hedge_expiry:
                days_to_expiry = (datetime.fromisoformat(hedge_expiry) - datetime.now()).days
                if days_to_expiry < 30:
                    needs_hedge = True
        
        if not needs_hedge:
            return []
        
        # Check portfolio exposure to vol-of-vol
        portfolio_exposure = context.get('portfolio_volga_exposure', 0)
        
        # Only hedge if we have significant vol-of-vol exposure
        if abs(portfolio_exposure) < 0.05:  # Less than 5% exposure
            return []
        
        signal = {
            'symbol': 'VIX',
            'strategy': self.strategy_name,
            'type': 'vol_hedge',
            'direction': 'hedge',
            'entry_time': datetime.now().isoformat(),
            'vix_level': vix_level,
            'portfolio_exposure': portfolio_exposure,
            'strike_low': self.call_strike_low,
            'strike_high': self.call_strike_high,
            'confidence': 0.8,  # High confidence for hedging
            'entry_conditions_met': True
        }
        
        return [signal]
    
    async def validate_entry(self, signal: Dict[str, Any]) -> bool:
        """Validate entry conditions."""
        # Vol hedges are always valid if portfolio has exposure
        portfolio_exposure = signal.get('portfolio_exposure', 0)
        if abs(portfolio_exposure) < 0.05:
            return False
        
        return True
    
    async def validate_exit(self, position: Dict[str, Any]) -> bool:
        """Validate exit conditions."""
        # Exit if hedge expires
        expiry_date = position.get('expiry_date')
        if expiry_date:
            days_to_expiry = (datetime.fromisoformat(expiry_date) - datetime.now()).days
            if days_to_expiry <= 0:
                return True
        
        # Exit if portfolio vol-of-vol exposure is reduced
        current_exposure = position.get('current_portfolio_exposure', 0)
        if abs(current_exposure) < 0.02:  # Less than 2% exposure
            return True
        
        return False
    
    def get_strategy_beta_to_vix(self) -> float:
        """Get strategy beta to VIX."""
        # This IS a VIX hedge, so negative beta
        return -0.5  # Negative because it hedges VIX exposure

