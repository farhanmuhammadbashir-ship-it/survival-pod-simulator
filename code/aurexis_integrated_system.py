import time
import sys
import random
import json
import threading
import os
import re
from enum import Enum, auto

# Ensure UTF-8 console so box-drawing / emoji banners don't crash on Windows (cp1252)
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

# ==============================================================================
# CONFIGURATION & CONSTANTS
# ==============================================================================

SYSTEM_NAME = "AUREXIS-V1"
USER_NAME_DEFAULT = "Commander"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(SCRIPT_DIR, "simulation_data.json")

# ANSI COLORS for "Voice" Interface
C_AI = "\033[96m"    # Cyan
C_USER = "\033[97m"  # White
C_WARN = "\033[93m"  # Yellow
C_CRIT = "\033[91m"  # Red
C_SYS = "\033[90m"   # Grey
C_RESET = "\033[0m"

# Thresholds
THRESHOLDS = {
    "OXYGEN_MIN": 19.5, "TEMP_MAX": 45.0, "TEMP_MIN": 5.0,
    "HEART_RATE_MAX": 160, "RADIATION_MAX": 500, "PRESSURE_MAX": 2000
}

# ==============================================================================
# ENUMS & INTENTS (STRICT ARCHITECTURE)
# ==============================================================================
class Intent(Enum):
    STATUS = auto()
    INVENTORY = auto()
    LOCATION = auto()
    EMERGENCY_CALL = auto()
    HAZARD_FIRE = auto()
    HAZARD_AIR = auto()
    HAZARD_WATER = auto()
    USER_PANIC = auto()
    LANGUAGE_SWITCH = auto()
    GREETING = auto()
    MEDICAL = auto()     # [NEW]
    CONSUME = auto()     # [NEW]
    CANCEL = auto()      # [NEW]
    UNKNOWN = auto()

# Regex Mapping
INTENT_PATTERNS = {
    # CRITICAL: Order matters for regex priority if we looped, but here we search dict items.
    
    # [ACTIONS]
    Intent.CONSUME: r"(eat|drink|use|take|consume|swallow)",
    Intent.CANCEL: r"(stop|cancel|abort|end|safe|clear|resume|normal)",
    
    # [QUERIES]
    Intent.INVENTORY: r"(stock|ration|food|supplies|have|left|count|inventory|resources)",
    Intent.STATUS: r"(status|how are we|system|report|diagnos|condition|battery|power)",
    Intent.LOCATION: r"(where|location|position|map|gps|coordinates|place)",
    Intent.EMERGENCY_CALL: r"(call|contact|phone|connect|speak to|message|signal|uplink|rescue|help me call|dial)",
    Intent.MEDICAL: r"(medic|doctor|injury|hurt|blood|aid|bandage|health|pain|wound|broken)",
    
    # [HAZARDS]
    Intent.HAZARD_FIRE: r"(fire|burning|smoke|heat|temperature|hot)",
    Intent.HAZARD_AIR: r"(leak|air|breath|suffocat|oxygen|gasp|choke)",
    Intent.HAZARD_WATER: r"(wave|tsunami|flood|pressure|hull|breach|sea|ocean)", # Removed generic "water" to fix collision
    
    # [OTHER]
    Intent.USER_PANIC: r"(god|die|scared|fail|dying|panic|terrified)",
    Intent.LANGUAGE_SWITCH: r"(spanish|french|hindi|german|chinese|japanese|urdu|arabic|russian|language|speak|lang|tongue)",
    Intent.GREETING: r"(hello|hi|adam|wake|listening|there)"
}

