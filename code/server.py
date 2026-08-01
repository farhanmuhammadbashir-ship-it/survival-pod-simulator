"""
================================================================================
AUREXIS — Unified FastAPI Server
================================================================================
This is the REAL integrated system. It instantiates every rule-based module in
`code/` and exposes them over a clean REST + WebSocket API that the web HUD
drives directly.

What is REAL here (rule-based logic, running live):
  - IntentReasoner        semantic intent classification (25 intents)
  - WorldModel            threshold threat detection + causal reasoning
  - AutonomyEngine        autonomy-level state machine + command validation
  - SilenceMonitor        prolonged-silence escalation  → Zero-Interaction Protocol
  - HumanStateModel       infers consciousness/fear/stress from vitals
  - VitalsMonitor         vital-sign threshold alerts
  - InjuryAI / MedicalAI  triage + treatment planning
  - RationPlanner         adaptive rationing (the sim's engine)
  - PanicDetector         multi-signal panic scoring
  - GameEngine            trivia / word / math with adaptive difficulty
  - ConversationAI        stories + emotional-support companionship
  - DistressAI / SatelliteLink / BeaconController   rescue relay

What is SIMULATED (honestly labelled in the UI):
  - Voice input/output    handled by the browser's Web Speech API (real STT/TTS
                          in the client); this server also has a text pipeline.
  - Satellite / beacon    a modelled relay — there is NO real satellite modem.
                          Wire a real Iridium/Swarm SDK into rescue/satellite_link.py
                          to make it physical.

Run:  python server.py         (or: uvicorn server:app --host 0.0.0.0 --port 8000)
================================================================================
"""

import os
import sys
import re
import time
import json
import asyncio
import threading
import urllib.request
from typing import Dict, List, Optional, Any

# ── ensure code/ is importable whether run as `python server.py` or uvicorn ──
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
STATIC_DIR = os.path.join(SCRIPT_DIR, "static")

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ── real AUREXIS modules ─────────────────────────────────────────────────────
from core.world_model import WorldModel, ThreatSeverity
from survival.ration_planner import RationPlanner
from voice.speech_to_text import SpeechToText
from voice.intent_reasoner import IntentReasoner, SystemIntent
from voice.panic_detection import PanicDetector
from voice.silence_monitor import SilenceMonitor, SilenceLevel
from core.autonomy_engine import AutonomyEngine, AutonomyLevel
from core.human_state_model import HumanStateModel
from health.vitals import VitalsMonitor
from health.injury_ai import InjuryAI
from health.medical_ai import MedicalAI
from entertainment.games import GameEngine
from entertainment.conversation_ai import ConversationAI
from rescue.distress_ai import DistressAI
from rescue.satellite_link import SatelliteLink
from rescue.beacon_controller import BeaconController
from security.air_gap_core import AirGapCore

USER_ID = "U001"
USER_NAME = "Commander"
POD_LAT = float(os.environ.get("POD_LAT", "34.0522"))
POD_LON = float(os.environ.get("POD_LON", "-118.2437"))
POD_NAME = os.environ.get("POD_NAME", "AUREXIS-01")
POD_LOCATION = f"{POD_LAT} N, {abs(POD_LON)} {'E' if POD_LON >= 0 else 'W'}  (pod {POD_NAME})"

# Zero-Interaction demo acceleration: real SilenceMonitor thresholds are
# 30/60/120/300 s. For a live demo we advance its virtual clock 10x so the full
# escalation to autonomous distress plays out in ~30 s. Clearly labelled in UI.
ZERO_INTERACTION_SPEEDUP = 10.0

# ── Real emergency contact via ntfy.sh (free push notifications) ─────────────
# This is a genuine internet relay — a real push lands on any phone/desktop
# subscribed to the topic in the ntfy app. It is NOT satellite RF; it is honestly
# an internet alert. Set NTFY_TOPIC to your own (ideally private) topic name and
# subscribe to it in the ntfy app (https://ntfy.sh) to receive AUREXIS alerts.
NTFY_SERVER = os.environ.get("NTFY_SERVER", "https://ntfy.sh").rstrip("/")
NTFY_TOPIC = os.environ.get("NTFY_TOPIC", "aurexis-alerts")
NTFY_ENABLED = os.environ.get("NTFY_ENABLED", "1") != "0"

