"""
================================================================================
 █████╗ ██╗   ██╗██████╗ ███████╗██╗  ██╗██╗███████╗
██╔══██╗██║   ██║██╔══██╗██╔════╝╚██╗██╔╝██║██╔════╝
███████║██║   ██║██████╔╝█████╗   ╚███╔╝ ██║███████╗
██╔══██║██║   ██║██╔══██╗██╔══╝   ██╔██╗ ██║╚════██║
██║  ██║╚██████╔╝██║  ██║███████╗██╔╝ ██╗██║███████║
╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═╝╚══════╝
================================================================================
AUREXIS — Autonomous Unified Response & Extreme eXigency Intelligence System
================================================================================

Central Orchestrator — Integrates all subsystem modules:
  ├── Voice      → Speech recognition, intent reasoning, panic/silence detection
  ├── Core       → World model, survival planner, autonomy engine, human state
  ├── Environment → Tsunami, nuclear, lava, arctic, fire handlers
  ├── Health     → Vitals monitor, injury AI, medical AI, mental health
  ├── Survival   → Food, water, rations, expiration tracking
  ├── Entertainment → Games, learning, companionship conversation
  ├── Rescue     → Satellite link, distress broadcasting, emergency beacon
  └── Security   → Air-gap core, command validator, tamper detection

Architecture:
  ┌──────────────────────────────────────────────────────┐
  │              AUREXIS ORCHESTRATOR                     │
  │  ┌────────────┐  ┌────────────┐  ┌──────────────┐   │
  │  │   VOICE    │  │    CORE    │  │ ENVIRONMENT  │   │
  │  │ STT/Intent │  │WorldModel  │  │ Tsunami/Nuke │   │
  │  │ Panic/Sil. │  │Planner/Aut │  │ Lava/Arc/Fire│   │
  │  └────────────┘  └────────────┘  └──────────────┘   │
  │  ┌────────────┐  ┌────────────┐  ┌──────────────┐   │
  │  │  HEALTH    │  │  SURVIVAL  │  │ENTERTAINMENT │   │
  │  │ Vitals/Inj │  │ Food/Water │  │ Games/Learn  │   │
  │  │ Med/Mental │  │ Ration/Exp │  │ Conversation │   │
  │  └────────────┘  └────────────┘  └──────────────┘   │
  │  ┌────────────┐  ┌─────────────────────────────┐    │
  │  │  RESCUE    │  │         SECURITY             │    │
  │  │ Sat/Beacon │  │ AirGap │ CmdValid │ Tamper  │    │
  │  │ Distress   │  │       (AIR-GAPPED CORE)      │    │
  │  └────────────┘  └─────────────────────────────┘    │
  └──────────────────────────────────────────────────────┘

================================================================================
"""

import sys
import time
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum, auto

# Ensure UTF-8 console so box-drawing / emoji banners don't crash on Windows (cp1252)
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

# ─── Module Imports ───────────────────────────────────────────────────────────
from voice import SpeechToText, IntentReasoner, PanicDetector, SilenceMonitor
from core import WorldModel, SurvivalPlanner, AutonomyEngine, HumanStateModel
from environment import TsunamiHandler, NuclearHandler, LavaHandler, ArcticHandler, FireHandler
from health import VitalsMonitor, InjuryAI, MedicalAI, MentalAI
from survival import FoodManager, WaterManager, RationPlanner, ExpirationMonitor
from entertainment import GameEngine, LearningAI, ConversationAI
from rescue import SatelliteLink, DistressAI, BeaconController
from security import AirGapCore, CommandValidator, TamperDetection


# ─── System State ─────────────────────────────────────────────────────────────

class SystemPhase(Enum):
    BOOT = auto()
    STANDBY = auto()
    ACTIVE = auto()
    EMERGENCY = auto()
    LOCKDOWN = auto()
    RESCUE_PENDING = auto()
    SHUTDOWN = auto()


