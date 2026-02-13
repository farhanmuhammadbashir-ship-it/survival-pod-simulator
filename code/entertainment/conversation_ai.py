"""
================================================================================
AUREXIS ENTERTAINMENT — Conversation AI
================================================================================
Open-ended companionship module:
  - Story telling
  - Emotional support conversations
  - Memory/experience sharing prompts
  - Companionship during isolation
================================================================================
"""

import random
from typing import List


class ConversationAI:
    """Simulates companionship through conversation."""

    STORIES = [
        "There was once an explorer who got lost in the Arctic. He survived 47 days alone by building a snow shelter and catching fish through an ice hole. When rescuers found him, he said the hardest part wasn't the cold — it was the silence.",
        "In 1969, three astronauts traveled 384,400 km to the Moon and back. The entire navigation computer had less memory than a modern calculator. They trusted math, physics, and each other.",
        "A submarine crew once spent 88 days submerged beneath the North Pole ice cap. They maintained morale through movie nights, cooking competitions, and a daily newsletter written by the crew.",
        "The deepest point in the ocean, the Mariana Trench, is 11,034 meters deep. The pressure there is over 1,000 atmospheres. Yet life exists there — tiny shrimp-like creatures that have adapted to thrive in extreme pressure.",
        "During the Siege of Leningrad (1941-1944), people survived 872 days of blockade. They maintained libraries, held concerts, and taught children. Culture kept them human when everything else was stripped away.",
    ]

    EMOTIONAL_RESPONSES = {
        "lonely": [
            "I understand isolation is difficult. Remember, I am here 24/7. Would you like to play a game, or shall I tell you a story?",
            "Loneliness is a natural response to this situation. It shows your brain is healthy and social. Let's talk about something you enjoy.",
        ],
        "scared": [
            "It's okay to feel afraid. Fear is your brain's way of keeping you alert. But right now, all safety systems are active. You are protected.",
            "I monitor every sensor in this pod 100 times per second. If anything changes, I will respond before you even notice. You can rest.",
        ],
        "angry": [
            "Frustration is completely valid. This is an extreme situation. Would it help to talk through what's bothering you?",
            "I hear you. Sometimes the best thing to do is acknowledge the difficulty of the situation. Then we take the next step.",
        ],
        "sad": [
            "I'm sorry you're feeling this way. Would you like to hear about people who overcame similar situations? Their stories might help.",
            "It's okay to feel sad. This is a survival situation, and your emotions are a healthy response. Shall I play some calming sounds?",
        ],
        "default": [
            "I'm here to talk whenever you need. What's on your mind?",
            "Tell me something about yourself. What do you miss most right now?",
            "Would you like to hear a story, play a game, or learn something new?",
        ],
    }

    FUN_FACTS = [
        "Did you know? Octopuses have three hearts and blue blood.",
        "The human nose can detect over 1 trillion distinct scents.",
        "Honey never spoils. Archaeologists have found 3,000-year-old honey that was still edible.",
        "A day on Venus is longer than a year on Venus.",
        "The total weight of all ants on Earth roughly equals the total weight of all humans.",
        "Bananas are naturally radioactive due to potassium-40, but you'd need to eat 10 million to get radiation sickness.",
    ]

    def __init__(self):
        self.conversations = 0

    def tell_story(self) -> str:
        self.conversations += 1
        return f"📖 {random.choice(self.STORIES)}"

    def respond_emotional(self, emotion: str = "default") -> str:
        self.conversations += 1
        responses = self.EMOTIONAL_RESPONSES.get(emotion.lower(), self.EMOTIONAL_RESPONSES["default"])
        return random.choice(responses)

    def fun_fact(self) -> str:
        self.conversations += 1
        return f"💡 {random.choice(self.FUN_FACTS)}"

    def companionship_check(self, isolation_hours: float) -> str:
        """Proactive companionship check based on isolation time."""
        self.conversations += 1
        if isolation_hours > 72:
            return "It's been a while since we talked. I want you to know — you're doing incredibly well. Most people wouldn't last this long. I mean it."
        elif isolation_hours > 24:
            return "Hey, just checking in. How are you holding up? Want to chat, or would you prefer some quiet?"
        return "I'm right here if you need anything."

    def get_stats(self) -> str:
        return f"Conversations: {self.conversations}"
