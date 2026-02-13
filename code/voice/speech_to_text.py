"""
================================================================================
AUREXIS VOICE MODULE — Speech-to-Text Engine
================================================================================
Multilingual STT with automatic language detection.
Handles: clean speech, broken speech, background noise, multiple languages.

In production, this would interface with a real STT engine (Whisper, DeepSpeech).
For simulation, it processes text input with language detection heuristics.
================================================================================
"""

import re
import time
from dataclasses import dataclass, field
from typing import Optional, Dict, List
from enum import Enum, auto


class Language(Enum):
    ENGLISH = "en"
    URDU = "ur"
    HINDI = "hi"
    ARABIC = "ar"
    SPANISH = "es"
    FRENCH = "fr"
    GERMAN = "de"
    CHINESE = "zh"
    JAPANESE = "ja"
    RUSSIAN = "ru"
    UNKNOWN = "unknown"


@dataclass
class TranscriptionResult:
    """Result of a speech-to-text transcription."""
    text: str
    language: Language = Language.ENGLISH
    confidence: float = 1.0
    is_broken_speech: bool = False
    is_screaming: bool = False
    speech_rate_wpm: float = 120.0  # words per minute
    volume_db: float = 60.0        # decibels
    timestamp: float = field(default_factory=time.time)
    raw_fragments: List[str] = field(default_factory=list)


# Language hint keywords — used for simulation-mode detection
_LANG_HINTS: Dict[Language, List[str]] = {
    Language.URDU: ["madad", "pani", "khana", "bachao", "dard", "aag"],
    Language.HINDI: ["paani", "khaana", "aag", "jaldi", "sahayata", "dawa"],
    Language.ARABIC: ["musaada", "maa", "nar", "miyah"],
    Language.SPANISH: ["ayuda", "agua", "fuego", "dolor", "emergencia"],
    Language.FRENCH: ["aide", "eau", "feu", "douleur", "secours"],
    Language.GERMAN: ["hilfe", "wasser", "feuer", "schmerz", "notfall"],
    Language.CHINESE: ["jiùmìng", "shuǐ", "huǒ"],
    Language.JAPANESE: ["tasukete", "mizu", "kaji"],
    Language.RUSSIAN: ["pomogite", "voda", "ogon"],
}


class SpeechToText:
    """
    Multilingual Speech-to-Text processor.

    In simulation mode (default), processes text input and detects language,
    broken speech patterns, screaming indicators, and speech rate.

    In production, would wrap Whisper / DeepSpeech / Google STT.
    """

    def __init__(self, default_language: Language = Language.ENGLISH):
        self.default_language = default_language
        self.history: List[TranscriptionResult] = []
        self.silence_streak = 0  # consecutive empty inputs

    def transcribe(self, raw_input: str) -> TranscriptionResult:
        """
        Process raw input text and produce a TranscriptionResult.
        Simulates what a real STT engine would return.
        """
        # Handle silence / empty input
        if not raw_input or raw_input.strip() == "":
            self.silence_streak += 1
            result = TranscriptionResult(
                text="",
                confidence=0.0,
                speech_rate_wpm=0.0,
                volume_db=0.0,
            )
            self.history.append(result)
            return result

        self.silence_streak = 0
        text = raw_input.strip()

        # Detect language
        language = self._detect_language(text)

        # Detect broken speech patterns
        is_broken, fragments = self._detect_broken_speech(text)

        # Detect screaming (ALL CAPS, exclamation marks)
        is_screaming = self._detect_screaming(text)

        # Estimate speech rate from word count (simulation)
        word_count = len(text.split())
        speech_rate = max(20.0, min(300.0, word_count * 30.0))

        # Estimate volume from screaming / caps
        volume = 85.0 if is_screaming else 60.0

        # Confidence based on speech quality
        confidence = 0.95
        if is_broken:
            confidence = 0.55
        if is_screaming:
            confidence = max(confidence - 0.15, 0.3)

        result = TranscriptionResult(
            text=text.lower(),
            language=language,
            confidence=confidence,
            is_broken_speech=is_broken,
            is_screaming=is_screaming,
            speech_rate_wpm=speech_rate,
            volume_db=volume,
            raw_fragments=fragments,
        )
        self.history.append(result)
        return result

    def _detect_language(self, text: str) -> Language:
        """Detect language from keyword hints."""
        text_lower = text.lower()
        for lang, hints in _LANG_HINTS.items():
            for hint in hints:
                if hint in text_lower:
                    return lang
        return self.default_language

    def _detect_broken_speech(self, text: str) -> tuple:
        """
        Detect broken / fragmented speech.
        Indicators: very short phrases, excessive punctuation, stuttering.
        """
        fragments = []

        # Stuttering pattern: "h-h-help", "p-please"
        if re.search(r'\b(\w)-\1', text, re.IGNORECASE):
            fragments.append("stuttering_detected")

        # Excessive ellipsis: "help... oxygen... can't..."
        if text.count("...") >= 2 or text.count("..") >= 3:
            fragments.append("fragmented_speech")

        # Very short words only
        words = text.split()
        if len(words) <= 2 and len(text) < 10:
            fragments.append("minimal_speech")

        is_broken = len(fragments) > 0
        return is_broken, fragments

    def _detect_screaming(self, text: str) -> bool:
        """Detect screaming: ALL CAPS, excessive exclamation."""
        caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)
        exclamation_count = text.count("!")

        return caps_ratio > 0.6 or exclamation_count >= 3

    def get_silence_duration(self) -> int:
        """Return the number of consecutive silent inputs."""
        return self.silence_streak

    def get_last_n_transcriptions(self, n: int = 5) -> List[TranscriptionResult]:
        """Return the last N transcription results."""
        return self.history[-n:]
