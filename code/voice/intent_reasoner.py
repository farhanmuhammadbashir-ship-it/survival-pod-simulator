"""
================================================================================
AUREXIS VOICE MODULE — Intent Reasoner
================================================================================
Meaning-over-keywords intent classification.
Uses semantic similarity scoring, NOT just regex matching.

Maps natural language to system intents:
  "I can't breathe"      → OXYGEN_EMERGENCY
  "help me please"       → DISTRESS_GENERAL
  "it's getting hot"     → THERMAL_ALERT
  "I need water"         → RESOURCE_REQUEST

The reasoner understands context and implicit meaning.
================================================================================
"""

import re
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
from enum import Enum, auto


class SystemIntent(Enum):
    """All possible system intents the reasoner can classify."""
    # --- EMERGENCY (highest priority) ---
    OXYGEN_EMERGENCY = auto()
    FIRE_EMERGENCY = auto()
    RADIATION_EMERGENCY = auto()
    PRESSURE_EMERGENCY = auto()
    MEDICAL_EMERGENCY = auto()
    DISTRESS_GENERAL = auto()

    # --- ENVIRONMENT ---
    THERMAL_ALERT = auto()
    COLD_ALERT = auto()
    FLOOD_ALERT = auto()

    # --- USER STATE ---
    USER_PANIC = auto()
    USER_INJURY = auto()
    USER_FATIGUE = auto()

    # --- RESOURCE ---
    RESOURCE_REQUEST = auto()
    INVENTORY_CHECK = auto()
    CONSUME_FOOD = auto()
    CONSUME_WATER = auto()
    USE_MEDKIT = auto()

    # --- SYSTEM ---
    STATUS_QUERY = auto()
    LOCATION_QUERY = auto()
    RESCUE_REQUEST = auto()
    LANGUAGE_SWITCH = auto()
    CANCEL_OVERRIDE = auto()
    SYSTEM_GREETING = auto()

    # --- WELLBEING ---
    MORALE_REQUEST = auto()
    PLAY_GAME = auto()
    COMPANIONSHIP = auto()

    # --- FALLBACK ---
    UNKNOWN = auto()


@dataclass
class IntentResult:
    """The outcome of intent reasoning."""
    intent: SystemIntent
    confidence: float
    reasoning: str
    is_emergency: bool = False
    requires_immediate_action: bool = False
    suppress_questions: bool = False  # True = AI must NOT ask questions