# ── Optional real LLM brain (Google Gemini free tier) ────────────────────────
# When GEMINI_API_KEY is set, general/unknown questions get real AI answers.
# Get a free key (no card) at https://aistudio.google.com/apikey
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-1.5-flash-latest")
GEMINI_ENABLED = bool(GEMINI_API_KEY)


def query_gemini(user_text: str, situation: str = "") -> Optional[str]:
    """Ask Gemini for a general answer. Returns None if disabled or on error."""
    if not GEMINI_ENABLED:
        return None
    try:
        url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
               f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}")
        prompt = (
            "You are AUREXIS, the calm AI aboard an autonomous survival pod. "
            "Answer the occupant concisely and helpfully (2-4 sentences). "
            + (f"Current pod situation: {situation}. " if situation else "")
            + f"\n\nOccupant said: {user_text}"
        )
        body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
        req = urllib.request.Request(
            url, data=body, headers={"Content-Type": "application/json"}, method="POST")
        resp = urllib.request.urlopen(req, timeout=15).read().decode()
        data = json.loads(resp)
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception:
        return None


def query_weather() -> Optional[str]:
    """Real live weather for the pod's coordinates via Open-Meteo (free, no key)."""
    try:
        url = (f"https://api.open-meteo.com/v1/forecast?latitude={POD_LAT}&longitude={POD_LON}"
               "&current=temperature_2m,precipitation,wind_speed_10m"
               "&daily=precipitation_probability_max,temperature_2m_max,temperature_2m_min"
               "&timezone=auto&forecast_days=1")
        data = json.loads(urllib.request.urlopen(url, timeout=10).read().decode())
        cur = data.get("current", {})
        daily = data.get("daily", {})
        rain = (daily.get("precipitation_probability_max") or [None])[0]
        tmax = (daily.get("temperature_2m_max") or [None])[0]
        tmin = (daily.get("temperature_2m_min") or [None])[0]
        ctemp = cur.get("temperature_2m")
        wind = cur.get("wind_speed_10m")
        return (f"Live conditions outside the pod ({POD_LAT}, {POD_LON}): "
                f"currently {ctemp}°C, wind {wind} km/h. "
                f"Today {tmin}–{tmax}°C, chance of rain {rain}%.")
    except Exception:
        return None


def send_ntfy(title: str, message: str, priority: str = "urgent",
              tags: str = "rotating_light") -> None:
    """Fire-and-forget a real push notification (non-blocking daemon thread)."""
    if not NTFY_ENABLED or not NTFY_TOPIC:
        return

    def _post():
        try:
            req = urllib.request.Request(
                f"{NTFY_SERVER}/{NTFY_TOPIC}",
                data=message.encode("utf-8"),
                headers={
                    "Title": title.encode("ascii", "ignore").decode() or "AUREXIS",
                    "Priority": priority,
                    "Tags": tags,
                },
                method="POST",
            )
            urllib.request.urlopen(req, timeout=5)
        except Exception:
            pass  # never let a notification failure affect the survival logic

    threading.Thread(target=_post, daemon=True).start()


