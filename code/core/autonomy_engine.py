"""
================================================================================
AUREXIS CORE — Autonomy Engine
================================================================================
Decision engine that assumes system control when human cannot:
  - User unconscious
  - User in extreme panic (irrational commands)
  - User giving life-threatening commands
  - Prolonged silence with active threats

Autonomy Levels:
  Level 0: HUMAN_CONTROL    — Normal operation
  Level 1: ADVISORY         — AI suggests, human decides
  Level 2: SHARED_CONTROL   — AI executes safety-critical, human does rest
  Level 3: AI_PRIMARY       — AI controls most systems, human can override non-critical
  Level 4: FULL_AUTONOMOUS  — AI has total control, human cannot override safety

Rule: Human can NEVER override life-critical logic at Level 4.
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum, auto


class AutonomyLevel(Enum):
    HUMAN_CONTROL = 0
    ADVISORY = 1
    SHARED_CONTROL = 2
    AI_PRIMARY = 3
    FULL_AUTONOMOUS = 4


@dataclass
class AutonomyState:
    """Current autonomy state."""
    level: AutonomyLevel
    reason: str
    actions_taken: List[str]
    human_can_override: bool
    timestamp: float = field(default_factory=time.time)


@dataclass
class CommandValidation:
    """Result of validating a human command against safety rules."""
    allowed: bool
    command: str
    rejection_reason: Optional[str] = None
    ai_alternative: Optional[str] = None


class AutonomyEngine:
    """
    Manages the AI's autonomy level and decides when to take control.
    """

    def __init__(self):
        self.current_level = AutonomyLevel.HUMAN_CONTROL
        self.history: List[AutonomyState] = []
        self._level_lock = False  # If True, cannot decrease level

    def evaluate(self, danger_score: float,
                 user_conscious: bool,
                 user_panic_score: float,
                 silence_duration: float,
                 active_threat_count: int) -> AutonomyState:
        """
        Evaluate and set the appropriate autonomy level.
        """
        actions = []
        reason_parts = []

        # Determine required level
        if not user_conscious:
            new_level = AutonomyLevel.FULL_AUTONOMOUS
            reason_parts.append("User is unconscious")
            actions.append("ASSUME_FULL_CONTROL")
            actions.append("BROADCAST_DISTRESS")
            actions.append("MAINTAIN_LIFE_SUPPORT")

        elif danger_score >= 0.9:
            new_level = AutonomyLevel.FULL_AUTONOMOUS
            reason_parts.append(f"Danger score {danger_score:.2f} — lethal conditions")
            actions.append("OVERRIDE_ALL_SYSTEMS")
            actions.append("EXECUTE_EMERGENCY_PROTOCOLS")

        elif danger_score >= 0.7 and user_panic_score > 0.6:
            new_level = AutonomyLevel.AI_PRIMARY
            reason_parts.append("High danger + user panic — AI taking primary control")
            actions.append("MUTE_NON_CRITICAL_ALARMS")
            actions.append("EXECUTE_SAFETY_PROTOCOLS")
            actions.append("INITIATE_CALMING_PROTOCOL")

        elif silence_duration > 120 and active_threat_count > 0:
            new_level = AutonomyLevel.AI_PRIMARY
            reason_parts.append("Prolonged silence during active threat")
            actions.append("AUTONOMOUS_THREAT_RESPONSE")
            actions.append("WELLNESS_CHECK")

        elif danger_score >= 0.5:
            new_level = AutonomyLevel.SHARED_CONTROL
            reason_parts.append(f"Elevated danger ({danger_score:.2f})")
            actions.append("ENFORCE_SAFETY_LIMITS")

        elif danger_score >= 0.2:
            new_level = AutonomyLevel.ADVISORY
            reason_parts.append("Minor threats detected")
            actions.append("PROVIDE_RECOMMENDATIONS")

        else:
            new_level = AutonomyLevel.HUMAN_CONTROL
            reason_parts.append("All systems nominal")

        # Never decrease from FULL_AUTONOMOUS if lock is engaged
        if self._level_lock and new_level.value < self.current_level.value:
            new_level = self.current_level
            reason_parts.append("(Level lock active — cannot decrease)")

        self.current_level = new_level

        # Human override rules
        can_override = new_level.value < AutonomyLevel.FULL_AUTONOMOUS.value

        state = AutonomyState(
            level=new_level,
            reason="; ".join(reason_parts),
            actions_taken=actions,
            human_can_override=can_override,
        )
        self.history.append(state)
        return state

    def validate_human_command(self, command: str, danger_score: float) -> CommandValidation:
        """
        Validate a human command against current safety rules.
        At high autonomy levels, dangerous commands are rejected.
        """
        command_lower = command.lower()

        # Life-threatening command patterns
        dangerous_patterns = [
            ("open hatch", "Opening the hatch would cause decompression."),
            ("disable oxygen", "Disabling oxygen would be fatal."),
            ("turn off life support", "Life support cannot be disabled."),
            ("override safety", "Safety systems cannot be overridden in current conditions."),
            ("vent atmosphere", "Venting would cause asphyxiation."),
            ("disable shielding", "Removing shielding during radiation exposure is lethal."),
            ("open airlock", "Airlock opening would cause rapid decompression."),
        ]

        # At FULL_AUTONOMOUS, reject all dangerous commands
        if self.current_level == AutonomyLevel.FULL_AUTONOMOUS:
            for pattern, reason in dangerous_patterns:
                if pattern in command_lower:
                    return CommandValidation(
                        allowed=False,
                        command=command,
                        rejection_reason=f"DENIED: {reason} AI has full control for your safety.",
                        ai_alternative="I understand your concern, but this action would endanger your life.",
                    )

        # At SHARED_CONTROL+, reject clearly dangerous commands
        if self.current_level.value >= AutonomyLevel.SHARED_CONTROL.value:
            for pattern, reason in dangerous_patterns:
                if pattern in command_lower:
                    return CommandValidation(
                        allowed=False,
                        command=command,
                        rejection_reason=f"BLOCKED: {reason}",
                        ai_alternative=f"Suggest alternative: Let me handle {pattern.split()[0]} operations safely.",
                    )

        # At ADVISORY, warn but allow (except lethal)
        if self.current_level == AutonomyLevel.ADVISORY and danger_score > 0.3:
            for pattern, reason in dangerous_patterns[:3]:  # Only the truly lethal ones
                if pattern in command_lower:
                    return CommandValidation(
                        allowed=False,
                        command=command,
                        rejection_reason=f"WARNING: {reason}",
                    )

        return CommandValidation(allowed=True, command=command)

    def engage_lock(self):
        """Lock the current autonomy level — prevents downgrade."""
        self._level_lock = True

    def release_lock(self):
        """Release the autonomy level lock."""
        self._level_lock = False
        self.current_level = AutonomyLevel.HUMAN_CONTROL

    def get_takeover_time(self) -> Optional[float]:
        """Return the timestamp when AI first took primary+ control."""
        for state in self.history:
            if state.level.value >= AutonomyLevel.AI_PRIMARY.value:
                return state.timestamp
        return None