# ==============================================================================
# CLASS: AI CORE (NLU LAYER)
# ==============================================================================
class AICore:
    def __init__(self):
        self.name = "ADAM"
    
    def parse_intent(self, text):
        """
        Maps text -> Intent Enum.
        """
        text = text.lower()
        
        # 1. Special case for "drink water" vs "water hazard"
        if "water" in text and any(w in text for w in ["drink", "need", "thirsty", "have", "bottle"]):
            if "breach" not in text and "leak" not in text:
                return Intent.CONSUME # or Inventory, but Consume handles "I need to drink"
        
        for intent, pattern in INTENT_PATTERNS.items():
            if re.search(pattern, text):
                return intent
        return Intent.UNKNOWN

    def generate_response(self, text, intent, action_result):
        """
        Generates the spoken response based on the RESULT of the action.
        """
        if intent == Intent.UNKNOWN:
            return f"{C_AI}I heard '{text}', but I could not map it to a system command. Try [Status], [Inventory], [Medical], or [Location].{C_RESET}"
        
        if action_result:
            return f"{C_AI}{action_result}{C_RESET}"
            
        if intent == Intent.GREETING:
            return f"{C_AI}I am online and listening.{C_RESET}"
            
        return f"{C_AI}Command processed.{C_RESET}"

# ==============================================================================
# CLASS: SAFETY CORE (LOGIC LAYER)
# ==============================================================================
class SafetyCore:
    def __init__(self): 
        self.active_alerts = []

    def monitor(self, telemetry):
        self.active_alerts = []
        override = False
        
        if telemetry['oxygen'] < THRESHOLDS['OXYGEN_MIN']: self.active_alerts.append("HYPOXIA RISK"); override = True
        if telemetry['temperature'] > THRESHOLDS['TEMP_MAX']: self.active_alerts.append("FIRE DETECTED"); override = True
        if telemetry['radiation'] > THRESHOLDS['RADIATION_MAX']: self.active_alerts.append("RADIATION LEAK"); override = True
        
        if telemetry['heart_rate'] > THRESHOLDS['HEART_RATE_MAX']:
             self.active_alerts.append("USER PANIC")
             if len(self.active_alerts) > 1: override = True 
             
        return self.active_alerts, override

    def execute_emergency_protocol(self):
        actions = []
        if "FIRE DETECTED" in self.active_alerts:
            actions.append(f"{C_CRIT}>> AUTONOMOUS: FIRE SUPPRESSION DEPLOYED{C_RESET}")
            actions.append(f"{C_CRIT}>> AUTONOMOUS: SEALING POD{C_RESET}")
        if "HYPOXIA RISK" in self.active_alerts:
            actions.append(f"{C_CRIT}>> AUTONOMOUS: O2 INJECTION{C_RESET}")
        
        # Add basic keep-alive for other hazards
        if not actions: actions.append(f"{C_CRIT}>> AUTONOMOUS: HOLDING SAFETY PROTOCOLS{C_RESET}")
            
        return actions

