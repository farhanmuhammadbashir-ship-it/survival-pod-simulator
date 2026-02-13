"""
================================================================================
AUREXIS HEALTH — Mental Health AI
================================================================================
Psychological support system for extended isolation:
  - Isolation anxiety detection
  - Breathing exercises
  - Sleep recommendations
  - Guided relaxation
  - Mood tracking
  - Alarm suppression during panic
  - Conversation-based support
================================================================================
"""

import time
import random
from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum, auto


class MoodState(Enum):
    EXCELLENT = auto()
    GOOD = auto()
    NEUTRAL = auto()
    LOW = auto()
    ANXIOUS = auto()
    DEPRESSED = auto()
    PANIC = auto()


@dataclass
class MentalAssessment:
    mood: MoodState
    isolation_hours: float
    anxiety_score: float  # 0-1
    morale_score: float  # 0-1
    sleep_debt_hours: float
    recommended_action: str
    timestamp: float = field(default_factory=time.time)


class MentalAI:
    """Psychological support for sustained survival scenarios."""

    BREATHING_EXERCISES = [
        "Box Breathing: Inhale 4 seconds → Hold 4 seconds → Exhale 4 seconds → Hold 4 seconds. Repeat 5 times.",
        "4-7-8 Technique: Inhale 4 seconds → Hold 7 seconds → Exhale 8 seconds. Repeat 4 times.",
        "Diaphragmatic Breathing: Place hand on stomach. Breathe in slowly through nose. Feel stomach expand. Exhale slowly through mouth.",
    ]

    GROUNDING_EXERCISES = [
        "5-4-3-2-1: Name 5 things you see, 4 you can touch, 3 you hear, 2 you smell, 1 you taste.",
        "Body Scan: Close your eyes. Focus on each body part from toes to head. Release tension as you go.",
        "Count backwards from 100 by 7s. Focus only on the numbers.",
    ]

    AFFIRMATIONS = [
        "You have survived 100% of your worst days so far.",
        "Help is on the way. Your distress signal is active.",
        "You are stronger than this situation. I am here with you.",
        "Focus on what you can control right now.",
        "Every hour that passes is one hour closer to rescue.",
    ]

    SLEEP_TIPS = [
        "I will reduce lighting to 10% and lower ambient sound.",
        "Try progressive muscle relaxation: tense each muscle group for 5 seconds, then release.",
        "I will wake you if any situation requires your attention. Rest safely.",
    ]

    def __init__(self):
        self.mood_history: List[MentalAssessment] = []
        self.isolation_start = time.time()
        self._exercise_index = 0

    def assess(self, panic_score: float = 0.0, fatigue: float = 0.0,
               hours_since_sleep: float = 0.0,
               hours_isolated: float = 0.0) -> MentalAssessment:
        """Assess mental state and recommend action."""

        # Determine mood
        if panic_score > 0.7:
            mood = MoodState.PANIC
        elif panic_score > 0.4:
            mood = MoodState.ANXIOUS
        elif fatigue > 0.7:
            mood = MoodState.LOW
        elif hours_isolated > 72:
            mood = MoodState.DEPRESSED
        elif hours_isolated > 24:
            mood = MoodState.LOW
        elif fatigue < 0.3 and panic_score < 0.2:
            mood = MoodState.GOOD
        else:
            mood = MoodState.NEUTRAL

        # Anxiety score
        anxiety = min(1.0, panic_score * 0.5 + (hours_isolated / 168) * 0.3 + fatigue * 0.2)

        # Morale score (inverse of anxiety + isolation decay)
        morale = max(0.0, 1.0 - anxiety * 0.5 - min(0.5, hours_isolated / 336))

        # Sleep debt
        sleep_debt = max(0, hours_since_sleep - 8)

        # Recommendation
        action = self._get_recommendation(mood, anxiety, sleep_debt, hours_isolated)

        assessment = MentalAssessment(
            mood=mood,
            isolation_hours=hours_isolated,
            anxiety_score=round(anxiety, 3),
            morale_score=round(morale, 3),
            sleep_debt_hours=sleep_debt,
            recommended_action=action,
        )
        self.mood_history.append(assessment)
        return assessment

    def _get_recommendation(self, mood: MoodState, anxiety: float,
                           sleep_debt: float, isolation_hours: float) -> str:
        if mood == MoodState.PANIC:
            return self.get_breathing_exercise()
        if sleep_debt > 4:
            return self.get_sleep_recommendation()
        if mood == MoodState.DEPRESSED:
            return random.choice(self.AFFIRMATIONS)
        if anxiety > 0.5:
            return self.get_grounding_exercise()
        if isolation_hours > 48:
            return "Consider a game or learning session to maintain cognitive sharpness."
        return "Mental state stable. No intervention needed."

    def get_breathing_exercise(self) -> str:
        ex = self.BREATHING_EXERCISES[self._exercise_index % len(self.BREATHING_EXERCISES)]
        self._exercise_index += 1
        return f"🫁 BREATHING EXERCISE:\n{ex}"

    def get_grounding_exercise(self) -> str:
        return f"🧘 GROUNDING:\n{random.choice(self.GROUNDING_EXERCISES)}"

    def get_sleep_recommendation(self) -> str:
        tip = random.choice(self.SLEEP_TIPS)
        return f"😴 SLEEP RECOMMENDED:\n{tip}"

    def get_affirmation(self) -> str:
        return random.choice(self.AFFIRMATIONS)

    def should_suppress_alarms(self) -> bool:
        """Return True if alarms should be suppressed for mental health."""
        if not self.mood_history:
            return False
        latest = self.mood_history[-1]
        return latest.mood in (MoodState.PANIC, MoodState.ANXIOUS)

    def get_status(self) -> str:
        if not self.mood_history:
            return "No mental health data yet."
        latest = self.mood_history[-1]
        return (f"Mood: {latest.mood.name} | Anxiety: {latest.anxiety_score:.0%} | "
                f"Morale: {latest.morale_score:.0%} | Sleep debt: {latest.sleep_debt_hours:.0f}h")
