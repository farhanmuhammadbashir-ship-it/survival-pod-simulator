"""
Quick Demo Script - MESP Main Control System
Runs for 10 seconds to show the system working
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

from mesp_main_control import MESPControlSystem, UserProfile

def main():
    print("\n" + "="*60)
    print("MESP DEMO - 10 Second Simulation")
    print("="*60 + "\n")
    
    # Initialize system
    mesp = MESPControlSystem()
    
    # Add test users
    user1 = UserProfile(
        user_id="U001",
        name="Commander Sarah Chen",
        age=42,
        weight_kg=68,
        height_cm=170
    )
    
    user2 = UserProfile(
        user_id="U002",
        name="Engineer Marcus Rodriguez",
        age=35,
        weight_kg=82,
        height_cm=180
    )
    
    mesp.add_user(user1)
    mesp.add_user(user2)
    
    print("\nStarting 10-second mission simulation...")
    print("Watch the AI agents make decisions in real-time!\n")
    
    # Run for 10 seconds
    mesp.run(duration_seconds=10)
    
    print("\n" + "="*60)
    print("Demo complete! Check mesp_system.log for detailed logs")
    print("="*60)

if __name__ == "__main__":
    main()