# ==============================================================================
# CLASS: AUREXIS SYSTEM (ORCHESTRATOR)
# ==============================================================================
class AUREXIS_System:
    def __init__(self):
        self.safety = SafetyCore()
        self.ai = AICore()
        
        # STATE
        self.telemetry = {"oxygen": 21.0, "temperature": 22.5, "pressure": 1013, "radiation": 0.05, "heart_rate": 75}
        self.inventory = {"rations": 30, "water_liters": 100, "medkits": 5}
        self.location = "Sector 7 (Pacific Ocean), Depth 0m"
        self.mode = "NORMAL"
        self.running = True
        self.scenarios = self._load_scenarios()
        self.active_scenario_events = []
        self.tick_count = 0
        self.pending_drill = None 
        
    def _load_scenarios(self):
        try:
            with open(DATA_FILE, 'r') as f: return json.load(f).get("scenarios", {})
        except: return {}

    # --- ACTION HANDLERS (THE LOGIC CONNECTORS) ---
    
    def handle_inventory(self):
        return f"Inventory Report: {self.inventory['rations']} Rations, {self.inventory['water_liters']}L Water, {self.inventory['medkits']} MedKits."

    def handle_consume(self, text):
        # Infer item from text
        text = text.lower()
        if "water" in text or "drink" in text:
            if self.inventory['water_liters'] > 0:
                self.inventory['water_liters'] -= 1
                return f"Dispensing 1L Water. Remaining: {self.inventory['water_liters']}L. Hydration is vital."
            else: return f"{C_WARN}WARNING: WATER RESERVES EMPTY.{C_RESET}"
            
        if "food" in text or "ration" in text or "eat" in text:
            if self.inventory['rations'] > 0:
                self.inventory['rations'] -= 1
                return f"Ration pack opened. Remaining: {self.inventory['rations']}. Caloric intake logged."
            else: return f"{C_WARN}WARNING: FOOD RESERVES EMPTY.{C_RESET}"

        if "med" in text or "kit" in text or "aid" in text:
             if self.inventory['medkits'] > 0:
                self.inventory['medkits'] -= 1
                return f"Medical Kit deployed. Remaining: {self.inventory['medkits']}. Administering first aid."
             else: return f"{C_WARN}WARNING: NO MEDICAL KITS.{C_RESET}"

        return "I am unsure what you wish to consume. Please specify Food, Water, or Medkit."

    def handle_medical(self):
        if self.inventory['medkits'] > 0:
            return f"Medical Status: Heart Rate {self.telemetry['heart_rate']} BPM. I have {self.inventory['medkits']} MedKits available. Do you require one? (Say 'Use Medkit')"
        else:
            return f"{C_WARN}CRITICAL: User reports INJURY but NO MEDKITS available. Stabilize manually.{C_RESET}"

    def handle_status(self):
        return f"System Nominal. O2: {self.telemetry['oxygen']}%, Temp: {self.telemetry['temperature']}C. Hull Integrity: 100%."
        
    def handle_location(self):
        return f"GPS Lock: {self.location}. Environment Stable."

    def handle_emergency_call(self):
        return "Broadcasting Distress Signal on 121.5 MHz... [UPLINK ESTABLISHED]. Message sent."

    def handle_panic_calm(self):
        return "I detect elevated heart rate. Please focus on my voice. Safety protocols are active."

    def handle_hazard_drill(self, type_str):
        return f"I have received your {type_str} report. Initiating Confirmation Protocol. Say 'CONFIRM' to start drill."

    def handle_cancel(self):
        self.mode = "NORMAL"
        self.active_scenario_events = []
        self.pending_drill = None
        # Reset simple telemetry
        self.telemetry['pressure'] = 1013
        self.telemetry['temperature'] = 22.5
        return f"{C_SYS}>> EMERGENCY OVERRIDE CANCELLED. RETURNING TO NORMAL OPERATION.{C_RESET}"
        
    def handle_language_switch(self, text):
        lang = "Unknown"
        if "urdu" in text.lower(): lang = "Urdu"
        elif "french" in text.lower(): lang = "French"
        elif "spanish" in text.lower(): lang = "Spanish"
        elif "german" in text.lower(): lang = "German"
        
        return f"Language Module Updating... Switched to [{lang}]. (Simulation: Output remains English for Commander review)."

    # --- MAIN CYCLE ---

    def execute_intent(self, intent, text):
        """
        Routes the Intent to the correct Handler.
        """
        if intent == Intent.INVENTORY: return self.handle_inventory()
        if intent == Intent.CONSUME: return self.handle_consume(text)
        if intent == Intent.MEDICAL: return self.handle_medical()
        if intent == Intent.STATUS: return self.handle_status()
        if intent == Intent.LOCATION: return self.handle_location()
        if intent == Intent.EMERGENCY_CALL: return self.handle_emergency_call()
        if intent == Intent.USER_PANIC: return self.handle_panic_calm()
        if intent == Intent.CANCEL: return self.handle_cancel()
        if intent == Intent.LANGUAGE_SWITCH: return self.handle_language_switch(text)
        
        if intent == Intent.HAZARD_FIRE: return self.handle_hazard_drill("FIRE")
        if intent == Intent.HAZARD_AIR: return self.handle_hazard_drill("AIR LEAK")
        if intent == Intent.HAZARD_WATER: return self.handle_hazard_drill("WATER BREACH")
        
        return None 

    def run_cycle(self, user_input=None):
        self.tick_count += 1
        self._process_scenarios()
        
        output_log = []
        
        # 1. SAFETY MONITORING
        alerts, override = self.safety.monitor(self.telemetry)
        if override: self.mode = "EMERGENCY"
        
        # 2. INTENT PIPELINE (Allows 'Cancel' even in Emergency)
        ai_response = None
        if user_input:
            intent = self.ai.parse_intent(user_input)
            
            # Special Override: CANCEL works in EMERGENCY
            if self.mode == "EMERGENCY" and intent == Intent.CANCEL:
                self.mode = "NORMAL"
                alerts = [] # Clear alerts for this tick
                override = False
                output_log.append(self.handle_cancel())
            
            # Scenario Confirmation
            elif "confirm" in user_input.lower() and self.pending_drill:
                self.trigger_scenario(self.pending_drill)
                self.pending_drill = None
                output_log.append(f"{C_WARN}[SYSTEM]: DRILL SEQUENCE INITIATED.{C_RESET}")
                
            # Normal Mapping (Trigger Logic)
            if intent == "haz_fire": self.pending_drill = "fire_emergency"
            if intent == "haz_air": self.pending_drill = "hypoxia_silent"
            if intent == "haz_water": self.pending_drill = "tsunami_mode"
            
            # Calculate AI Response (always calculate, but display depends on mode)
            if intent != Intent.UNKNOWN:
                action_result = self.execute_intent(intent, user_input)
                ai_response = self.ai.generate_response(user_input, intent, action_result)
            else:
                ai_response = self.ai.generate_response(user_input, Intent.UNKNOWN, None)

        # 3. OUTPUT GENERATION
        
        if self.mode == "EMERGENCY":
            output_log.append(f"{C_CRIT}*** EMERGENCY OVERRIDE ACTIVE ***{C_RESET}")
            output_log.extend(self.safety.execute_emergency_protocol())
            
            # ALLOW critical comms or just display errors for other input
            if ai_response:
                # Filter what AI can say in emergency
                if "CANCELLED" in str(ai_response): 
                     pass # Already handled
                else:
                     output_log.append(f"{C_SYS}[AI MUTED]: Protocol dictates silence during Critical Fault.{C_RESET}")
        
        else:
            # NORMAL MODE
            self.apply_feedback_loops([]) # Reset loops if needed
            if ai_response:
                output_log.append(ai_response)
            elif alerts:
                output_log.append(f"{C_WARN}[AI]: Warning. {alerts[0]} detected.{C_RESET}")

        return output_log


    def _trigger_scenario(self, name):
        if name in self.scenarios:
            self.tick_count = 0
            self.active_scenario_events = list(self.scenarios[name]["events"])
            return True
        return False

    def _process_scenarios(self):
        if not self.active_scenario_events: return
        remaining = []
        for event in self.active_scenario_events:
            if event["tick"] == self.tick_count:
                if event["type"] == "SET_TELEMETRY": self.telemetry[event['key']] = event['value']
            elif event["tick"] > self.tick_count: remaining.append(event)
        self.active_scenario_events = remaining

    def apply_feedback_loops(self, actions):
        """
        Simulate the effect of autonomous actions on the environment.
        """
        if not actions: return

        if any("FIRE SUPPRESSION" in a for a in actions):
            if self.telemetry['temperature'] > 25.0:
                self.telemetry['temperature'] -= 8.0 

        if any("INCREASING OXYGEN" in a for a in actions):
            if self.telemetry['oxygen'] < 21.0:
                self.telemetry['oxygen'] += 1.0

# ==============================================================================
# UI LOOP
# ==============================================================================
def type_effect(text, color=C_RESET):
    sys.stdout.write(color)
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(0.005)
    sys.stdout.write(C_RESET + "\n")

def run_live_demo():
    system = AUREXIS_System()
    os.system('cls' if os.name == 'nt' else 'clear')
    print(f"{C_AI}╔══ AUREXIS-V2.1 STRICT ARCHITECTURE ══════════════════════╗{C_RESET}")
    print(f"{C_AI}║   SYSTEM READY | LISTENING...                         ║{C_RESET}")
    print(f"{C_AI}╚═══════════════════════════════════════════════════════╝{C_RESET}")
    
    while True:
        try:
            print(f"\n{C_USER}┌──({USER_NAME_DEFAULT})")
            user_in = input(f"└─> ").strip()
            
            if user_in.lower() == "exit": break
            
            logs = system.run_cycle(user_in)
            for log in logs:
                if "[AI]" in log or C_AI in log: type_effect(log)
                else: print(log)
                
        except KeyboardInterrupt: break

if __name__ == "__main__":
    run_live_demo()