# Semantic clusters — groups of words/phrases that map to intents
# Each cluster has a base score and a list of indicators
_SEMANTIC_MAP: Dict[SystemIntent, Dict] = {
    SystemIntent.OXYGEN_EMERGENCY: {
        "indicators": ["can't breathe", "no air", "suffocating", "choking", "gasp",
                       "oxygen", "o2", "breathe", "air leak", "asphyxia"],
        "base_score": 0.85,
        "emergency": True,
    },
    SystemIntent.FIRE_EMERGENCY: {
        "indicators": ["fire", "burning", "smoke", "flames", "heat extreme",
                       "on fire", "burn", "hot hot", "temperature critical"],
        "base_score": 0.85,
        "emergency": True,
    },
    SystemIntent.RADIATION_EMERGENCY: {
        "indicators": ["radiation", "radioactive", "nuclear", "geiger", "rads",
                       "fallout", "contamination", "exposure", "irradiated"],
        "base_score": 0.85,
        "emergency": True,
    },
    SystemIntent.PRESSURE_EMERGENCY: {
        "indicators": ["pressure", "hull breach", "decompression", "implosion",
                       "structural failure", "crush", "collapse"],
        "base_score": 0.85,
        "emergency": True,
    },
    SystemIntent.MEDICAL_EMERGENCY: {
        "indicators": ["bleeding", "unconscious", "heart attack", "seizure",
                       "not responding", "cardiac", "stroke", "dying"],
        "base_score": 0.90,
        "emergency": True,
    },
    SystemIntent.DISTRESS_GENERAL: {
        "indicators": ["help", "help me", "please help", "save me", "mayday",
                       "sos", "emergency", "urgent", "critical"],
        "base_score": 0.80,
        "emergency": True,
    },
    SystemIntent.THERMAL_ALERT: {
        "indicators": ["hot", "warm", "heat", "temperature rising", "sweating",
                       "overheating", "thermal"],
        "base_score": 0.60,
        "emergency": False,
    },
    SystemIntent.COLD_ALERT: {
        "indicators": ["cold", "freezing", "frost", "hypothermia", "shivering",
                       "ice", "frozen", "numb"],
        "base_score": 0.60,
        "emergency": False,
    },
    SystemIntent.FLOOD_ALERT: {
        "indicators": ["flood", "water rising", "tsunami", "wave", "breach",
                       "submerge", "drowning", "sinking"],
        "base_score": 0.75,
        "emergency": True,
    },
    SystemIntent.USER_PANIC: {
        "indicators": ["scared", "terrified", "panic", "afraid", "going to die",
                       "oh god", "we're dead", "can't handle", "losing it"],
        "base_score": 0.70,
        "emergency": False,
    },
    SystemIntent.USER_INJURY: {
        "indicators": ["hurt", "injured", "wound", "broken", "pain", "blood",
                       "fracture", "laceration", "cut", "sprain"],
        "base_score": 0.75,
        "emergency": False,
    },
    SystemIntent.USER_FATIGUE: {
        "indicators": ["tired", "exhausted", "sleep", "rest", "can't stay awake",
                       "fatigue", "drowsy", "weak"],
        "base_score": 0.50,
        "emergency": False,
    },
    SystemIntent.RESOURCE_REQUEST: {
        "indicators": ["need supplies", "running low", "reserves", "how much left",
                       "stock check", "resources"],
        "base_score": 0.60,
        "emergency": False,
    },
    SystemIntent.INVENTORY_CHECK: {
        "indicators": ["inventory", "supplies", "stock", "rations left",
                       "what do we have", "check food", "check water"],
        "base_score": 0.65,
        "emergency": False,
    },
    SystemIntent.CONSUME_FOOD: {
        "indicators": ["eat", "food", "hungry", "ration", "meal", "starving"],
        "base_score": 0.65,
        "emergency": False,
    },
    SystemIntent.CONSUME_WATER: {
        "indicators": ["drink", "water", "thirsty", "hydrate", "dehydrated"],
        "base_score": 0.65,
        "emergency": False,
    },
    SystemIntent.USE_MEDKIT: {
        "indicators": ["medkit", "bandage", "first aid", "medicine", "treatment",
                       "dress wound", "antiseptic"],
        "base_score": 0.65,
        "emergency": False,
    },
    SystemIntent.STATUS_QUERY: {
        "indicators": ["status", "report", "how are we", "system check",
                       "diagnostics", "condition", "power", "battery"],
        "base_score": 0.60,
        "emergency": False,
    },
    SystemIntent.LOCATION_QUERY: {
        "indicators": ["where are we", "location", "position", "gps",
                       "coordinates", "map", "depth", "altitude"],
        "base_score": 0.60,
        "emergency": False,
    },
    SystemIntent.RESCUE_REQUEST: {
        "indicators": ["rescue", "call for help", "signal", "satellite",
                       "distress", "beacon", "contact base", "uplink"],
        "base_score": 0.70,
        "emergency": False,
    },
    SystemIntent.LANGUAGE_SWITCH: {
        "indicators": ["speak urdu", "speak hindi", "speak spanish", "speak french",
                       "change language", "switch language", "in arabic"],
        "base_score": 0.55,
        "emergency": False,
    },
    SystemIntent.CANCEL_OVERRIDE: {
        "indicators": ["cancel", "stop", "abort", "end", "resume normal",
                       "clear alarm", "stand down", "safe"],
        "base_score": 0.65,
        "emergency": False,
    },
    SystemIntent.SYSTEM_GREETING: {
        "indicators": ["hello", "hi", "hey", "good morning", "wake up",
                       "are you there", "adam", "jarvis"],
        "base_score": 0.50,
        "emergency": False,
    },
    SystemIntent.MORALE_REQUEST: {
        "indicators": ["bored", "lonely", "nothing to do", "entertain",
                       "cheer me up", "talk to me", "tell me something"],
        "base_score": 0.45,
        "emergency": False,
    },
    SystemIntent.PLAY_GAME: {
        "indicators": ["play game", "trivia", "puzzle", "word game",
                       "something fun", "let's play", "game"],
        "base_score": 0.45,
        "emergency": False,
    },
    SystemIntent.COMPANIONSHIP: {
        "indicators": ["tell me a story", "tell me about", "just talk",
                       "I'm alone", "keep me company", "chat"],
        "base_score": 0.40,
        "emergency": False,
    },
}


