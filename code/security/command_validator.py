"""
================================================================================
AUREXIS SECURITY — Command Validator
================================================================================
Validates ALL commands against safety rules before execution.
AI overrides human if command is life-threatening.

Rule: Human can NEVER override life-critical logic.
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class ValidationResult:
    command: str
    allowed: bool
    source: str
    risk_level: str  # SAFE, CAUTION, DANGEROUS, LETHAL
    reason: str
    ai_override: bool = False
    alternative_suggestion: Optional[str] = None
    timestamp: float = field(default_factory=time.time)


class CommandValidator:
    """Validates commands against safety rules. AI > human if life-threatening."""

    LETHAL_COMMANDS = {
        "open hatch": "Decompression risk — external environment is hostile.",
        "disable oxygen": "Would cause asphyxiation within minutes.",
        "turn off life support": "All occupants would die.",
        "vent atmosphere": "Rapid decompression — lethal.",
        "disable shielding": "Radiation exposure would be lethal.",
        "open airlock": "Vacuum exposure — death within seconds.",
        "override safety": "Safety systems protect your life.",
        "shut down power": "Life support depends on power.",
    }

    DANGEROUS_COMMANDS = {
        "reduce oxygen": "May impair cognitive function.",
        "increase temperature": "Risk of heat exhaustion above 40°C.",
        "reduce pressure": "May cause altitude sickness symptoms.",
        "disable alarms": "Would remove early warning capability.",
        "unlock external": "External access during hazard conditions.",
    }

    def __init__(self):
        self.validation_log: List[ValidationResult] = []

    def validate(self, command: str, source: str = "HUMAN",
                 danger_score: float = 0.0) -> ValidationResult:
        """Validate a command against safety rules."""
        command_lower = command.lower()

        # Check lethal commands
        for pattern, reason in self.LETHAL_COMMANDS.items():
            if pattern in command_lower:
                result = ValidationResult(
                    command=command,
                    allowed=False,
                    source=source,
                    risk_level="LETHAL",
                    reason=f"DENIED: {reason}",
                    ai_override=True,
                    alternative_suggestion="I cannot allow this command as it would endanger your life.",
                )
                self.validation_log.append(result)
                return result

        # Check dangerous commands (blocked at high danger)
        for pattern, reason in self.DANGEROUS_COMMANDS.items():
            if pattern in command_lower:
                if danger_score > 0.5:
                    result = ValidationResult(
                        command=command,
                        allowed=False,
                        source=source,
                        risk_level="DANGEROUS",
                        reason=f"BLOCKED (high danger): {reason}",
                        ai_override=True,
                        alternative_suggestion=f"Current danger level ({danger_score:.0%}) is too high for this action.",
                    )
                else:
                    result = ValidationResult(
                        command=command,
                        allowed=True,
                        source=source,
                        risk_level="CAUTION",
                        reason=f"CAUTION: {reason}",
                        ai_override=False,
                    )
                self.validation_log.append(result)
                return result

        # Safe command
        result = ValidationResult(
            command=command,
            allowed=True,
            source=source,
            risk_level="SAFE",
            reason="Command validated — no safety concerns.",
        )
        self.validation_log.append(result)
        return result

    def get_rejection_count(self) -> int:
        return sum(1 for v in self.validation_log if not v.allowed)

    def get_status(self) -> str:
        total = len(self.validation_log)
        rejected = self.get_rejection_count()
        return f"Commands validated: {total} | Rejected: {rejected} | AI overrides: {sum(1 for v in self.validation_log if v.ai_override)}"
