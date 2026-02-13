"""
================================================================================
AUREXIS VOICE MODULE — Silence Monitor
================================================================================
Tracks prolonged silence and triggers escalating responses:

  Level 1 (30s):  "Are you still with me?"
  Level 2 (60s):  "I am running a wellness check."
  Level 3 (120s): "No response detected. Switching to autonomous mode."
  Level 4 (300s): "Broadcasting distress signal. AI has full control."

In emergencies, silence escalation is FASTER (halved thresholds).
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import Optional, List
from enum import Enum, auto


class SilenceLevel(Enum):
    NONE = 0
    GENTLE_CHECK = 1       # "Are you there?"
    WELLNESS_CHECK = 2     # Active health scan
    AUTONOMOUS_MODE = 3    # AI takes limited control
    FULL_AUTONOMOUS = 4    # AI takes full control + distress signal


@dataclass
class SilenceState:
    """Current silence monitoring state."""
    level: SilenceLevel
    duration_seconds: float
    message: str
    trigger_autonomous: bool = False
    trigger_distress: bool = False
    timestamp: float = field(default_factory=time.time)


class SilenceMonitor:
    """
    Monitors user silence and triggers escalating autonomy levels.
    Integrates with the autonomy engine and rescue module.
    """

    # Normal mode thresholds (seconds)
    THRESHOLDS_NORMAL = {
        SilenceLevel.GENTLE_CHECK: 30.0,
        SilenceLevel.WELLNESS_CHECK: 60.0,
        SilenceLevel.AUTONOMOUS_MODE: 120.0,
        SilenceLevel.FULL_AUTONOMOUS: 300.0,
    }

    # Emergency mode thresholds (halved)
    THRESHOLDS_EMERGENCY = {
        SilenceLevel.GENTLE_CHECK: 15.0,
        SilenceLevel.WELLNESS_CHECK: 30.0,
        SilenceLevel.AUTONOMOUS_MODE: 60.0,
        SilenceLevel.FULL_AUTONOMOUS: 120.0,
    }

    MESSAGES = {
        SilenceLevel.NONE: "",
        SilenceLevel.GENTLE_CHECK: "Are you still with me, Commander?",
        SilenceLevel.WELLNESS_CHECK: "No response detected. Running wellness check. Scanning vitals...",
        SilenceLevel.AUTONOMOUS_MODE: "Extended silence. I am assuming limited autonomous control for your safety.",
        SilenceLevel.FULL_AUTONOMOUS: "CRITICAL: Prolonged non-response. Activating full autonomous mode. Broadcasting distress signal.",
    }

    def __init__(self):
        self.last_speech_time: float = time.time()
        self.current_level: SilenceLevel = SilenceLevel.NONE
        self.is_emergency_mode: bool = False
        self.history: List[SilenceState] = []
        self._autonomous_triggered = False
        self._distress_triggered = False

    def record_speech(self):
        """Reset silence timer — user spoke."""
        self.last_speech_time = time.time()
        self.current_level = SilenceLevel.NONE
        self._autonomous_triggered = False
        self._distress_triggered = False

    def set_emergency_mode(self, active: bool):
        """Switch to faster escalation thresholds."""
        self.is_emergency_mode = active

    def check(self) -> SilenceState:
        """
        Check current silence state.
        Returns the appropriate escalation state.
        """
        elapsed = time.time() - self.last_speech_time
        thresholds = self.THRESHOLDS_EMERGENCY if self.is_emergency_mode else self.THRESHOLDS_NORMAL

        # Determine level based on elapsed time
        new_level = SilenceLevel.NONE
        for level in reversed(list(SilenceLevel)):
            if level == SilenceLevel.NONE:
                continue
            if elapsed >= thresholds.get(level, float('inf')):
                new_level = level
                break

        # Only emit state changes (not repeated same-level)
        level_changed = new_level != self.current_level
        self.current_level = new_level

        trigger_auto = new_level.value >= SilenceLevel.AUTONOMOUS_MODE.value
        trigger_distress = new_level.value >= SilenceLevel.FULL_AUTONOMOUS.value

        state = SilenceState(
            level=new_level,
            duration_seconds=round(elapsed, 1),
            message=self.MESSAGES[new_level] if level_changed else "",
            trigger_autonomous=trigger_auto and not self._autonomous_triggered,
            trigger_distress=trigger_distress and not self._distress_triggered,
        )

        # Mark triggers as fired (one-shot)
        if trigger_auto:
            self._autonomous_triggered = True
        if trigger_distress:
            self._distress_triggered = True

        if level_changed and new_level != SilenceLevel.NONE:
            self.history.append(state)

        return state

    def simulate_silence(self, seconds: float):
        """For testing — shift the last_speech_time backwards."""
        self.last_speech_time = time.time() - seconds

    def get_silence_duration(self) -> float:
        """Return seconds of silence."""
        return time.time() - self.last_speech_time