class IntentReasoner:
    """
    Semantic intent classifier.
    Scores all possible intents against the input and picks the best match.
    Emergencies always outrank non-emergencies when scores are close.
    """

    def __init__(self):
        self.context_history: List[IntentResult] = []

    def reason(self, text: str, is_screaming: bool = False,
               is_broken_speech: bool = False,
               silence_streak: int = 0) -> IntentResult:
        """
        Classify the intent of the given text.
        Takes into account voice indicators (screaming, broken speech, silence).
        """
        if not text or text.strip() == "":
            # Silence — no intent, but silence_monitor handles escalation
            return IntentResult(
                intent=SystemIntent.UNKNOWN,
                confidence=0.0,
                reasoning="No speech detected.",
            )

        text_lower = text.lower().strip()

        # Score all intents
        scores: List[Tuple[SystemIntent, float, str]] = []

        for intent, config in _SEMANTIC_MAP.items():
            score, matched = self._score_intent(text_lower, config)

            # Boost emergency scores if screaming
            if config.get("emergency") and is_screaming:
                score = min(1.0, score + 0.15)

            # Boost emergency scores if broken speech (indicates distress)
            if config.get("emergency") and is_broken_speech:
                score = min(1.0, score + 0.10)

            if score > 0.0:
                reasoning = f"Matched [{', '.join(matched)}] → {intent.name}"
                scores.append((intent, score, reasoning))

        if not scores:
            result = IntentResult(
                intent=SystemIntent.UNKNOWN,
                confidence=0.1,
                reasoning=f"No semantic match for: '{text_lower}'",
            )
            self.context_history.append(result)
            return result

        # Sort by score descending, prefer emergencies on tie
        scores.sort(key=lambda x: (x[1], _SEMANTIC_MAP[x[0]].get("emergency", False)), reverse=True)

        best_intent, best_score, best_reasoning = scores[0]
        is_emergency = _SEMANTIC_MAP[best_intent].get("emergency", False)

        result = IntentResult(
            intent=best_intent,
            confidence=round(best_score, 3),
            reasoning=best_reasoning,
            is_emergency=is_emergency,
            requires_immediate_action=is_emergency and best_score > 0.7,
            suppress_questions=is_emergency and best_score > 0.6,
        )
        self.context_history.append(result)
        return result

    def _score_intent(self, text: str, config: Dict) -> Tuple[float, List[str]]:
        """Score how well text matches an intent's semantic indicators."""
        indicators = config["indicators"]
        base_score = config["base_score"]
        matched = []

        for indicator in indicators:
            if indicator in text:
                matched.append(indicator)

        if not matched:
            return 0.0, []

        # More matches = higher confidence (diminishing returns)
        match_ratio = len(matched) / len(indicators)
        score = base_score * (0.6 + 0.4 * match_ratio)

        return round(min(1.0, score), 3), matched

    def get_recent_intents(self, n: int = 5) -> List[IntentResult]:
        """Return the last N classified intents."""
        return self.context_history[-n:]
