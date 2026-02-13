"""
================================================================================
AUREXIS CORE — Human State Model
================================================================================
Models the physical and psychological state of each human in the pod:
  - Fear level (0.0 calm → 1.0 extreme terror)
  - Injury severity (0.0 none → 1.0 critical)
  - Fatigue level (0.0 rested → 1.0 exhausted)
  - Consciousness (True/False with confidence)
  - Cognitive load (0.0 clear → 1.0 overwhelmed)

Drives adaptive AI behavior:
  - High fear → calmer voice, fewer alarms
  - High fatigue → suggest rest, reduce stimulation
  - Unconscious → full autonomous mode
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class HumanState:
    """Complete human state snapshot."""
    user_id: str
    name: str

    # Physical
    heart_rate: float = 75.0
    blood_oxygen: float = 98.0
    body_temperature: float = 37.0
    blood_pressure_systolic: float = 120.0
    blood_pressure_diastolic: float = 80.0

    # Derived states (0.0 to 1.0)
    fear_level: float = 0.0
    injury_severity: float = 0.0
    fatigue_level: float = 0.0
    cognitive_load: float = 0.0
    stress_level: float = 0.0

    # Consciousness
    is_conscious: bool = True
    consciousness_confidence: float = 1.0  # How sure we are

    # Time tracking
    hours_since_last_sleep: float = 0.0
    hours_since_last_meal: float = 0.0
    hours_since_last_water: float = 0.0

    timestamp: float = field(default_factory=time.time)


class HumanStateModel:
    """
    Tracks and infers human states for all pod occupants.
    """

    def __init__(self):
        self.users: dict = {}  # user_id -> HumanState
        self.history: dict = {}  # user_id -> List[HumanState]

    def register_user(self, user_id: str, name: str) -> HumanState:
        """Register a new user to track."""
        state = HumanState(user_id=user_id, name=name)
        self.users[user_id] = state
        self.history[user_id] = [state]
        return state

    def update_vitals(self, user_id: str, **kwargs) -> Optional[HumanState]:
        """Update raw vital signs for a user."""
        state = self.users.get(user_id)
        if not state:
            return None

        for key, value in kwargs.items():
            if hasattr(state, key):
                setattr(state, key, value)

        # Recalculate derived states
        self._infer_states(state)
        state.timestamp = time.time()

        # Archive
        self.history.setdefault(user_id, []).append(
            HumanState(**vars(state))
        )
        return state

    def _infer_states(self, state: HumanState):
        """Infer psychological states from vital signs."""

        # FEAR LEVEL — from heart rate and stress
        if state.heart_rate > 150:
            state.fear_level = min(1.0, 0.7 + (state.heart_rate - 150) / 100)
        elif state.heart_rate > 110:
            state.fear_level = 0.3 + (state.heart_rate - 110) / 133
        else:
            state.fear_level = max(0.0, (state.heart_rate - 60) / 200)

        # STRESS LEVEL — from heart rate + blood pressure
        hr_stress = (state.heart_rate - 60) / 100
        bp_stress = (state.blood_pressure_systolic - 100) / 80
        state.stress_level = round(min(1.0, max(0.0, (hr_stress + bp_stress) / 2)), 3)

        # FATIGUE — from hours awake
        if state.hours_since_last_sleep > 24:
            state.fatigue_level = min(1.0, 0.7 + (state.hours_since_last_sleep - 24) / 48)
        elif state.hours_since_last_sleep > 16:
            state.fatigue_level = 0.3 + (state.hours_since_last_sleep - 16) / 26
        else:
            state.fatigue_level = state.hours_since_last_sleep / 53

        # COGNITIVE LOAD — from stress + fatigue
        state.cognitive_load = round(min(1.0, (state.stress_level + state.fatigue_level) / 1.5), 3)

        # CONSCIOUSNESS — from blood oxygen, heart rate
        if state.blood_oxygen < 85:
            state.is_conscious = False
            state.consciousness_confidence = 0.9
        elif state.heart_rate < 40 or state.heart_rate > 200:
            state.is_conscious = False
            state.consciousness_confidence = 0.7
        elif state.blood_oxygen < 90:
            state.consciousness_confidence = 0.6
        else:
            state.is_conscious = True
            state.consciousness_confidence = 0.95

    def get_state(self, user_id: str) -> Optional[HumanState]:
        """Get the current state of a user."""
        return self.users.get(user_id)

    def get_all_states(self) -> List[HumanState]:
        """Get states of all users."""
        return list(self.users.values())

    def is_anyone_unconscious(self) -> bool:
        """Check if any user has lost consciousness."""
        return any(not s.is_conscious for s in self.users.values())

    def get_most_critical_user(self) -> Optional[HumanState]:
        """Return the user in the most critical state."""
        if not self.users:
            return None
        return max(self.users.values(),
                   key=lambda s: s.injury_severity + s.fear_level + s.fatigue_level)

    def get_ai_behavior_modifiers(self, user_id: str) -> dict:
        """
        Return AI behavior modifiers based on user state.
        These modify how the AI communicates and operates.
        """
        state = self.users.get(user_id)
        if not state:
            return {}

        return {
            "voice_speed": "slow" if state.fear_level > 0.5 else "normal",
            "alarm_volume": "reduced" if state.fear_level > 0.6 else "normal",
            "information_detail": "minimal" if state.cognitive_load > 0.7 else "full",
            "suggest_rest": state.fatigue_level > 0.6,
            "suggest_food": state.hours_since_last_meal > 8,
            "suggest_water": state.hours_since_last_water > 4,
            "suppress_non_critical": state.fear_level > 0.7 or state.stress_level > 0.8,
            "calming_mode": state.fear_level > 0.5,
        }

    def get_summary(self, user_id: str) -> str:
        """Human-readable state summary."""
        state = self.users.get(user_id)
        if not state:
            return "User not found."

        lines = [
            f"User: {state.name}",
            f"  Heart Rate: {state.heart_rate:.0f} BPM | SpO2: {state.blood_oxygen:.0f}%",
            f"  Fear: {state.fear_level:.0%} | Stress: {state.stress_level:.0%} | Fatigue: {state.fatigue_level:.0%}",
            f"  Conscious: {'Yes' if state.is_conscious else 'NO'} (confidence: {state.consciousness_confidence:.0%})",
            f"  Last sleep: {state.hours_since_last_sleep:.1f}h ago | Last meal: {state.hours_since_last_meal:.1f}h ago",
        ]
        if state.injury_severity > 0:
            lines.append(f"  ⚠ Injury severity: {state.injury_severity:.0%}")

        return "\n".join(lines)