class AurexisSystem:
    """Single-pod live system holding every module + demo state."""

    def __init__(self):
        # perception / cognition
        self.world = WorldModel()
        self.stt = SpeechToText()
        self.intent = IntentReasoner()
        self.panic = PanicDetector()
        self.silence = SilenceMonitor()
        self.autonomy = AutonomyEngine()
        self.humans = HumanStateModel()
        # health
        self.vitals = VitalsMonitor()
        self.injury = InjuryAI()
        self.medical = MedicalAI(medkit_count=self.world.resources.medkits)
        # wellbeing
        self.games = GameEngine()
        self.convo = ConversationAI()
        self.game_session = None
        # rescue
        self.distress = DistressAI()
        self.satellite = SatelliteLink()
        self.beacon = BeaconController()
        # security
        self.airgap = AirGapCore()

        # live derived state
        self.humans.register_user(USER_ID, USER_NAME)
        self.vitals.record(USER_ID, heart_rate=72, spo2=98, body_temp_c=37.0,
                           respiratory_rate=16, systolic_bp=120, diastolic_bp=80)
        self.panic_score = 0.0
        self.last_intent = None
        self.event_log: List[Dict[str, Any]] = []

        # zero-interaction demo
        self.zero_interaction_armed = False
        self._zi_arm_time = 0.0
        self._zi_last_level = SilenceLevel.NONE

        self.assess()

    # ── core assessment ──────────────────────────────────────────────────────
    def assess(self):
        hs = self.humans.get_state(USER_ID)
        conscious = hs.is_conscious if hs else True
        silence = self.silence.get_silence_duration()
        return self.world.assess(user_conscious=conscious,
                                 user_panic_score=self.panic_score,
                                 silence_duration=silence)

    def log_event(self, kind: str, message: str, level: str = "info"):
        evt = {"t": time.strftime("%H:%M:%S"), "kind": kind,
               "message": message, "level": level}
        self.event_log.append(evt)
        self.event_log = self.event_log[-60:]
        return evt

    # ── full snapshot for the HUD ────────────────────────────────────────────
    def snapshot(self) -> Dict[str, Any]:
        snap = self.assess()
        hs = self.humans.get_state(USER_ID)
        vr = self.vitals.get_reading(USER_ID)
        auto = self.autonomy.evaluate(
            danger_score=snap.overall_danger_score,
            user_conscious=hs.is_conscious if hs else True,
            user_panic_score=self.panic_score,
            silence_duration=self.silence.get_silence_duration(),
            active_threat_count=len(snap.active_threats),
        )
        return {
            "timestamp": time.time(),
            "mode": snap.system_mode,
            "danger_score": snap.overall_danger_score,
            "threats": [
                {"type": t.threat_type.name, "severity": t.severity.name,
                 "description": t.description,
                 "ttc": (None if t.time_to_critical_seconds == float("inf")
                         else round(t.time_to_critical_seconds))}
                for t in snap.active_threats
            ],
            "reasoning": snap.causal_reasoning,
            "environment": {
                "oxygen_percent": round(snap.environment.oxygen_percent, 1),
                "temperature_c": round(snap.environment.temperature_c, 1),
                "radiation_msv": round(snap.environment.radiation_msv, 2),
                "pressure_hpa": round(snap.environment.pressure_hpa, 0),
                "hull_integrity": round(snap.environment.hull_integrity, 0),
                "co2_ppm": round(snap.environment.co2_ppm, 0),
                "fire_detected": snap.environment.fire_detected,
                "water_breach": snap.environment.water_breach,
            },
            "resources": {
                "food_rations": snap.resources.food_rations,
                "water_liters": round(snap.resources.water_liters, 1),
                "medkits": self.medical.medkits_available,
                "battery_percent": round(snap.resources.battery_percent, 0),
            },
            "vitals": {
                "heart_rate": round(vr.heart_rate) if vr else None,
                "spo2": round(vr.spo2) if vr else None,
                "body_temp_c": round(vr.body_temp_c, 1) if vr else None,
                "respiratory_rate": round(vr.respiratory_rate) if vr else None,
                "systolic_bp": round(vr.systolic_bp) if vr else None,
                "diastolic_bp": round(vr.diastolic_bp) if vr else None,
                "stress_index": vr.stress_index if vr else None,
            },
            "human": {
                "conscious": hs.is_conscious if hs else True,
                "consciousness_confidence": hs.consciousness_confidence if hs else 1.0,
                "fear_level": hs.fear_level if hs else 0.0,
                "stress_level": hs.stress_level if hs else 0.0,
                "fatigue_level": hs.fatigue_level if hs else 0.0,
                "panic_score": round(self.panic_score, 2),
            },
            "autonomy": {
                "level": auto.level.name,
                "level_value": auto.level.value,
                "reason": auto.reason,
                "actions": auto.actions_taken,
                "human_can_override": auto.human_can_override,
            },
            "silence": {
                "duration": round(self.silence.get_silence_duration(), 1),
                "level": self.silence.current_level.name,
                "armed": self.zero_interaction_armed,
            },
            "rescue": {
                "satellite": self.satellite.get_status(),
                "beacon": self.beacon.get_status(),
                "distress": self.distress.get_status(),
                "airgap": self.airgap.get_status(),
                "ntfy_topic": NTFY_TOPIC if NTFY_ENABLED else None,
                "ntfy_server": NTFY_SERVER,
            },
            "location": POD_LOCATION,
            "ai_brain": "gemini" if GEMINI_ENABLED else "rule-based",
            "events": self.event_log[-12:],
        }

    # ── the MAIN interaction pipeline (text or browser-voice transcript) ─────
    def interact(self, text: str, source: str = "voice") -> Dict[str, Any]:
        # 1) STT layer (language / screaming / broken-speech detection)
        tr = self.stt.transcribe(text)
        # 2) reset silence — the user just spoke
        self.silence.record_speech()
        # 3) panic scoring (multi-signal)
        pa = self.panic.detect(text) if hasattr(self.panic, "detect") else None
        if pa is not None and hasattr(pa, "score"):
            self.panic_score = float(pa.score)
        # 4) intent classification (the real "brain")
        ir = self.intent.reason(tr.text, is_screaming=tr.is_screaming,
                                is_broken_speech=tr.is_broken_speech)
        self.last_intent = ir
        # 5) route intent → module → spoken response
        response, actions = self._route(ir, text)

        snap = self.assess()
        return {
            "heard": tr.text,
            "language": tr.language.value,
            "is_screaming": tr.is_screaming,
            "is_broken_speech": tr.is_broken_speech,
            "intent": ir.intent.name,
            "confidence": ir.confidence,
            "reasoning": ir.reasoning,
            "is_emergency": ir.is_emergency,
            "panic_score": round(self.panic_score, 2),
            "response": response,
            "actions": actions,
            "mode": snap.system_mode,
            "danger_score": snap.overall_danger_score,
        }

    def _route(self, ir, raw_text: str):
        """Map a classified intent to a concrete module action + spoken reply."""
        I = SystemIntent
        intent = ir.intent
        actions: List[str] = []
        low = raw_text.lower()

        # Weather questions FIRST — otherwise substring matches ("eat" inside
        # "weather") misroute them. Real live data; never overrides an emergency.
        if not ir.is_emergency and re.search(
                r"\b(weather|forecast|rain|raining|sunny|cloudy|storm|wind|"
                r"climate|how hot|how cold|temperature outside|humidity)\b", low):
            w = query_weather()
            if w:
                return w, ["WEATHER:open-meteo"]

        # ---- ENVIRONMENTAL EMERGENCIES ----
        if intent in (I.OXYGEN_EMERGENCY, I.FIRE_EMERGENCY, I.RADIATION_EMERGENCY,
                      I.PRESSURE_EMERGENCY, I.FLOOD_ALERT, I.THERMAL_ALERT, I.COLD_ALERT):
            scenario_map = {
                I.OXYGEN_EMERGENCY: "hypoxia", I.FIRE_EMERGENCY: "fire",
                I.RADIATION_EMERGENCY: "radiation", I.PRESSURE_EMERGENCY: "pressure",
                I.FLOOD_ALERT: "flood", I.THERMAL_ALERT: "hyperthermia",
                I.COLD_ALERT: "hypothermia",
            }
            self.apply_scenario(scenario_map[intent])
            snap = self.assess()
            actions.append(f"SCENARIO:{scenario_map[intent]}")
            if snap.system_mode in ("EMERGENCY", "AUTONOMOUS"):
                cmd = self.airgap.validate_and_execute("seal_compartment", "AI")
                actions.append("AIRGAP:seal_compartment")
                self.log_event("emergency", self.world.get_threat_summary(), "critical")
            spoken = ("Emergency protocol engaged. " + self.world.get_threat_summary().replace("\n", " ")
                      + " I am stabilising the pod now.")
            return spoken, actions

        # ---- MEDICAL / INJURY ----
        if intent in (I.MEDICAL_EMERGENCY, I.USER_INJURY, I.USE_MEDKIT):
            diag = self.diagnose_injury(raw_text)
            actions.append(f"INJURY:{diag['injury_type']}")
            actions.append(f"TRIAGE:{diag['triage']}")
            steps = " ".join(f"{i+1}) {s}." for i, s in enumerate(diag["treatment_steps"][:3]))
            spoken = (f"Injury assessed as {diag['injury_type'].replace('_',' ').lower()}, "
                      f"triage {diag['triage']}. {steps} "
                      f"{self.medical.get_medkit_status()}")
            return spoken, actions

        # ---- PANIC ----
        if intent == I.USER_PANIC:
            self.panic_score = max(self.panic_score, 0.7)
            actions.append("CALMING_PROTOCOL")
            self.log_event("wellbeing", "Calming protocol initiated (panic detected)", "warning")
            spoken = self.convo.respond_emotional("scared")
            return spoken, actions

        # ---- RESCUE / DISTRESS ----
        if intent in (I.RESCUE_REQUEST, I.DISTRESS_GENERAL):
            r = self.trigger_rescue(priority="MAYDAY" if ir.is_emergency else "URGENT")
            actions += ["SATELLITE:connect", "BEACON:activate", "DISTRESS:broadcast"]
            spoken = ("Mayday. " + r["satellite"] + " " + r["beacon"]
                      + " Distress signal is now broadcasting with your location and status.")
            return spoken, actions

        # ---- RESOURCES ----
        if intent in (I.INVENTORY_CHECK, I.RESOURCE_REQUEST, I.CONSUME_FOOD, I.CONSUME_WATER):
            plan = self.ration_plan()
            res = self.world.resources
            spoken = (f"Inventory: {res.food_rations} ration packs, "
                      f"{round(res.water_liters)} litres water, {self.medical.medkits_available} medkits. "
                      f"At the current adaptive plan that is about {plan['days_sustainable']} days sustainable.")
            actions.append("RATION_PLAN")
            return spoken, actions

        # ---- STATUS ----
        if intent == I.STATUS_QUERY:
            snap = self.assess()
            spoken = (f"System mode {snap.system_mode}. Danger score "
                      f"{snap.overall_danger_score:.2f}. "
                      + (self.world.get_threat_summary().replace("\n", " ")
                         if snap.active_threats else "All systems nominal."))
            return spoken, ["STATUS"]

        if intent == I.LOCATION_QUERY:
            return f"Current position: {POD_LOCATION}.", ["LOCATION"]

        # ---- WELLBEING ----
        if intent == I.PLAY_GAME:
            g = self.start_game()
            return f"Let's play. {g['question']}", ["GAME:start"]

        if intent in (I.MORALE_REQUEST, I.COMPANIONSHIP):
            if "story" in raw_text.lower():
                return self.convo.tell_story(), ["COMPANIONSHIP:story"]
            return self.convo.respond_emotional("lonely"), ["COMPANIONSHIP"]

        if intent == I.USER_FATIGUE:
            return ("You sound exhausted. All safety systems are active and I am watching every "
                    "sensor. It is safe to rest — I will wake you if anything changes."), ["SUGGEST_REST"]

        if intent == I.SYSTEM_GREETING:
            return f"I'm here, {USER_NAME}. All systems nominal. How can I help?", ["GREETING"]

        if intent == I.CANCEL_OVERRIDE:
            self.autonomy.release_lock()
            self.airgap.release_lockdown()
            self.disarm_zero_interaction()
            return "Overrides released. Human control restored.", ["RELEASE_OVERRIDE"]

        # ---- FALLBACK: real LLM → honest answer (weather handled above) ----
        if GEMINI_ENABLED:
            snap = self.assess()
            situation = (f"mode {snap.system_mode}, danger {snap.overall_danger_score}"
                         + (", " + self.world.get_threat_summary().replace("\n", "; ")
                            if snap.active_threats else ", no active threats"))
            ans = query_gemini(raw_text, situation)
            if ans:
                return ans, ["LLM:gemini"]
        # No LLM key and not a survival topic — be honest, don't fake it
        return ("I'm a survival-focused assistant: I handle emergencies, health, resources, "
                "rescue, weather, and can play games or chat. I don't have general knowledge "
                "unless a Gemini AI key is connected (set GEMINI_API_KEY). What do you need?"), ["FALLBACK"]

    # ── feature helpers (also exposed as their own endpoints) ────────────────
    def set_vitals(self, **kwargs) -> Dict[str, Any]:
        alerts = self.vitals.record(USER_ID, **kwargs)
        self.humans.update_vitals(USER_ID, **{
            k: v for k, v in {
                "heart_rate": kwargs.get("heart_rate"),
                "blood_oxygen": kwargs.get("spo2"),
                "body_temperature": kwargs.get("body_temp_c"),
                "blood_pressure_systolic": kwargs.get("systolic_bp"),
            }.items() if v is not None
        })
        for a in alerts:
            self.log_event("vitals", a.message,
                           "critical" if a.severity == "CRITICAL" else "warning")
        hs = self.humans.get_state(USER_ID)
        return {
            "alerts": [{"parameter": a.parameter, "severity": a.severity,
                        "message": a.message} for a in alerts],
            "conscious": hs.is_conscious if hs else True,
            "status": self.vitals.get_status(USER_ID),
        }

    SCENARIOS = {
        "fire":        {"fire_detected": True, "temperature_c": 54, "oxygen_percent": 17},
        "hypoxia":     {"oxygen_percent": 13.5},
        "radiation":   {"radiation_msv": 180.0},
        "pressure":    {"pressure_hpa": 2600.0, "hull_integrity": 62},
        "flood":       {"water_breach": True, "hull_integrity": 55},
        "hyperthermia":{"temperature_c": 58.0},
        "hypothermia": {"temperature_c": -6.0},
        "reset":       {"fire_detected": False, "water_breach": False, "oxygen_percent": 21.0,
                        "temperature_c": 22.0, "radiation_msv": 0.05, "pressure_hpa": 1013.0,
                        "hull_integrity": 100.0},
    }

    def apply_scenario(self, name: str) -> Dict[str, Any]:
        params = self.SCENARIOS.get(name)
        if not params:
            return {"error": f"unknown scenario '{name}'"}
        self.world.update_environment(**params)
        if name == "reset":
            # full clean restore so the demo is repeatable
            self.disarm_zero_interaction()
            self.autonomy.release_lock()
            self.airgap.release_lockdown()
            self.panic_score = 0.0
            self.vitals.record(USER_ID, heart_rate=72, spo2=98, body_temp_c=37.0,
                               respiratory_rate=16, systolic_bp=120, diastolic_bp=80)
            self.humans.update_vitals(USER_ID, heart_rate=72, blood_oxygen=98,
                                      body_temperature=37.0, blood_pressure_systolic=120)
            self.event_log.clear()
        snap = self.assess()
        self.log_event("scenario", f"Scenario '{name}' applied → {snap.system_mode}",
                       "critical" if snap.system_mode == "AUTONOMOUS" else "warning")
        return {"applied": name, "mode": snap.system_mode,
                "danger_score": snap.overall_danger_score}

    def diagnose_injury(self, description: str) -> Dict[str, Any]:
        vr = self.vitals.get_reading(USER_ID)
        diag = self.injury.diagnose(description,
                                    heart_rate=vr.heart_rate if vr else 75,
                                    spo2=vr.spo2 if vr else 98)
        plan = self.medical.create_treatment(USER_ID, diag.injury_type.name, diag.severity)
        self.log_event("medical",
                       f"{diag.injury_type.name} ({diag.triage.name}) — {plan.medkits_used} medkit(s) used",
                       "critical" if diag.triage.name == "RED" else "warning")
        return {
            "injury_type": diag.injury_type.name,
            "severity": diag.severity,
            "triage": diag.triage.name,
            "triage_desc": diag.triage.value,
            "bleeding_rate": diag.bleeding_rate,
            "immobilize": diag.immobilize,
            "treatment_steps": diag.treatment_steps,
            "medkits_used": plan.medkits_used,
            "medkits_remaining": self.medical.medkits_available,
        }

    def ration_plan(self) -> Dict[str, Any]:
        res = self.world.resources
        plan = self.ration_planner_call(res)
        return plan

    def ration_planner_call(self, res) -> Dict[str, Any]:
        planner = RationPlanner()
        activity = "resting" if res.food_rations < 15 else "light"
        plan = planner.plan(
            food_items_count=res.food_rations,
            food_total_calories=res.food_rations * 500,
            water_liters=res.water_liters,
            user_count=1, activity_level=activity, target_days=30,
        )
        return {"days_sustainable": round(plan.days_sustainable, 1),
                "activity_level": activity}

    def start_game(self, game_type: Optional[str] = None) -> Dict[str, Any]:
        if game_type == "trivia":
            self.game_session = self.games.start_trivia()
        elif game_type == "math":
            self.game_session = self.games.start_math()
        elif game_type == "word":
            self.game_session = self.games.start_word_puzzle()
        else:
            self.game_session = self.games.get_random_game()
        g = self.game_session
        return {"game_type": g.game_type, "question": g.question,
                "hint": g.hint, "difficulty": g.difficulty,
                "stats": self.games.get_stats()}

    def answer_game(self, answer: str) -> Dict[str, Any]:
        if not self.game_session:
            return {"error": "no active game"}
        correct, msg = self.games.check_answer(self.game_session, answer)
        return {"correct": correct, "message": msg, "stats": self.games.get_stats()}

    def trigger_rescue(self, priority: str = "URGENT") -> Dict[str, Any]:
        snap = self.assess()
        hs = self.humans.get_state(USER_ID)
        health = self.humans.get_summary(USER_ID).replace("\n", "; ")
        env = self.world.get_threat_summary().replace("\n", "; ")
        sat = self.satellite.connect()
        tx = self.satellite.transmit_data(POD_LOCATION, health, env,
                                          is_autonomous=not (hs.is_conscious if hs else True))
        be = self.beacon.activate("HIGH")
        self.beacon.enable_frequency_cycling()
        self.distress.initiate_distress(priority, POD_LOCATION, health, env,
                                        user_conscious=hs.is_conscious if hs else True,
                                        autonomy_level=self.autonomy.current_level.name)
        broadcast = self.distress.broadcast()
        self.log_event("rescue", f"{priority} distress broadcasting via {self.satellite.state.satellite_name}",
                       "critical")

        # REAL push notification to any subscribed phone (internet relay, not RF)
        conscious = hs.is_conscious if hs else True
        send_ntfy(
            title=f"AUREXIS {priority}"
                  + ("" if conscious else " — OCCUPANT UNRESPONSIVE"),
            message=(f"{priority} distress from {POD_LOCATION}\n"
                     f"Threats: {env or 'nominal'}\n"
                     f"Occupant: {'responsive' if conscious else 'UNRESPONSIVE'}\n"
                     f"Health: {health}"),
            priority="max" if priority == "MAYDAY" else "high",
        )
        self.log_event("rescue",
                       f"Phone alert pushed → ntfy.sh/{NTFY_TOPIC}", "critical")
        return {"satellite": sat, "transmit": tx, "beacon": be, "broadcast": broadcast,
                "phone_alert": f"ntfy.sh/{NTFY_TOPIC}"}

    # ── Zero-Interaction Protocol (the headline autonomous feature) ──────────
    def arm_zero_interaction(self) -> Dict[str, Any]:
        self.zero_interaction_armed = True
        self._zi_arm_time = time.time()
        self._zi_last_level = SilenceLevel.NONE
        self.silence.set_emergency_mode(True)
        self.log_event("autonomy", "Zero-Interaction watch ARMED — occupant unresponsive", "warning")
        return {"armed": True, "speedup": ZERO_INTERACTION_SPEEDUP}

    def disarm_zero_interaction(self):
        self.zero_interaction_armed = False
        self.silence.record_speech()
        self.silence.set_emergency_mode(False)
        self._zi_last_level = SilenceLevel.NONE

    def tick_zero_interaction(self) -> List[Dict[str, Any]]:
        """Advance the (accelerated) silence clock and fire autonomous actions."""
        if not self.zero_interaction_armed:
            return []
        events = []
        elapsed = (time.time() - self._zi_arm_time) * ZERO_INTERACTION_SPEEDUP
        self.silence.simulate_silence(elapsed)
        state = self.silence.check()

        if state.level != self._zi_last_level and state.level != SilenceLevel.NONE:
            self._zi_last_level = state.level
            events.append(self.log_event("autonomy", state.message or state.level.name,
                                         "critical" if state.trigger_distress else "warning"))

        # On wellness-check level, drop consciousness (occupant not responding)
        if state.level.value >= SilenceLevel.WELLNESS_CHECK.value:
            self.humans.update_vitals(USER_ID, blood_oxygen=84, heart_rate=48)

        if state.trigger_autonomous:
            self.autonomy.engage_lock()
            self.airgap.engage_lockdown()
            events.append(self.log_event("autonomy",
                "AI assuming autonomous control — occupant incapacitated", "critical"))

        if state.trigger_distress:
            r = self.trigger_rescue(priority="MAYDAY")
            events.append(self.log_event("autonomy",
                "ZERO-INTERACTION COMPLETE: autonomous MAYDAY broadcast with no human input",
                "critical"))
            # one full cycle is enough for the demo; hold at full-autonomous
            self.zero_interaction_armed = False
        return events


