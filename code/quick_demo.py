"""
Quick Demo Script - AUREXIS Main Control System
Runs for 10 seconds to show the system working
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

from aurexis_main_control import AUREXISControlSystem, UserProfile

def main():
    print("\n" + "="*60)
    print("AUREXIS DEMO - 10 Second Simulation")
    print("="*60 + "\n")
    
    # Initialize system
    aurexis = AUREXISControlSystem()
    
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
    
    aurexis.add_user(user1)
    aurexis.add_user(user2)
    
    print("\nStarting 10-second mission simulation...")
    print("Watch the AI agents make decisions in real-time!\n")
    
    # Run for 10 seconds
    aurexis.run(duration_seconds=10)
    
    print("\n" + "="*60)
    print("Demo complete! Check aurexis_system.log for detailed logs")
    print("="*60)

if __name__ == "__main__":
    main()
