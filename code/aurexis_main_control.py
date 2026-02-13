
"""
================================================================================
AUREXIS "JARVIS" UNIFIED CORE (v4.0 CONVERSATIONAL)
Copyright (c) 2026 FARHAN & Co. All Rights Reserved.
SYSTEM: ACTIVE | LISTENING...
================================================================================
"""

import time
import sys
import random
import re

class Jarvis_Core:
    def __init__(self):
        # 1. Identity & User State
        self.ai_name = "JAVIS" # Just A Very Intelligent System
        self.primary_user = "Mr. Farhan"
        self.current_user = self.primary_user
        self.authorized_users = ["Mr. Farhan", "Dr. Sarah (Medic)", "Cmdr. Lead"]
        
        # 2. System State (The "Brain")
        self.systems = {
            "power": 98.4,
            "oxygen": 100.0,
            "integrity": 100.0,
            "comms": "ONLINE"
        }
        self.inventory = {"medkits": 2, "rations": 14}
        self.mode = "CONVERSATIONAL" # vs "EMERGENCY_OVERRIDE"
        
        # 3. Knowledge Base (Previous Features)
        self.known_hazards = ["FIRE", "RADIATION", "VACUUM"]

    def speak(self, text):
        """Simulates AI voice output with typing effect."""
        sys.stdout.write(f"\n[JARVIS]: ")
        for char in text:
            sys.stdout.write(char)
            sys.stdout.flush()
            time.sleep(0.02) # Typing speed
        print("") # Newline

    def listen(self):
        """Simulates listening to user voice/text."""
        print(f"\n[{self.current_user}]: ", end="")
        return input().strip().lower()

    def boot_sequence(self):
        self.clear_screen()
        print("INITIALIZING NEURAL NET...")
        time.sleep(1)
        print("LOADING USER PROFILES... [OK]")
        print("CONNECTING SENSOR ARRAY... [OK]")
        print("SYNCING SATELLITE LINK... [OK]")
        self.speak(f"Online. Welcome back, {self.primary_user}. All systems are nominal.")
        self.speak("I am standing by for your commands.")

    def clear_screen(self):
        print("\n" * 50)

    def main_loop(self):
        self.boot_sequence()
        
        while True:
            # 1. Proactive Checks (The "Alive" Feeling)
            self.check_vital_signs_background()
            
            # 2. Get Input
            user_input = self.listen()
            
            # 3. Process Intent (Natural Language Processing Lite)
            if not user_input:
                continue
                
            if "status" in user_input or "report" in user_input:
                self.report_status()
                
            elif "scan" in user_input or "check info" in user_input:
                self.run_sensor_sweep()
                
            elif "hurt" in user_input or "injured" in user_input or "pain" in user_input:
                self.medical_protocol()
                
            elif "fire" in user_input or "emergency" in user_input:
                self.emergency_protocol()
                
            elif "satellite" in user_input or "call" in user_input:
                self.satellite_uplink()
                
            elif "inventory" in user_input or "supplies" in user_input:
                self.check_inventory()
            
            elif "switch user" in user_input:
                self.switch_user_protocol()

            elif "exit" in user_input or "sleep" in user_input:
                self.speak("Entering standby mode. Good luck out there, Sir.")
                break
                
            else:
                self.speak("I didn't quite catch that, Sir. Could you rephrase?")

    # --- FEATURE MODULES ---

    def report_status(self):
        self.speak(f"Battery is at {self.systems['power']}%. Oxygen levels steady at {self.systems['oxygen']}%.")
        self.speak(f"Hull integrity is {self.systems['integrity']}%. We are secure.")

    def run_sensor_sweep(self):
        self.speak("Scanning environment...")
        time.sleep(1)
        # Random event simulation
        if random.random() < 0.2:
            self.speak("Alert. I am detecting a minor temperature fluctuation in Sector 4.")
            self.speak("It appears to be non-critical, but I recommend a manual check.")
        else:
            self.speak("Scan complete. No external threats detected. Radiation levels are normal.")

    def medical_protocol(self):
        self.speak("Medical Protocol Initiated. Scanning vitals...")
        time.sleep(1.5)
        # Simulating injury
        self.speak("Heart rate is elevated (110 bpm). I detect a laceration on the left arm.")
        
        if self.inventory["medkits"] > 0:
            self.speak(f"I have {self.inventory['medkits']} medical kits available.")
            self.speak("Deploying robotic arm for antiseptic application. Please hold still.")
            self.inventory["medkits"] -= 1
            time.sleep(2)
            self.speak("Treatment complete. Vitals stabilizing.")
        else:
            self.speak("WARNING: We are out of medical supplies.")
            self.speak("I am initializing the Emergency Resupply application via Satellite.")
            self.satellite_uplink(auto=True)

    def emergency_protocol(self):
        self.speak("ACTIVATING DEFENSE MATRIX.")
        self.speak("Sealant foam deployment: READY.")
        self.speak("Oxygen masks: DEPLOYED.")
        self.speak("Sir, I have locked the hatch to prevent accidental venting. Do NOT attempt to open it.")

    def satellite_uplink(self, auto=False):
        if not auto:
            self.speak("Aligning with the nearest geostationary satellite...")
        else:
            self.speak("Broadcasting distress signal on emergency frequency...")
            
        time.sleep(2)
        self.speak("Connection established. Link quality: 94%.")
        self.speak("Data packet sent. Resupply drone ETA: 42 minutes.")

    def check_inventory(self):
        self.speak(f"Inventory check: {self.inventory['medkits']} MedKits, {self.inventory['rations']} Ration Packs.")
        if self.inventory['rations'] < 5:
            self.speak("Food supplies are runnning low, Sir. Rationing recommended.")

    def switch_user_protocol(self):
        self.speak("User Identification Required.")
        new_name = input("\n[SYSTEM]: ENTER IDENTITY > ")
        if new_name in self.authorized_users:
            self.current_user = new_name
            self.speak(f"Identity confirmed. Hello, {self.current_user}.")
        else:
            self.speak("Access Denied. Unknown biometric signature. Reverting to primary user.")

    def check_vital_signs_background(self):
        # The internal logic that runs every loop
        # Check for Critical "Zero-Interaction" Condition
        pass # Simplified for demo loop

if __name__ == "__main__":
    jarvis = Jarvis_Core()
    jarvis.main_loop()
