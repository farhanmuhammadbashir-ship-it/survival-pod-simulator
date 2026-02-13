"""
================================================================================
AUREXIS ENTERTAINMENT — Learning AI
================================================================================
Educational micro-lessons to prevent mental stagnation:
  - Science facts
  - Survival skills training
  - Historical events
  - Language basics
================================================================================
"""

import random
from typing import List, Tuple


class LearningAI:
    """Delivers educational micro-lessons to maintain cognitive engagement."""

    LESSONS = {
        "science": [
            ("Water Purification", "In an emergency, boiling water for 1 minute kills most pathogens. At altitudes above 2000m, boil for 3 minutes. Solar disinfection (SODIS) using clear PET bottles in sunlight for 6+ hours also works."),
            ("Radiation Basics", "Alpha particles are stopped by paper. Beta particles by aluminum. Gamma rays require lead or thick concrete. Distance and time are your best protections."),
            ("Hypothermia Stages", "Mild: shivering, confusion. Moderate: violent shivering, slurred speech. Severe: shivering stops, pulse weakens. Treatment: remove wet clothing, insulate, warm gradually."),
            ("Oxygen in Air", "Normal air is 21% oxygen. Below 19.5% causes impairment. Below 16% causes unconsciousness. Below 6% causes death within minutes."),
            ("Fire Triangle", "Fire requires three things: fuel, oxygen, and heat. Remove any one to extinguish. CO₂ suppression removes oxygen. Water removes heat. Sand removes fuel access."),
        ],
        "survival": [
            ("Rule of Threes", "You can survive: 3 minutes without air, 3 hours without shelter (extreme weather), 3 days without water, 3 weeks without food. Prioritize in this order."),
            ("Signal for Rescue", "The universal distress signal is 3 of anything: 3 fires, 3 whistle blasts, 3 mirror flashes. SOS in Morse code: ··· --- ···"),
            ("Water Collection", "Condensation traps can collect ~0.5L/day. Transpiration bags over leafy branches collect ~1L/day. Morning dew can be collected with absorbent cloth."),
            ("Wound Care", "Clean wounds with cleanest available water. Apply pressure for bleeding. Never remove deeply embedded objects. Change dressings every 24h minimum."),
            ("Navigation Without GPS", "North Star (Polaris) indicates north in the Northern Hemisphere. The sun rises roughly east and sets roughly west. Stick shadow method: place a stick vertically, mark the tip of its shadow, wait 15 min, mark again — the line points east-west."),
        ],
        "history": [
            ("Apollo 13", "In 1970, an oxygen tank exploded on Apollo 13. The crew survived by using the lunar module as a lifeboat, jury-rigging CO₂ scrubbers, and conserving power for 4 days."),
            ("Chilean Miners", "In 2010, 33 miners were trapped 700m underground for 69 days. They survived through strict rationing (2 teaspoons of tuna every 48 hours initially) and maintained morale through routine and leadership."),
            ("Endurance Expedition", "Shackleton's ship was crushed by Antarctic ice in 1915. All 28 men survived for 22 months through remarkable leadership, hunting seals, and an 800-mile open-boat journey."),
        ],
    }

    def __init__(self):
        self.lessons_delivered = 0
        self.topics_covered: List[str] = []

    def get_lesson(self, topic: str = None) -> Tuple[str, str]:
        """Get a micro-lesson, optionally by topic."""
        if topic and topic in self.LESSONS:
            title, content = random.choice(self.LESSONS[topic])
        else:
            topic = random.choice(list(self.LESSONS.keys()))
            title, content = random.choice(self.LESSONS[topic])

        self.lessons_delivered += 1
        self.topics_covered.append(topic)
        return f"📚 [{topic.upper()}] {title}", content

    def get_available_topics(self) -> List[str]:
        return list(self.LESSONS.keys())

    def get_stats(self) -> str:
        return f"Lessons delivered: {self.lessons_delivered} | Topics: {', '.join(set(self.topics_covered)) or 'none yet'}"
