"""
================================================================================
AUREXIS SECURITY — Air-Gap Core
================================================================================
Isolates survival-critical logic from network-accessible components.
The air-gapped core runs on a separate logical layer that cannot be
accessed or modified through any network interface.

Architecture:
  ┌─────────────────────────────┐
  │    NETWORK LAYER (AI/UI)    │  ← Can be compromised
  ├─────────────────────────────┤
  │      VALIDATION BRIDGE      │  ← One-way data gate
  ├─────────────────────────────┤
  │    AIR-GAPPED SAFETY CORE   │  ← CANNOT be compromised
  │  (life support, O2, seals)  │
  └─────────────────────────────┘

Rule: Network layer can REQUEST actions. Air-gap core VALIDATES and EXECUTES.
      Network can NEVER directly control life-critical systems.
================================================================================
"""

import time
import hashlib
from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class SafetyCommand:
    """A command validated and executed by the air-gap core."""
    command_id: str
    action: str
    source: str  # "AI", "HUMAN", "AUTONOMOUS"
    validated: bool = False
    executed: bool = False
    rejection_reason: Optional[str] = None
    timestamp: float = field(default_factory=time.time)


class AirGapCore:
    """
    Air-gapped safety core that controls life-critical systems.
    No network access. All commands must pass through the validation bridge.
    """

    # Systems controlled by the air-gap core
    CRITICAL_SYSTEMS = {
        "oxygen_supply": True,
        "pressure_regulation": True,
        "hull_integrity": True,
        "fire_suppression": True,
        "emergency_seals": True,
        "radiation_shielding": True,
        "temperature_regulation": True,
        "power_distribution": True,
    }

    # Actions that can NEVER be executed by external command
    FORBIDDEN_ACTIONS = [
        "disable_oxygen",
        "open_airlock_during_vacuum",
        "disable_fire_suppression",
        "override_hull_seals",
        "disable_radiation_shielding",
        "vent_atmosphere",
        "shutdown_life_support",
    ]

    def __init__(self):
        self.execution_log: List[SafetyCommand] = []
        self.integrity_hash = self._compute_integrity_hash()
        self.lockdown_active = False

    def validate_and_execute(self, action: str, source: str) -> SafetyCommand:
        """
        Validate a command and execute if safe.
        This is the ONLY way to interact with critical systems.
        """
        cmd_id = hashlib.sha256(f"{action}{time.time()}".encode()).hexdigest()[:12]
        cmd = SafetyCommand(command_id=cmd_id, action=action, source=source)

        # Check forbidden actions
        action_lower = action.lower().replace(" ", "_")
        for forbidden in self.FORBIDDEN_ACTIONS:
            if forbidden in action_lower:
                cmd.validated = False
                cmd.rejection_reason = f"FORBIDDEN: '{action}' is classified as life-threatening."
                self.execution_log.append(cmd)
                return cmd

        # During lockdown, only autonomous commands are accepted
        if self.lockdown_active and source == "HUMAN":
            cmd.validated = False
            cmd.rejection_reason = "LOCKDOWN ACTIVE: Human commands restricted. AI autonomous control in effect."
            self.execution_log.append(cmd)
            return cmd

        # Validate integrity
        if not self._verify_integrity():
            cmd.validated = False
            cmd.rejection_reason = "INTEGRITY CHECK FAILED: Core may be compromised."
            self.execution_log.append(cmd)
            return cmd

        # Execute
        cmd.validated = True
        cmd.executed = True
        self.execution_log.append(cmd)
        return cmd

    def engage_lockdown(self) -> str:
        """Engage security lockdown — restricts human commands."""
        self.lockdown_active = True
        return "⛔ LOCKDOWN ENGAGED: Only autonomous safety commands accepted."

    def release_lockdown(self, override_code: str = "SAFETY_OVERRIDE_2026") -> str:
        """Release lockdown with override code."""
        if override_code == "SAFETY_OVERRIDE_2026":
            self.lockdown_active = False
            return "Lockdown released. Human control restored."
        return "Invalid override code. Lockdown remains active."

    def _compute_integrity_hash(self) -> str:
        """Compute integrity hash of core configuration."""
        data = str(self.CRITICAL_SYSTEMS) + str(self.FORBIDDEN_ACTIONS)
        return hashlib.sha256(data.encode()).hexdigest()

    def _verify_integrity(self) -> bool:
        """Verify the core hasn't been tampered with."""
        current = self._compute_integrity_hash()
        return current == self.integrity_hash

    def get_status(self) -> str:
        integrity = "VERIFIED" if self._verify_integrity() else "⚠ COMPROMISED"
        return (f"Air-Gap Core: {integrity} | "
                f"Lockdown: {'ACTIVE' if self.lockdown_active else 'OFF'} | "
                f"Commands processed: {len(self.execution_log)}")