# ── FastAPI app ──────────────────────────────────────────────────────────────
app = FastAPI(title="AUREXIS", version="4.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"],
                   allow_headers=["*"])
system = AurexisSystem()


class InteractIn(BaseModel):
    text: str
    source: str = "voice"

class VitalsIn(BaseModel):
    heart_rate: Optional[float] = None
    spo2: Optional[float] = None
    body_temp_c: Optional[float] = None
    respiratory_rate: Optional[float] = None
    systolic_bp: Optional[float] = None
    diastolic_bp: Optional[float] = None

class ScenarioIn(BaseModel):
    name: str

class InjuryIn(BaseModel):
    description: str

class GameStartIn(BaseModel):
    game_type: Optional[str] = None

class GameAnswerIn(BaseModel):
    answer: str

class RescueIn(BaseModel):
    priority: str = "URGENT"


@app.get("/api/state")
def get_state():
    return system.snapshot()

@app.post("/api/interact")
def post_interact(body: InteractIn):
    return system.interact(body.text, body.source)

@app.post("/api/vitals")
def post_vitals(body: VitalsIn):
    return system.set_vitals(**{k: v for k, v in body.dict().items() if v is not None})

@app.post("/api/scenario")
def post_scenario(body: ScenarioIn):
    return system.apply_scenario(body.name)

