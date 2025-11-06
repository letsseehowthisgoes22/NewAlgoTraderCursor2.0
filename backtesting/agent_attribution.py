"""
Agent Attribution Analysis
Measures each agent's contribution to trading performance.
"""
from typing import Dict, Any, List
from datetime import datetime
import pandas as pd
import numpy as np


class AgentAttributionAnalyzer:
    """Analyzes how each agent contributes to trading decisions and performance."""
    
    def __init__(self, backtest_results: Dict[str, Any]):
        self.results = backtest_results
        self.trades = pd.DataFrame(backtest_results.get('trades_detail', []))
        self.agent_activity = backtest_results.get('agent_activity', {})
    
    def analyze_agent_impact(self) -> Dict[str, Any]:
        """Analyze the impact of each agent on trading performance."""
        analysis = {}
        
        # For each agent, measure correlation with winning trades
        for agent_name, activity in self.agent_activity.items():
            # Count how many analyses this agent performed
            total_analyses = activity.get('total_analyses', 0)
            
            # Measure agent's signal quality (if we can link signals to trades)
            # This would require tracking which agent's analysis led to each trade
            
            analysis[agent_name] = {
                'total_analyses': total_analyses,
                'analyses_per_day': activity.get('analyses_per_day', 0),
                'contribution_score': self._calculate_contribution_score(agent_name)
            }
        
        return analysis
    
    def _calculate_contribution_score(self, agent_name: str) -> float:
        """Calculate a score representing agent's contribution."""
        # This is a placeholder - in production, would track:
        # - How often agent's analysis led to profitable trades
        # - Correlation between agent confidence and trade outcomes
        # - Agent's accuracy in predictions
        
        # For now, return based on activity level
        activity = self.agent_activity.get(agent_name, {})
        analyses = activity.get('total_analyses', 0)
        
        # Normalize to 0-1 scale
        max_analyses = max([a.get('total_analyses', 0) for a in self.agent_activity.values()] or [1])
        return min(1.0, analyses / max_analyses)
    
    def analyze_risk_manager_effectiveness(self) -> Dict[str, Any]:
        """Analyze how effective the risk manager was at preventing losses."""
        coordination = self.results.get('agent_coordination', {})
        
        risk_vetoes = coordination.get('risk_vetoes', 0)
        signals_rejected = coordination.get('signals_rejected', 0)
        signals_accepted = coordination.get('signals_accepted', 0)
        
        # Calculate what would have happened if risk manager didn't veto
        # (would need to simulate rejected trades)
        
        return {
            'total_vetoes': risk_vetoes,
            'rejection_rate': signals_rejected / max(1, signals_rejected + signals_accepted),
            'veto_effectiveness': 'high' if risk_vetoes > 0 else 'none'  # Would calculate actual effectiveness
        }
    
    def analyze_agent_coordination(self) -> Dict[str, Any]:
        """Analyze how well agents coordinate together."""
        coordination = self.results.get('agent_coordination', {})
        
        signals_generated = coordination.get('signals_generated', 0)
        signals_accepted = coordination.get('signals_accepted', 0)
        
        # Measure coordination quality
        # High acceptance rate = good coordination (agents agree)
        # Low acceptance rate = poor coordination (agents disagree or risk manager blocking)
        
        acceptance_rate = coordination.get('acceptance_rate', 0)
        
        return {
            'coordination_score': acceptance_rate,
            'coordination_quality': self._assess_coordination_quality(acceptance_rate),
            'signals_per_trade': signals_generated / max(1, len(self.trades)),
            'agent_consensus': 'high' if acceptance_rate > 0.7 else 'medium' if acceptance_rate > 0.4 else 'low'
        }
    
    def _assess_coordination_quality(self, acceptance_rate: float) -> str:
        """Assess the quality of agent coordination."""
        if acceptance_rate > 0.7:
            return 'excellent'  # Agents agree, risk manager approves
        elif acceptance_rate > 0.4:
            return 'good'  # Moderate agreement
        elif acceptance_rate > 0.2:
            return 'fair'  # Some disagreement
        else:
            return 'poor'  # Agents disagree or risk manager blocking many trades
    
    def generate_attribution_report(self) -> Dict[str, Any]:
        """Generate comprehensive attribution report."""
        return {
            'agent_impact': self.analyze_agent_impact(),
            'risk_manager_effectiveness': self.analyze_risk_manager_effectiveness(),
            'agent_coordination': self.analyze_agent_coordination(),
            'summary': {
                'total_agents': len(self.agent_activity),
                'most_active_agent': max(
                    self.agent_activity.items(),
                    key=lambda x: x[1].get('total_analyses', 0)
                )[0] if self.agent_activity else None
            }
        }

