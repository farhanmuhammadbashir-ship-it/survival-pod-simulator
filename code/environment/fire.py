"""
================================================================================
AUREXIS ENVIRONMENT — Fire Handler
================================================================================
Manages internal fire emergencies:
  - Oxygen burn rate calculation
  - Fire suppression system control
  - Smoke level tracking
  - Compartment sealing
  - Evacuation path planning
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import List


@dataclass
class FireState:
    fire_detected: bool = False
    fire_intensity: str = "NONE"  # NONE, SMALL, MODERATE, LARGE, INFERNO
    affected_compartments: List[str] = field(default_factory=list)
    smoke_level_percent: float = 0.0
    oxygen_burn_rate: float = 0.0  # % oxygen consumed per minute by fire
    suppression_active: bool = False
    suppression_agent: str = "CO2"  # CO2, FOAM, HALON
    compartments_sealed: List[str] = field(default_factory=list)
    temperature_c: float = 22.0
    time_to_flashover_minutes: float = float('inf')
    evacuate_recommended: bool = False


class FireHandler:
    """Manages internal fire detection and suppression."""

    FLASHOVER_TEMP_C = 500.0
    SMOKE_DANGER_PERCENT = 30.0

    def __init__(self):
        self.state = FireState()
        self.history: List[FireState] = []

    def update(self, fire_detected: bool, temperature_c: float,
               oxygen_percent: float, smoke_level: float = 0.0) -> FireState:
        """Update fire state from sensor readings."""
        self.state.fire_detected = fire_detected
        self.state.temperature_c = temperature_c
        self.state.smoke_level_percent = smoke_level

        if fire_detected:
            # Classify intensity
            if temperature_c > 400:
                self.state.fire_intensity = "INFERNO"
            elif temperature_c > 200:
                self.state.fire_intensity = "LARGE"
            elif temperature_c > 100:
                self.state.fire_intensity = "MODERATE"
            elif temperature_c > 50:
                self.state.fire_intensity = "SMALL"

            # Oxygen burn rate (fire consumes oxygen)
            self.state.oxygen_burn_rate = round(max(0, (temperature_c - 40) * 0.01), 3)

            # Time to flashover
            if temperature_c < self.FLASHOVER_TEMP_C:
                rate = max(0.1, (temperature_c - 22) * 0.05)
                remaining = self.FLASHOVER_TEMP_C - temperature_c
                self.state.time_to_flashover_minutes = round(remaining / rate, 1)

            # Auto-activate suppression
            if temperature_c > 60:
                self.state.suppression_active = True

            # Recommend evacuation
            self.state.evacuate_recommended = (temperature_c > 150 or
                                                smoke_level > self.SMOKE_DANGER_PERCENT)
        else:
            self.state.fire_intensity = "NONE"
            self.state.oxygen_burn_rate = 0.0
            self.state.time_to_flashover_minutes = float('inf')
            self.state.evacuate_recommended = False

        self.history.append(FireState(
            fire_detected=self.state.fire_detected,
            fire_intensity=self.state.fire_intensity,
            smoke_level_percent=self.state.smoke_level_percent,
            oxygen_burn_rate=self.state.oxygen_burn_rate,
            suppression_active=self.state.suppression_active,
            suppression_agent=self.state.suppression_agent,
            temperature_c=self.state.temperature_c,
            time_to_flashover_minutes=self.state.time_to_flashover_minutes,
            evacuate_recommended=self.state.evacuate_recommended,
        ))
        return self.state

    def seal_compartment(self, compartment_id: str):
        """Seal a compartment to contain fire."""
        if compartment_id not in self.state.compartments_sealed:
            self.state.compartments_sealed.append(compartment_id)

    def get_actions(self) -> List[str]:
        actions = []
        if not self.state.fire_detected:
            return actions

        if self.state.suppression_active:
            actions.append(f"Fire suppression ACTIVE ({self.state.suppression_agent})")
        if self.state.fire_intensity in ("LARGE", "INFERNO"):
            actions.append(f"🔥 {self.state.fire_intensity} — O2 burn rate: {self.state.oxygen_burn_rate:.2f}%/min")
            actions.append("SEALING AFFECTED COMPARTMENTS")
        if self.state.evacuate_recommended:
            actions.append("⚠ EVACUATION RECOMMENDED — Move to safe compartment")
        if self.state.smoke_level_percent > 20:
            actions.append(f"Smoke level: {self.state.smoke_level_percent:.0f}% — Deploy breathing apparatus")
        if self.state.time_to_flashover_minutes < 10:
            actions.append(f"FLASHOVER in {self.state.time_to_flashover_minutes:.0f} min — IMMEDIATE ACTION REQUIRED")
        return actions

    def get_status(self) -> str:
        if not self.state.fire_detected:
            return "No fire detected. All compartments clear."
        return (f"🔥 FIRE: {self.state.fire_intensity} | "
                f"Temp: {self.state.temperature_c:.0f}°C | "
                f"Smoke: {self.state.smoke_level_percent:.0f}% | "
                f"O2 burn: {self.state.oxygen_burn_rate:.2f}%/min | "
                f"Suppression: {'ON' if self.state.suppression_active else 'OFF'}")
