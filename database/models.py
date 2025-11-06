"""
Database models for trades, signals, and performance tracking.
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, JSON, Text
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

Base = declarative_base()


class Trade(Base):
    """Trade record."""
    __tablename__ = 'trades'
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(10), nullable=False)
    strategy = Column(String(50), nullable=False)
    structure_type = Column(String(50))  # iron_condor, credit_spread, etc.
    direction = Column(String(10))  # bullish, bearish, neutral
    
    # Entry details
    entry_time = Column(DateTime, nullable=False)
    entry_price = Column(Float)
    entry_iv = Column(Float)
    
    # Structure details (stored as JSON)
    structure = Column(JSON)  # Strikes, expirations, etc.
    
    # Position details
    quantity = Column(Integer)
    premium_collected = Column(Float)
    max_profit = Column(Float)
    max_loss = Column(Float)
    
    # Greeks at entry
    entry_greeks = Column(JSON)
    
    # Exit details
    exit_time = Column(DateTime)
    exit_price = Column(Float)
    exit_iv = Column(Float)
    exit_greeks = Column(JSON)
    
    # P&L
    pnl = Column(Float, default=0.0)
    pnl_percentage = Column(Float, default=0.0)
    
    # Status
    status = Column(String(20), default='open')  # open, closed, expired
    exit_reason = Column(String(100))
    
    # Metadata
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'symbol': self.symbol,
            'strategy': self.strategy,
            'structure_type': self.structure_type,
            'direction': self.direction,
            'entry_time': self.entry_time.isoformat() if self.entry_time else None,
            'entry_price': self.entry_price,
            'entry_iv': self.entry_iv,
            'structure': self.structure,
            'quantity': self.quantity,
            'premium_collected': self.premium_collected,
            'max_profit': self.max_profit,
            'max_loss': self.max_loss,
            'entry_greeks': self.entry_greeks,
            'exit_time': self.exit_time.isoformat() if self.exit_time else None,
            'exit_price': self.exit_price,
            'exit_iv': self.exit_iv,
            'exit_greeks': self.exit_greeks,
            'pnl': self.pnl,
            'pnl_percentage': self.pnl_percentage,
            'status': self.status,
            'exit_reason': self.exit_reason
        }


class Signal(Base):
    """Trading signal record."""
    __tablename__ = 'signals'
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(10), nullable=False)
    strategy = Column(String(50), nullable=False)
    signal_type = Column(String(50))  # entry, exit
    
    # Signal details
    signal_time = Column(DateTime, nullable=False, default=datetime.now)
    confidence = Column(Float)
    direction = Column(String(10))
    
    # Analysis context
    fundamental_analysis = Column(JSON)
    sentiment_analysis = Column(JSON)
    technical_analysis = Column(JSON)
    options_flow_analysis = Column(JSON)
    debate_synthesis = Column(JSON)
    
    # Signal parameters
    parameters = Column(JSON)
    
    # Status
    status = Column(String(20), default='generated')  # generated, executed, rejected, expired
    trade_id = Column(Integer)  # Link to executed trade
    
    # Metadata
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'symbol': self.symbol,
            'strategy': self.strategy,
            'signal_type': self.signal_type,
            'signal_time': self.signal_time.isoformat() if self.signal_time else None,
            'confidence': self.confidence,
            'direction': self.direction,
            'fundamental_analysis': self.fundamental_analysis,
            'sentiment_analysis': self.sentiment_analysis,
            'technical_analysis': self.technical_analysis,
            'options_flow_analysis': self.options_flow_analysis,
            'debate_synthesis': self.debate_synthesis,
            'parameters': self.parameters,
            'status': self.status,
            'trade_id': self.trade_id
        }


class Performance(Base):
    """Performance metrics record."""
    __tablename__ = 'performance'
    
    id = Column(Integer, primary_key=True)
    date = Column(DateTime, nullable=False, default=datetime.now)
    
    # Portfolio metrics
    account_value = Column(Float, nullable=False)
    daily_pnl = Column(Float, default=0.0)
    weekly_pnl = Column(Float, default=0.0)
    monthly_pnl = Column(Float, default=0.0)
    
    # Risk metrics
    portfolio_heat = Column(Float, default=0.0)
    portfolio_delta = Column(Float, default=0.0)
    portfolio_gamma = Column(Float, default=0.0)
    portfolio_theta = Column(Float, default=0.0)
    portfolio_vega = Column(Float, default=0.0)
    
    # Drawdown
    peak_equity = Column(Float)
    current_drawdown = Column(Float, default=0.0)
    max_drawdown = Column(Float, default=0.0)
    
    # Position metrics
    open_positions = Column(Integer, default=0)
    closed_positions_today = Column(Integer, default=0)
    
    # Strategy allocation
    strategy_allocations = Column(JSON)  # {strategy_name: allocation}
    
    # Metadata
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'date': self.date.isoformat() if self.date else None,
            'account_value': self.account_value,
            'daily_pnl': self.daily_pnl,
            'weekly_pnl': self.weekly_pnl,
            'monthly_pnl': self.monthly_pnl,
            'portfolio_heat': self.portfolio_heat,
            'portfolio_delta': self.portfolio_delta,
            'portfolio_gamma': self.portfolio_gamma,
            'portfolio_theta': self.portfolio_theta,
            'portfolio_vega': self.portfolio_vega,
            'peak_equity': self.peak_equity,
            'current_drawdown': self.current_drawdown,
            'max_drawdown': self.max_drawdown,
            'open_positions': self.open_positions,
            'closed_positions_today': self.closed_positions_today,
            'strategy_allocations': self.strategy_allocations
        }


class AgentLog(Base):
    """Agent action and decision log."""
    __tablename__ = 'agent_logs'
    
    id = Column(Integer, primary_key=True)
    agent_name = Column(String(50), nullable=False)
    timestamp = Column(DateTime, nullable=False, default=datetime.now)
    action_type = Column(String(50))  # analysis, decision, error
    symbol = Column(String(10))
    message = Column(Text)
    data = Column(JSON)
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'agent_name': self.agent_name,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'action_type': self.action_type,
            'symbol': self.symbol,
            'message': self.message,
            'data': self.data
        }


def create_database(db_path: str = 'trading_system.db'):
    """Create database and tables."""
    engine = create_engine(f'sqlite:///{db_path}')
    Base.metadata.create_all(engine)
    return engine


def get_session(engine):
    """Get database session."""
    Session = sessionmaker(bind=engine)
    return Session()