@dataclass
class AurexisState:
    """Global system state."""
    phase: SystemPhase = SystemPhase.BOOT
    cycle_count: int = 0
    uptime_seconds: float = 0.0
    active_threats: List[str] = field(default_factory=list)
    user_ids: List[str] = field(default_factory=lambda: ["user_01"])
    primary_user: str = "user_01"
    last_voice_input: str = ""
    last_ai_response: str = ""
    boot_time: float = field(default_factory=time.time)


# ─── AUREXIS Orchestrator ─────────────────────────────────────────────────────

class AurexisSystem:
    """
    AUREXIS — Central intelligence orchestrator.
    Connects all subsystem modules into a unified survival AI.
    """

    VERSION = "3.0.0"
    CODENAME = "AUREXIS"

    def __init__(self, user_count: int = 1, user_ids: List[str] = None):
        print(f"\n{'='*60}")
        print(f"  AUREXIS v{self.VERSION} — Booting...")
        print(f"{'='*60}\n")

        self.state = AurexisState(
            user_ids=user_ids or [f"user_{i+1:02d}" for i in range(user_count)]
        )
        self.state.primary_user = self.state.user_ids[0]

        # ─── Voice Module ─────────────────────────────────────
        self.stt = SpeechToText()
        self.intent_reasoner = IntentReasoner()
        self.panic_detector = PanicDetector()
        self.silence_monitor = SilenceMonitor()

        # ─── Core AI Brain ────────────────────────────────────
        self.world_model = WorldModel()
        self.planner = SurvivalPlanner()
        self.autonomy = AutonomyEngine()
        self.human_state = HumanStateModel()

        # ─── Environment Handlers ─────────────────────────────
        self.env_tsunami = TsunamiHandler()
        self.env_nuclear = NuclearHandler()
        self.env_lava = LavaHandler()
        self.env_arctic = ArcticHandler()
        self.env_fire = FireHandler()

        # ─── Health Module ────────────────────────────────────
        self.vitals = VitalsMonitor()
        self.injury_ai = InjuryAI()
        self.medical_ai = MedicalAI()
        self.mental_ai = MentalAI()

        # ─── Survival Module ──────────────────────────────────
        self.food = FoodManager(user_count=len(self.state.user_ids))
        self.water = WaterManager(user_count=len(self.state.user_ids))
        self.ration_planner = RationPlanner()
        self.expiration = ExpirationMonitor()

        # ─── Entertainment Module ─────────────────────────────
        self.games = GameEngine()
        self.learning = LearningAI()
        self.conversation = ConversationAI()

        # ─── Rescue Module ────────────────────────────────────
        self.satellite = SatelliteLink()
        self.distress = DistressAI()
        self.beacon = BeaconController()

        # ─── Security Module ──────────────────────────────────
        self.air_gap = AirGapCore()
        self.cmd_validator = CommandValidator()
        self.tamper = TamperDetection()

        # ─── Boot complete ────────────────────────────────────
        self.state.phase = SystemPhase.STANDBY
        print("  [OK] Voice module loaded")
        print("  [OK] Core AI brain loaded")
        print("  [OK] Environment handlers loaded (5 scenarios)")
        print("  [OK] Health module loaded")
        print("  [OK] Survival module loaded")
        print("  [OK] Entertainment module loaded")
        print("  [OK] Rescue module loaded")
        print("  [OK] Security module loaded (air-gap core ACTIVE)")
        print(f"\n  AUREXIS is ONLINE. {len(self.state.user_ids)} user(s) registered.")
        print(f"{'='*60}\n")

    # ──────────────────────────────────────────────────────────────────────────
    #  MAIN CYCLE — Runs every tick (1 second)
    # ──────────────────────────────────────────────────────────────────────────

    def cycle(self, sensor_data: Dict[str, Any] = None,
              voice_input: str = None) -> Dict[str, Any]:
        """
        Execute one system cycle.
        This is the heartbeat of AUREXIS — called every tick.

        Args:
            sensor_data: Dict of raw sensor readings
            voice_input: Raw voice/text input from user (if any)

        Returns:
            Dict with AI response, actions taken, and system state
        """
        self.state.cycle_count += 1
        self.state.uptime_seconds = time.time() - self.state.boot_time
        sensor_data = sensor_data or {}
        response = {
            "cycle": self.state.cycle_count,
            "phase": self.state.phase.name,
            "actions": [],
            "ai_response": "",
            "alerts": [],
            "status": {},
        }

        # ── Step 1: Security — Tamper check on sensor data ──
        if sensor_data:
            tamper_alerts = self.tamper.check_sensor_validity(sensor_data)
            for ta in tamper_alerts:
                response["alerts"].append(f"🔒 SECURITY: {ta.description}")
            if self.tamper.should_lockdown():
                self.air_gap.engage_lockdown()
                self.state.phase = SystemPhase.LOCKDOWN
                response["ai_response"] = "Security breach detected. Lockdown engaged."
                return response

        # ── Step 2: Process voice input ──
        intent_result = None
        panic_result = None
        if voice_input:
            self.state.last_voice_input = voice_input

            # Security: check for code injection
            injection = self.tamper.check_command_injection(voice_input)
            if injection:
                response["alerts"].append(f"🔒 {injection.description}")
                response["ai_response"] = "Command rejected for security reasons."
                return response

            # Transcribe (simulated — in production this is real audio)
            transcription = self.stt.transcribe(voice_input)

            # Detect panic from voice
            vitals = self._get_primary_vitals_dict()
            panic_result = self.panic_detector.assess(
                text=transcription.text,
                is_screaming=transcription.is_screaming,
                speech_rate_wpm=transcription.speech_rate_wpm,
                volume_db=transcription.volume_db,
                heart_rate=vitals.get("heart_rate", 75.0),
                is_broken_speech=transcription.is_broken_speech
            )
            if panic_result.score > 0.6:
                response["alerts"].append(f"⚠ PANIC DETECTED (level: {panic_result.score:.0%})")
                response["actions"].append("Activating calming protocol")
                self.state.phase = SystemPhase.EMERGENCY

            # Reason intent
            intent_result = self.intent_reasoner.reason(
                text=transcription.text,
                is_screaming=transcription.is_screaming,
                is_broken_speech=transcription.is_broken_speech,
                silence_streak=self.stt.get_silence_duration()
            )

            # Validate command through security
            validation = self.cmd_validator.validate(
                command=transcription.text,
                source="HUMAN",
                danger_score=self._get_danger_score()
            )
            if not validation.allowed:
                response["ai_response"] = (
                    f"I cannot execute that command. {validation.reason}"
                )
                if validation.alternative_suggestion:
                    response["ai_response"] += f"\n{validation.alternative_suggestion}"
                return response

            # Reset silence monitor
            self.silence_monitor.record_speech()
        else:
            # No voice — update silence monitor
            silence_state = self.silence_monitor.check()
            if silence_state.trigger_autonomous:
                response["alerts"].append(
                    f"⚠ User silent for {silence_state.duration_seconds:.0f}s — "
                    f"Autonomy triggered: {silence_state.level.name}"
                )

        # ── Step 3: Update environment handlers ──
        env_actions = self._update_environment(sensor_data)
        response["actions"].extend(env_actions)

        # ── Step 4: Update health ──
        health_alerts = self._update_health(sensor_data)
        response["alerts"].extend(health_alerts)

        # ── Step 5: Update world model ──
        # ── Step 5: Update world model ──
        # Provide raw environment data for WorldModel threat assessment
        env_state = {
            "temperature_c": sensor_data.get("internal_temp_c", 22),
            "external_temp_c": sensor_data.get("external_temp_c", 15),
            "oxygen_percent": sensor_data.get("oxygen_percent", 21),
            "pressure_hpa": sensor_data.get("pressure_hpa", 1013),
            "radiation_msv": sensor_data.get("radiation_msv", 0.05),
            "fire_detected": sensor_data.get("fire_detected", False),
        }
        self.world_model.update_environment(**env_state)
        
        # Update resources
        res_state = {
            "food_rations": self.food.get_total_rations(),
            "water_liters": self.water.state.total_liters,
            "medkits": self.medical_ai.medkits_available,
            "battery_percent": self.beacon.state.battery_percent,
        }
        self.world_model.update_resources(**res_state)
        
        # Run assessment
        wm_snapshot = self.world_model.assess(
            user_conscious=True,
            user_panic_score=panic_result.score if panic_result else 0.0,
            silence_duration=self.stt.get_silence_duration()
        )
        # Sync orchestrator threats with WorldModel's authoritative threats
        self.state.active_threats = [f"{t.threat_type.name}:{t.severity.name}" for t in wm_snapshot.active_threats]

        # Update human state
        vitals = self._get_primary_vitals_dict()
        self.human_state.update_vitals(self.state.primary_user, **vitals)

        # ── Step 6: Plan ──
        plan = self.planner.generate_plan(
            danger_score=wm_snapshot.overall_danger_score,
            threats=wm_snapshot.active_threats,
            resources=res_state,
            user_conscious=True,
            reasoning_log=wm_snapshot.causal_reasoning
        )
        for action in plan.immediate_actions:
            if action.auto_execute:
                response["actions"].append(f"AUTO: {action.action}")

        # ── Step 7: Determine system phase ──
        if self.state.active_threats:
            self.state.phase = SystemPhase.EMERGENCY
        elif self.distress.broadcasting:
            self.state.phase = SystemPhase.RESCUE_PENDING
        else:
            self.state.phase = SystemPhase.ACTIVE

        # ── Step 8: Process intent ──
        if intent_result:
            ai_response = self._handle_intent(intent_result)
            response["ai_response"] = ai_response
            self.state.last_ai_response = ai_response

        # ── Step 9: Auto-broadcast rescue if needed ──
        if self.distress.should_broadcast():
            broadcast = self.distress.broadcast()
            response["actions"].append(broadcast)

        # ── Build status ──
        response["status"] = self.get_full_status()
        response["phase"] = self.state.phase.name

        return response

    # ──────────────────────────────────────────────────────────────────────────
    #  INTENT HANDLER — Routes voice commands to module actions
    # ──────────────────────────────────────────────────────────────────────────

    def _handle_intent(self, intent_result) -> str:
        """Route classified intent to appropriate module."""
        intent = intent_result.intent.name if hasattr(intent_result.intent, 'name') else str(intent_result.intent)
        intent_lower = intent.lower()

        # Emergency intents
        if "emergency" in intent_lower or "help" in intent_lower:
            self.state.phase = SystemPhase.EMERGENCY
            self.distress.initiate_distress(
                priority="MAYDAY",
                location="Last known position",
                health_summary=self.vitals.get_status(self.state.primary_user),
                environment_summary=self._get_environment_summary_text(),
                user_conscious=True,
            )
            self.beacon.activate("BURST")
            return "Emergency protocol activated. Distress signal broadcasting. Beacon on BURST mode."

        # Status queries
        if "status" in intent_lower or "report" in intent_lower:
            return self._generate_status_report()

        # Health / medical
        if "medical" in intent_lower or "injury" in intent_lower or "hurt" in intent_lower:
            return f"Medical system ready. {self.medical_ai.get_medkit_status()}\n{self.vitals.get_status(self.state.primary_user)}"

        # Food / water
        if "food" in intent_lower or "eat" in intent_lower or "hungry" in intent_lower:
            result = self.food.consume()
            return result

        if "water" in intent_lower or "drink" in intent_lower or "thirsty" in intent_lower:
            result = self.water.consume()
            return result

        if "ration" in intent_lower or "supplies" in intent_lower or "inventory" in intent_lower:
            return f"{self.food.get_inventory_report()}\n\n{self.water.get_status()}"

        # Entertainment
        if "game" in intent_lower or "play" in intent_lower or "bored" in intent_lower:
            game = self.games.get_random_game()
            return f"Let's play! 🎮\n{game.question}"

        if "learn" in intent_lower or "teach" in intent_lower or "lesson" in intent_lower:
            title, content = self.learning.get_lesson()
            return f"{title}\n{content}"

        if "story" in intent_lower or "tell me" in intent_lower or "talk" in intent_lower:
            return self.conversation.tell_story()

        if "lonely" in intent_lower or "scared" in intent_lower or "sad" in intent_lower:
            emotion = "lonely" if "lonely" in intent_lower else "scared" if "scared" in intent_lower else "sad"
            return self.conversation.respond_emotional(emotion)

        # Rescue
        if "rescue" in intent_lower or "sos" in intent_lower or "signal" in intent_lower:
            sat_status = self.satellite.connect()
            beacon_status = self.beacon.activate()
            return f"Rescue systems activated.\n{sat_status}\n{beacon_status}"

        # Mental health
        if "breathe" in intent_lower or "calm" in intent_lower or "relax" in intent_lower:
            return self.mental_ai.get_breathing_exercise()

        if "fact" in intent_lower:
            return self.conversation.fun_fact()

        # Default — conversational
        return self.conversation.respond_emotional("default")

    # ──────────────────────────────────────────────────────────────────────────
    #  ENVIRONMENT UPDATE
    # ──────────────────────────────────────────────────────────────────────────

    def _update_environment(self, sensor_data: Dict) -> List[str]:
        """Update all environment handlers and collect actions."""
        actions = []
        self.state.active_threats = []

        # External temperature (lava/arctic)
        ext_temp = sensor_data.get("external_temp_c", 15)
        int_temp = sensor_data.get("internal_temp_c", 22)

        if ext_temp > 100:
            self.env_lava.update(ext_temp, int_temp)
            actions.extend(self.env_lava.get_actions())
            if self.env_lava.state.danger_level != "SAFE":
                self.state.active_threats.append(f"EXTREME_HEAT:{self.env_lava.state.danger_level}")

        if ext_temp < 0:
            wind = sensor_data.get("wind_speed_kmh", 0)
            self.env_arctic.update(ext_temp, int_temp, wind)
            actions.extend(self.env_arctic.get_actions())
            if self.env_arctic.state.hypothermia_risk != "NONE":
                self.state.active_threats.append(f"EXTREME_COLD:{self.env_arctic.state.hypothermia_risk}")

        # Radiation
        radiation = sensor_data.get("radiation_msv", 0.05)
        if radiation > 0.5:
            self.env_nuclear.update(radiation)
            actions.extend(self.env_nuclear.get_actions())
            if self.env_nuclear.state.exposure_category != "SAFE":
                self.state.active_threats.append(f"RADIATION:{self.env_nuclear.state.exposure_category}")

        # Pressure (tsunami/depth)
        pressure = sensor_data.get("pressure_hpa", 1013)
        if pressure > 1100:
            self.env_tsunami.update(pressure)
            actions.extend(self.env_tsunami.get_actions())
            if self.env_tsunami.state.is_submerged:
                self.state.active_threats.append(f"SUBMERSION:depth_{self.env_tsunami.state.depth_meters}m")

        # Fire
        fire = sensor_data.get("fire_detected", False)
        fire_temp = sensor_data.get("fire_temp_c", 22)
        oxygen = sensor_data.get("oxygen_percent", 21)
        smoke = sensor_data.get("smoke_level", 0)
        if fire:
            self.env_fire.update(fire, fire_temp, oxygen, smoke)
            actions.extend(self.env_fire.get_actions())
            if self.env_fire.state.fire_intensity != "NONE":
                self.state.active_threats.append(f"FIRE:{self.env_fire.state.fire_intensity}")

        return actions

    # ──────────────────────────────────────────────────────────────────────────
    #  HEALTH UPDATE
    # ──────────────────────────────────────────────────────────────────────────

    def _update_health(self, sensor_data: Dict) -> List[str]:
        """Update health monitoring and return alert messages."""
        alerts = []
        uid = self.state.primary_user

        vitals_data = {
            "heart_rate": sensor_data.get("heart_rate", 75),
            "spo2": sensor_data.get("spo2", 98),
            "body_temp_c": sensor_data.get("body_temp_c", 37),
            "systolic_bp": sensor_data.get("systolic_bp", 120),
            "diastolic_bp": sensor_data.get("diastolic_bp", 80),
            "respiratory_rate": sensor_data.get("respiratory_rate", 16),
        }

        vital_alerts = self.vitals.record(uid, **vitals_data)
        for va in vital_alerts:
            alerts.append(f"🏥 {va.message}")

        # Mental health check
        isolation_hours = self.state.uptime_seconds / 3600
        assessment = self.mental_ai.assess(
            hours_isolated=isolation_hours,
            fatigue=self.human_state.get_fatigue() if hasattr(self.human_state, 'get_fatigue') else 0.3,
        )
        if assessment.mood.name in ("PANIC", "ANXIOUS", "DEPRESSED"):
            alerts.append(f"🧠 Mental: {assessment.mood.name} — {assessment.recommended_action[:80]}")

        return alerts

    # ──────────────────────────────────────────────────────────────────────────
    #  HELPERS
    # ──────────────────────────────────────────────────────────────────────────

    def _get_primary_vitals_dict(self) -> Dict:
        reading = self.vitals.get_reading(self.state.primary_user)
        if not reading:
            return {"heart_rate": 75, "spo2": 98}
        return {
            "heart_rate": reading.heart_rate,
            "spo2": reading.spo2,
            "body_temp_c": reading.body_temp_c,
        }

    def _get_danger_score(self) -> float:
        """0-1 danger score based on active threats."""
        if not self.state.active_threats:
            return 0.0
        critical_keywords = ["CRITICAL", "LETHAL", "INFERNO", "SEVERE"]
        for threat in self.state.active_threats:
            if any(kw in threat for kw in critical_keywords):
                return 0.9
        return min(1.0, len(self.state.active_threats) * 0.3)

    def _get_environment_summary(self) -> Dict:
        return {
            "lava": self.env_lava.state.danger_level,
            "arctic": self.env_arctic.state.hypothermia_risk,
            "nuclear": self.env_nuclear.state.exposure_category,
            "tsunami": "SUBMERGED" if self.env_tsunami.state.is_submerged else "SURFACE",
            "fire": self.env_fire.state.fire_intensity,
        }

    def _get_environment_summary_text(self) -> str:
        parts = []
        if self.env_lava.state.danger_level != "SAFE":
            parts.append(self.env_lava.get_status())
        if self.env_arctic.state.hypothermia_risk != "NONE":
            parts.append(self.env_arctic.get_status())
        if self.env_nuclear.state.exposure_category != "SAFE":
            parts.append(self.env_nuclear.get_status())
        if self.env_tsunami.state.is_submerged:
            parts.append(self.env_tsunami.get_status())
        if self.env_fire.state.fire_detected:
            parts.append(self.env_fire.get_status())
        return " | ".join(parts) if parts else "Environment: Normal"

    def _get_resource_summary(self) -> Dict:
        return {
            "food_days": self.food.get_days_remaining(),
            "water_liters": self.water.state.total_liters,
            "medkits": self.medical_ai.medkits_available,
            "beacon_battery": self.beacon.state.battery_percent,
        }

    def _generate_status_report(self) -> str:
        lines = [
            f"═══ AUREXIS STATUS REPORT ═══",
            f"Phase: {self.state.phase.name}",
            f"Uptime: {self.state.uptime_seconds/3600:.1f} hours",
            f"Cycle: #{self.state.cycle_count}",
            f"",
            f"ENVIRONMENT: {self._get_environment_summary_text()}",
            f"HEALTH: {self.vitals.get_status(self.state.primary_user)}",
            f"MENTAL: {self.mental_ai.get_status()}",
            f"FOOD: {self.food.get_status()}",
            f"WATER: {self.water.get_status()}",
            f"RESCUE: {self.distress.get_status()}",
            f"BEACON: {self.beacon.get_status()}",
            f"SATELLITE: {self.satellite.get_status()}",
            f"SECURITY: {self.air_gap.get_status()}",
            f"══════════════════════════════",
        ]
        return "\n".join(lines)

    def get_full_status(self) -> Dict:
        return {
            "phase": self.state.phase.name,
            "uptime_hours": round(self.state.uptime_seconds / 3600, 2),
            "cycle": self.state.cycle_count,
            "threats": self.state.active_threats,
            "food_days": self.food.get_days_remaining(),
            "water_liters": self.water.state.total_liters,
            "medkits": self.medical_ai.medkits_available,
            "autonomy": self.autonomy.get_level() if hasattr(self.autonomy, 'get_level') else "HUMAN_CONTROL",
            "security": self.air_gap.get_status(),
        }

    # ──────────────────────────────────────────────────────────────────────────
    #  INTERACTIVE LOOP — For command-line testing
    # ──────────────────────────────────────────────────────────────────────────

    def run_interactive(self):
        """Run AUREXIS in interactive mode (terminal-based)."""
        print("\nAUREXIS Interactive Mode — Type commands. Say 'exit' to stop.\n")
        sensor_data = {
            "external_temp_c": 15, "internal_temp_c": 22,
            "heart_rate": 75, "spo2": 98, "body_temp_c": 37,
            "oxygen_percent": 21, "pressure_hpa": 1013,
            "radiation_msv": 0.05,
        }

        while True:
            try:
                user_input = input("\n> You: ").strip()
                if not user_input or user_input.lower() in ("exit", "quit", "shutdown"):
                    print("\nAUREXIS shutting down. Stay safe.")
                    break

                result = self.cycle(sensor_data=sensor_data, voice_input=user_input)

                # Display alerts
                for alert in result.get("alerts", []):
                    print(f"  {alert}")

                # Display actions
                for action in result.get("actions", []):
                    print(f"  → {action}")

                # Display AI response
                ai_resp = result.get("ai_response", "")
                if ai_resp:
                    print(f"\n  AUREXIS: {ai_resp}")

            except KeyboardInterrupt:
                print("\n\nAUREXIS: Emergency interrupt received. Saving state...")
                break
            except Exception as e:
                print(f"\n  [System Error: {e}]")

    def run_scenario(self, scenario_name: str, steps: List[Dict]) -> List[Dict]:
        """Run a pre-defined scenario (for testing/demo)."""
        results = []
        print(f"\n{'='*60}")
        print(f"  SCENARIO: {scenario_name}")
        print(f"{'='*60}\n")

        for i, step in enumerate(steps):
            print(f"  [Step {i+1}] {step.get('description', '')}")
            result = self.cycle(
                sensor_data=step.get("sensors", {}),
                voice_input=step.get("voice", None),
            )
            results.append(result)

            for alert in result.get("alerts", []):
                print(f"    {alert}")
            for action in result.get("actions", []):
                print(f"    → {action}")
            if result.get("ai_response"):
                print(f"    AUREXIS: {result['ai_response'][:120]}")
            print()

        print(f"  Scenario complete. {len(steps)} steps executed.\n")
        return results


# ─── Entry Point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    system = AurexisSystem(user_count=1)
    system.run_interactive()
