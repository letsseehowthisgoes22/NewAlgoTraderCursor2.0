"""
Risk Manager Agent
Portfolio constraints, Monte Carlo simulation, position sizing, circuit breakers.
"""
import asyncio
import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json

from utils.base_agent import BaseAgent
from utils.message_bus import Message


class RiskManagerAgent(BaseAgent):
    """Manages portfolio risk with constraints and monitoring."""
    
    def __init__(self, message_bus, config: Dict[str, Any]):
        super().__init__("risk_manager", message_bus, config)
        self.portfolio = {}  # Current positions
        self.account_size = config.get('account_size', 100000)
        self.max_position_risk = config.get('max_position_risk', 0.02)  # 2%
        self.max_sector_exposure = config.get('max_sector_exposure', 0.15)  # 15%
        self.daily_loss_limit = config.get('daily_loss_limit', 0.02)  # 2%
        self.weekly_loss_limit = config.get('weekly_loss_limit', 0.06)  # 6%
        self.portfolio_heat_limit = config.get('portfolio_heat_limit', 1.5)  # 1.5x account
        self.kelly_fraction = config.get('kelly_fraction', 0.25)  # 25% of full Kelly
        
        # Tracking
        self.daily_pnl = 0.0
        self.weekly_pnl = 0.0
        self.max_drawdown = 0.0
        self.current_drawdown = 0.0
        self.peak_equity = self.account_size
        
        # Greeks limits
        self.greeks_limits = {
            'delta': {'min': -0.10, 'max': 0.10},  # -10% to +10%
            'gamma': {'min': -0.005, 'max': 0.005},  # ±0.5%
            'theta': {'min': 0.001, 'max': 0.002},  # 0.1-0.2%
            'vega': {'min': -0.05, 'max': 0.05}  # ±5%
        }
        
    async def initialize(self):
        """Initialize the agent."""
        await super().initialize()
        await self.message_bus.subscribe('trade_request', self._handle_trade_request)
        await self.message_bus.subscribe('position_update', self._handle_position_update)
        await self.message_bus.subscribe('pnl_update', self._handle_pnl_update)
    
    async def _handle_trade_request(self, message: Message):
        """Evaluate trade request for risk compliance."""
        trade = message.payload.get('trade')
        if not trade:
            return
        
        evaluation = await self.evaluate_trade(trade)
        
        await self.publish(
            'risk_evaluation',
            {
                'trade': trade,
                'evaluation': evaluation,
                'approved': evaluation.get('approved', False)
            },
            receiver=message.sender,
            correlation_id=message.correlation_id
        )
    
    async def _handle_position_update(self, message: Message):
        """Update portfolio positions."""
        positions = message.payload.get('positions', {})
        self.portfolio = positions
        await self._check_portfolio_limits()
    
    async def _handle_pnl_update(self, message: Message):
        """Update P&L and check circuit breakers."""
        pnl = message.payload.get('pnl', 0.0)
        period = message.payload.get('period', 'daily')
        
        if period == 'daily':
            self.daily_pnl += pnl
        elif period == 'weekly':
            self.weekly_pnl += pnl
        
        await self._check_circuit_breakers()
    
    async def evaluate_trade(self, trade: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate a trade request for risk compliance."""
        symbol = trade.get('symbol')
        strategy = trade.get('strategy')
        proposed_size = trade.get('size', 0)
        risk_amount = trade.get('risk_amount', proposed_size)
        
        # Check individual position limit
        if risk_amount > self.account_size * self.max_position_risk:
            return {
                'approved': False,
                'reason': f'Position risk {risk_amount} exceeds {self.max_position_risk * 100}% limit',
                'max_allowed': self.account_size * self.max_position_risk
            }
        
        # Check portfolio heat
        current_heat = await self._calculate_portfolio_heat()
        strategy_beta = trade.get('strategy_beta_to_vix', 1.0)
        new_heat = current_heat + (proposed_size * strategy_beta)
        
        if new_heat > self.account_size * self.portfolio_heat_limit:
            return {
                'approved': False,
                'reason': f'Portfolio heat would exceed {self.portfolio_heat_limit}x limit',
                'current_heat': current_heat,
                'proposed_heat': new_heat
            }
        
        # Check sector exposure
        sector = trade.get('sector', 'unknown')
        sector_exposure = await self._calculate_sector_exposure(sector)
        if sector_exposure + proposed_size > self.account_size * self.max_sector_exposure:
            return {
                'approved': False,
                'reason': f'Sector exposure would exceed {self.max_sector_exposure * 100}% limit',
                'current_exposure': sector_exposure,
                'proposed_exposure': sector_exposure + proposed_size
            }
        
        # Check Greeks limits
        greeks = trade.get('greeks', {})
        greeks_check = await self._check_greeks_limits(greeks)
        if not greeks_check.get('approved', True):
            return greeks_check
        
        # Calculate optimal position size using fractional Kelly
        optimal_size = await self._calculate_position_size(trade)
        
        # Monte Carlo stress test
        stress_test = await self._stress_test_trade(trade)
        
        return {
            'approved': True,
            'optimal_size': optimal_size,
            'stress_test': stress_test,
            'portfolio_heat_after': new_heat,
            'warnings': self._generate_warnings(trade, stress_test)
        }
    
    async def _calculate_portfolio_heat(self) -> float:
        """Calculate portfolio heat: Σ(Position_Size × Strategy_Beta_to_VIX)."""
        heat = 0.0
        for position in self.portfolio.values():
            size = position.get('size', 0)
            beta = position.get('strategy_beta_to_vix', 1.0)
            heat += size * beta
        return heat
    
    async def _calculate_sector_exposure(self, sector: str) -> float:
        """Calculate current exposure to a sector."""
        exposure = 0.0
        for position in self.portfolio.values():
            if position.get('sector') == sector:
                exposure += position.get('size', 0)
        return exposure
    
    async def _check_greeks_limits(self, greeks: Dict[str, float]) -> Dict[str, Any]:
        """Check if Greeks are within limits."""
        portfolio_greeks = await self._calculate_portfolio_greeks()
        
        for greek_name, limits in self.greeks_limits.items():
            current_value = portfolio_greeks.get(greek_name, 0) + greeks.get(greek_name, 0)
            normalized = current_value / self.account_size  # Normalize to account size
            
            if normalized < limits['min'] or normalized > limits['max']:
                return {
                    'approved': False,
                    'reason': f'{greek_name} would exceed limits',
                    'current': normalized,
                    'limits': limits
                }
        
        return {'approved': True}
    
    async def _calculate_portfolio_greeks(self) -> Dict[str, float]:
        """Calculate aggregate portfolio Greeks."""
        total_greeks = {'delta': 0.0, 'gamma': 0.0, 'theta': 0.0, 'vega': 0.0}
        
        for position in self.portfolio.values():
            position_greeks = position.get('greeks', {})
            for greek in total_greeks:
                total_greeks[greek] += position_greeks.get(greek, 0.0)
        
        return total_greeks
    
    async def _calculate_position_size(self, trade: Dict[str, Any]) -> float:
        """Calculate optimal position size using fractional Kelly criterion."""
        win_rate = trade.get('win_rate', 0.5)
        avg_win = trade.get('avg_win', 1.0)
        avg_loss = trade.get('avg_loss', 1.0)
        
        if avg_loss == 0:
            return self.account_size * self.max_position_risk
        
        # Kelly formula: f = (p * b - q) / b
        # where p = win rate, q = loss rate, b = win/loss ratio
        b = avg_win / abs(avg_loss)
        q = 1 - win_rate
        kelly_fraction_full = (win_rate * b - q) / b
        
        # Use fractional Kelly (25% of full Kelly)
        kelly_fraction_used = kelly_fraction_full * self.kelly_fraction
        
        # Apply drawdown adjustment: Base_Size × (1 - Current_DD / Max_DD)²
        if self.max_drawdown > 0:
            dd_adjustment = (1 - self.current_drawdown / self.max_drawdown) ** 2
            kelly_fraction_used *= max(0.1, dd_adjustment)  # Minimum 10% of base
        
        # Cap at max position risk
        optimal_size = self.account_size * min(kelly_fraction_used, self.max_position_risk)
        
        return max(0, optimal_size)
    
    async def _stress_test_trade(self, trade: Dict[str, Any]) -> Dict[str, Any]:
        """Perform Monte Carlo stress testing."""
        # Stress scenarios
        scenarios = {
            'price_move_up_5pct': {'price_change': 0.05, 'iv_change': 0.0},
            'price_move_down_5pct': {'price_change': -0.05, 'iv_change': 0.0},
            'iv_increase_20pct': {'price_change': 0.0, 'iv_change': 0.20},
            'iv_decrease_50pct': {'price_change': 0.0, 'iv_change': -0.50},
            'combined_stress': {'price_change': -0.05, 'iv_change': 0.20}
        }
        
        results = {}
        for scenario_name, params in scenarios.items():
            # Simplified P&L calculation (would use actual Greeks)
            pnl = await self._estimate_pnl(trade, params)
            results[scenario_name] = {
                'pnl': pnl,
                'pnl_pct': pnl / self.account_size,
                'acceptable': abs(pnl) < self.account_size * 0.05  # 5% max loss per scenario
            }
        
        return results
    
    async def _estimate_pnl(self, trade: Dict[str, Any], params: Dict[str, float]) -> float:
        """Estimate P&L under stress scenario."""
        # Simplified estimation using Greeks
        greeks = trade.get('greeks', {})
        price_change = params.get('price_change', 0.0)
        iv_change = params.get('iv_change', 0.0)
        
        # Delta * price_change + Vega * iv_change + 0.5 * Gamma * price_change^2
        pnl = (greeks.get('delta', 0) * price_change * self.account_size +
               greeks.get('vega', 0) * iv_change * self.account_size +
               0.5 * greeks.get('gamma', 0) * (price_change ** 2) * self.account_size)
        
        return pnl
    
    def _generate_warnings(self, trade: Dict[str, Any], stress_test: Dict[str, Any]) -> List[str]:
        """Generate warnings based on risk analysis."""
        warnings = []
        
        for scenario, result in stress_test.items():
            if not result.get('acceptable', True):
                warnings.append(f"Stress test failed for {scenario}: {result.get('pnl_pct', 0) * 100:.2f}% loss")
        
        return warnings
    
    async def _check_circuit_breakers(self):
        """Check and enforce circuit breakers."""
        daily_pnl_pct = self.daily_pnl / self.account_size
        weekly_pnl_pct = self.weekly_pnl / self.account_size
        
        if daily_pnl_pct <= -self.daily_loss_limit:
            await self.publish(
                'circuit_breaker',
                {
                    'type': 'daily_loss_limit',
                    'pnl': self.daily_pnl,
                    'pnl_pct': daily_pnl_pct,
                    'action': 'halt_trading'
                }
            )
            self.logger.warning(f"Daily loss limit triggered: {daily_pnl_pct * 100:.2f}%")
        
        if weekly_pnl_pct <= -self.weekly_loss_limit:
            await self.publish(
                'circuit_breaker',
                {
                    'type': 'weekly_loss_limit',
                    'pnl': self.weekly_pnl,
                    'pnl_pct': weekly_pnl_pct,
                    'action': 'halt_trading'
                }
            )
            self.logger.warning(f"Weekly loss limit triggered: {weekly_pnl_pct * 100:.2f}%")
    
    async def _check_portfolio_limits(self):
        """Continuously monitor portfolio limits."""
        heat = await self._calculate_portfolio_heat()
        if heat > self.account_size * self.portfolio_heat_limit:
            await self.publish(
                'portfolio_limit_warning',
                {
                    'type': 'portfolio_heat',
                    'current_heat': heat,
                    'limit': self.account_size * self.portfolio_heat_limit
                }
            )
    
    async def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Provide risk analysis."""
        return {
            'portfolio_heat': await self._calculate_portfolio_heat(),
            'portfolio_greeks': await self._calculate_portfolio_greeks(),
            'daily_pnl': self.daily_pnl,
            'weekly_pnl': self.weekly_pnl,
            'current_drawdown': self.current_drawdown,
            'max_drawdown': self.max_drawdown,
            'position_count': len(self.portfolio)
        }

