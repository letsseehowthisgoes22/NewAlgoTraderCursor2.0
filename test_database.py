"""
Test script for database models.
Run this to verify the database setup works.
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.models import create_database, get_session, Trade, Signal, Performance

def test_database():
    """Test database creation and models."""
    print("Creating database...")
    engine = create_database('test_trading_system.db')
    print("✓ Database created successfully")
    
    print("\nCreating session...")
    session = get_session(engine)
    print("✓ Session created successfully")
    
    print("\nTesting Trade model...")
    trade = Trade(
        symbol='SPY',
        strategy='iron_condor_0dte',
        structure_type='iron_condor',
        direction='neutral',
        entry_time=datetime.now(),
        quantity=1,
        premium_collected=100.0,
        max_profit=200.0,
        max_loss=300.0
    )
    session.add(trade)
    session.commit()
    print("✓ Trade model works")
    
    print("\nTesting Signal model...")
    signal = Signal(
        symbol='SPY',
        strategy='iron_condor_0dte',
        signal_type='entry',
        confidence=0.75,
        direction='neutral'
    )
    session.add(signal)
    session.commit()
    print("✓ Signal model works")
    
    print("\nAll database tests passed!")
    session.close()

if __name__ == '__main__':
    from datetime import datetime
    test_database()

