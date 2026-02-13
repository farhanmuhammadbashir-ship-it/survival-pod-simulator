"""
================================================================================
AUREXIS ENTERTAINMENT — Game Engine
================================================================================
Games to prevent madness and maintain cognitive sharpness:
  - Trivia questions (science, geography, history)
  - Word puzzles
  - Number challenges (mental math)
  - Adaptive difficulty based on performance
  - Morale tracking integration
================================================================================
"""

import random
from dataclasses import dataclass
from typing import List, Optional, Tuple


@dataclass
class GameSession:
    game_type: str
    question: str
    answer: str
    difficulty: int  # 1-5
    hint: Optional[str] = None


class GameEngine:
    """Interactive game engine for mental stimulation."""

    TRIVIA = [
        ("What planet is known as the Red Planet?", "mars", "It's the 4th planet from the Sun.", 1),
        ("What is the boiling point of water in Celsius?", "100", "Think standard atmospheric pressure.", 1),
        ("What gas do plants absorb from the atmosphere?", "carbon dioxide", "CO₂ is the chemical formula.", 1),
        ("What is the speed of light in km/s (rounded)?", "300000", "It's about 3 × 10⁵ km/s.", 2),
        ("What is the chemical symbol for gold?", "au", "From the Latin word 'aurum'.", 2),
        ("How many bones are in the adult human body?", "206", "Babies have more but they fuse.", 3),
        ("What is the strongest natural material?", "diamond", "Made of pure carbon.", 2),
        ("What is the deepest ocean trench?", "mariana", "Located in the Pacific Ocean.", 3),
        ("What element has atomic number 1?", "hydrogen", "The lightest element.", 1),
        ("What is absolute zero in Celsius?", "-273", "More precisely -273.15°C.", 3),
        ("What is the half-life of Carbon-14?", "5730", "Used in radiocarbon dating.", 4),
        ("What is Avogadro's number?", "6.022e23", "Approximately 6 × 10²³.", 4),
    ]

    WORD_PUZZLES = [
        ("Unscramble: UIVVRLSA", "survival", 2),
        ("Unscramble: GNXEOY", "oxygen", 1),
        ("Unscramble: CUESRE", "rescue", 1),
        ("Unscramble: IADAINOTR", "radiation", 3),
        ("Unscramble: OATNUMSOU", "autonomous", 3),
        ("Unscramble: HTAOLLFS", "flashout", 4),
    ]

    MATH_CHALLENGES = [
        ("What is 17 × 23?", "391", 2),
        ("What is 144 ÷ 12?", "12", 1),
        ("What is √(625)?", "25", 2),
        ("What is 2^10?", "1024", 3),
        ("What is 15% of 240?", "36", 2),
        ("What is 7! (7 factorial)?", "5040", 4),
    ]

    def __init__(self):
        self.score = 0
        self.games_played = 0
        self.streak = 0
        self.difficulty = 1
        self.session_log: List[str] = []

    def start_trivia(self) -> GameSession:
        """Start a trivia question at current difficulty."""
        available = [t for t in self.TRIVIA if t[3] <= self.difficulty + 1]
        if not available:
            available = self.TRIVIA
        q, a, hint, diff = random.choice(available)
        return GameSession("trivia", q, a, diff, hint)

    def start_word_puzzle(self) -> GameSession:
        """Start a word unscramble."""
        puzzle, answer, diff = random.choice(self.WORD_PUZZLES)
        return GameSession("word_puzzle", puzzle, answer, diff)

    def start_math(self) -> GameSession:
        """Start a math challenge."""
        q, a, diff = random.choice(self.MATH_CHALLENGES)
        return GameSession("math", q, a, diff)

    def check_answer(self, session: GameSession, user_answer: str) -> Tuple[bool, str]:
        """Check if the user's answer is correct."""
        correct = user_answer.strip().lower() == session.answer.strip().lower()
        self.games_played += 1

        if correct:
            self.score += session.difficulty * 10
            self.streak += 1
            if self.streak >= 3 and self.difficulty < 5:
                self.difficulty += 1
            response = f"✅ Correct! +{session.difficulty * 10} points (Score: {self.score})"
        else:
            self.streak = 0
            if self.difficulty > 1 and self.games_played > 3:
                self.difficulty -= 1
            response = f"❌ The answer was: {session.answer}. Keep trying! (Score: {self.score})"

        self.session_log.append(f"{session.game_type}: {'✅' if correct else '❌'}")
        return correct, response

    def get_random_game(self) -> GameSession:
        """Pick a random game type."""
        game_type = random.choice(["trivia", "word_puzzle", "math"])
        if game_type == "trivia":
            return self.start_trivia()
        elif game_type == "word_puzzle":
            return self.start_word_puzzle()
        else:
            return self.start_math()

    def get_stats(self) -> str:
        accuracy = (self.score / max(1, self.games_played * 10)) * 100
        return (f"Games played: {self.games_played} | Score: {self.score} | "
                f"Streak: {self.streak} | Difficulty: {self.difficulty}/5")
