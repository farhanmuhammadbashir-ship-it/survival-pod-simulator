"""
================================================================================
AUREXIS VOICE MODULE — Panic Detection Engine
================================================================================
Detects human panic from voice characteristics:
  - Screaming (high volume, ALL CAPS simulation)
  - Rapid speech rate (words per minute spike)
  - Trembling / stuttering patterns
  - Emotional keyword triggers

When panic is detected, the system:
  1. Suppresses non-critical alarms (reduces sensory overload)
  2. Initiates calming protocol (slow, steady AI voice)
  3. Auto-escalates if panic + hazard detected simultaneously
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum, auto


class PanicLevel(Enum):
    CALM = 0
    MILD_STRESS = 1
    ELEVATED = 2
    HIGH_PANIC = 3
    CRITICAL_PANIC = 4


@dataclass
class PanicAssessment:
    """Result of panic analysis."""
    level: PanicLevel
    score: float            # 0.0 (calm) to 1.0 (max panic)
    indicators: List[str]
    recommended_action: str
    suppress_alarms: bool = False
    initiate_calming: bool = False
    timestamp: float = field(default_factory=time.time)


class PanicDetector:
    """
    Analyzes voice characteristics and text content to detect panic.
    Maintains a rolling history to detect escalation patterns.
    """

    # Emotional distress keywords
    PANIC_KEYWORDS = [
        "help", "dying", "die", "dead", "kill", "god", "please",
        "scared", "terrified", "afraid", "panic", "can't", "no",
        "stop", "hurry", "fast", "now", "emergency", "someone",
        "oh god", "we're dead", "it's over", "save me", "don't let me",
    ]

    # Calming response templates
    CALMING_RESPONSES = [
        "I am here with you. Focus on my voice. You are safe.",
        "Breathe with me. In for 4 counts... hold for 4... out for 4.",
        "I have full control of life support. You are protected.",
        "Your heart rate is elevated. I am reducing non-critical alarms.",
        "I will talk you through this. Step one: slow, deep breath.",
    ]

    def __init__(self):
        self.history: List[PanicAssessment] = []
        self._calming_index = 0

    def assess(self, text: str, is_screaming: bool = False,
               speech_rate_wpm: float = 120.0,
               volume_db: float = 60.0,
               heart_rate: float = 75.0,
               is_broken_speech: bool = False) -> PanicAssessment:
        """
        Assess panic level from multiple indicators.
        """
        score = 0.0
        indicators = []

        # 1. Screaming detection
        if is_screaming:
            score += 0.30
            indicators.append("SCREAMING_DETECTED")

        # 2. Rapid speech
        if speech_rate_wpm > 200:
            score += 0.20
            indicators.append(f"RAPID_SPEECH ({speech_rate_wpm:.0f} WPM)")
        elif speech_rate_wpm > 160:
            score += 0.10
            indicators.append(f"FAST_SPEECH ({speech_rate_wpm:.0f} WPM)")

        # 3. High volume
        if volume_db > 80:
            score += 0.15
            indicators.append(f"HIGH_VOLUME ({volume_db:.0f} dB)")

        # 4. Broken speech / stuttering
        if is_broken_speech:
            score += 0.15
            indicators.append("BROKEN_SPEECH")

        # 5. Panic keywords
        if text:
            text_lower = text.lower()
            keyword_hits = sum(1 for kw in self.PANIC_KEYWORDS if kw in text_lower)
            if keyword_hits >= 3:
                score += 0.25
                indicators.append(f"DISTRESS_KEYWORDS ({keyword_hits} hits)")
            elif keyword_hits >= 1:
                score += 0.10
                indicators.append(f"MILD_DISTRESS_KEYWORDS ({keyword_hits} hits)")

        # 6. Heart rate (biometric panic indicator)
        if heart_rate > 150:
            score += 0.25
            indicators.append(f"TACHYCARDIA ({heart_rate:.0f} BPM)")
        elif heart_rate > 120:
            score += 0.15
            indicators.append(f"ELEVATED_HEART_RATE ({heart_rate:.0f} BPM)")

        # 7. Escalation pattern — if previous assessments were also stressed
        recent_avg = self._recent_average_score(3)
        if recent_avg > 0.5:
            score += 0.10
            indicators.append("ESCALATION_PATTERN")

        # Clamp score
        score = round(min(1.0, score), 3)

        # Determine panic level
        if score >= 0.8:
            level = PanicLevel.CRITICAL_PANIC
        elif score >= 0.6:
            level = PanicLevel.HIGH_PANIC
        elif score >= 0.4:
            level = PanicLevel.ELEVATED
        elif score >= 0.2:
            level = PanicLevel.MILD_STRESS
        else:
            level = PanicLevel.CALM

        # Determine actions
        suppress = level.value >= PanicLevel.ELEVATED.value
        calming = level.value >= PanicLevel.MILD_STRESS.value

        # Pick calming response
        action = "No action required."
        if calming:
            action = self.CALMING_RESPONSES[self._calming_index % len(self.CALMING_RESPONSES)]
            self._calming_index += 1

        assessment = PanicAssessment(
            level=level,
            score=score,
            indicators=indicators,
            recommended_action=action,
            suppress_alarms=suppress,
            initiate_calming=calming,
        )

        self.history.append(assessment)
        return assessment

    def _recent_average_score(self, n: int) -> float:
        """Average panic score of the last N assessments."""
        if not self.history:
            return 0.0
        recent = self.history[-n:]
        return sum(a.score for a in recent) / len(recent)

    def is_panic_active(self) -> bool:
        """Check if the user is currently in a panic state."""
        if not self.history:
            return False
        return self.history[-1].level.value >= PanicLevel.ELEVATED.value

    def get_calming_message(self) -> str:
        """Get the next calming message in rotation."""
        msg = self.CALMING_RESPONSES[self._calming_index % len(self.CALMING_RESPONSES)]
        self._calming_index += 1
        return msg