@app.post("/api/emergency/injury")
def post_injury(body: InjuryIn):
    return system.diagnose_injury(body.description)

@app.post("/api/game/start")
def post_game_start(body: GameStartIn):
    return system.start_game(body.game_type)

@app.post("/api/game/answer")
def post_game_answer(body: GameAnswerIn):
    return system.answer_game(body.answer)

@app.post("/api/rescue")
def post_rescue(body: RescueIn):
    return system.trigger_rescue(body.priority)

@app.post("/api/zero-interaction/arm")
def post_zi_arm():
    return system.arm_zero_interaction()

@app.post("/api/zero-interaction/disarm")
def post_zi_disarm():
    system.disarm_zero_interaction()
    return {"armed": False}

@app.post("/api/notify/test")
def post_notify_test():
    """Send a real test push to the configured ntfy topic (verify your phone)."""
    if not NTFY_ENABLED or not NTFY_TOPIC:
        return {"sent": False, "reason": "ntfy disabled or no topic set"}
    send_ntfy(title="AUREXIS test alert",
              message=f"Test alert from {POD_LOCATION}. If you see this on your "
                      f"phone, emergency contact is working.",
              priority="default", tags="white_check_mark")
    system.log_event("rescue", f"Test alert pushed → ntfy.sh/{NTFY_TOPIC}", "info")
    return {"sent": True, "topic": NTFY_TOPIC, "server": NTFY_SERVER}

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "aurexis", "version": app.version}


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            system.tick_zero_interaction()
            await ws.send_text(json.dumps(system.snapshot()))
            await asyncio.sleep(1.0)
    except WebSocketDisconnect:
        return
    except Exception:
        return


# ── static frontend (mounted last so /api/* wins) ───────────────────────────
@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))

if os.path.isdir(STATIC_DIR):
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", "8000"))
    print(f"\n  AUREXIS server → http://localhost:{port}\n")
    uvicorn.run(app, host="0.0.0.0", port=port)
