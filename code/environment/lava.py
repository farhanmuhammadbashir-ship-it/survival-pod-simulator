"""
================================================================================
AUREXIS ENVIRONMENT — Lava / Extreme Heat Handler
================================================================================
Manages survival near volcanic / lava / extreme heat events:
  - External temperature tracking
  - Insulation failure prediction
  - Heat transfer modeling
  - Thermal shield management
  - Internal cooling systems

Response: "External temperature exceeds human tolerance. I am increasing
           insulation and reducing oxygen burn rate."
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import List


@dataclass
class LavaState:
    external_temp_c: float = 15.0
    internal_temp_c: float = 22.0
    insulation_integrity: float = 100.0  # percent
    thermal_shield_active: bool = False
    cooling_system_active: bool = False
    cooling_power_percent: float = 0.0
    heat_transfer_rate: float = 0.0  # degrees per minute entering pod
    time_to_insulation_failure_minutes: float = float('inf')
    survivable: bool = True
    danger_level: str = "SAFE"


class LavaHandler:
    """Manages extreme heat / lava proximity survival."""

    # Thresholds
    HUMAN_TOLERANCE_C = 50.0
    INSULATION_LIMIT_C = 800.0      # Beyond this, insulation degrades
    LAVA_TEMPERATURE_C = 1200.0
    INSULATION_DEGRADE_RATE = 0.5   # % per minute when above limit

    def __init__(self):
        self.state = LavaState()
        self.history: List[LavaState] = []

    def update(self, external_temp: float, internal_temp: float,
               insulation_integrity: float = None) -> LavaState:
        """Update lava/heat state from sensor readings."""
        self.state.external_temp_c = external_temp
        self.state.internal_temp_c = internal_temp

        if insulation_integrity is not None:
            self.state.insulation_integrity = insulation_integrity

        # Insulation degradation
        if external_temp > self.INSULATION_LIMIT_C:
            degrade = self.INSULATION_DEGRADE_RATE * ((external_temp - self.INSULATION_LIMIT_C) / 400)
            self.state.insulation_integrity = max(0.0, self.state.insulation_integrity - degrade)

        # Heat transfer rate (simplified conduction model)
        # Q = k * A * ΔT / d — simplified to proportional to temp diff and insulation loss
        delta_t = max(0, external_temp - internal_temp)
        insulation_factor = max(0.01, self.state.insulation_integrity / 100.0)
        self.state.heat_transfer_rate = round(delta_t * 0.001 / insulation_factor, 3)

        # Auto-activate cooling
        if internal_temp > 35:
            self.state.cooling_system_active = True
            self.state.cooling_power_percent = min(100, (internal_temp - 35) * 6)

        # Auto-activate thermal shield
        if external_temp > 200:
            self.state.thermal_shield_active = True

        # Time to insulation failure
        if self.state.insulation_integrity > 0 and external_temp > self.INSULATION_LIMIT_C:
            degrade_rate = self.INSULATION_DEGRADE_RATE * ((external_temp - self.INSULATION_LIMIT_C) / 400)
            if degrade_rate > 0:
                self.state.time_to_insulation_failure_minutes = round(
                    self.state.insulation_integrity / degrade_rate, 1
                )
        else:
            self.state.time_to_insulation_failure_minutes = float('inf')

        # Survivability
        self.state.survivable = (internal_temp < self.HUMAN_TOLERANCE_C and
                                  self.state.insulation_integrity > 10)

        # Danger level
        if not self.state.survivable:
            self.state.danger_level = "LETHAL"
        elif internal_temp > 40 or self.state.insulation_integrity < 30:
            self.state.danger_level = "CRITICAL"
        elif external_temp > 500 or internal_temp > 35:
            self.state.danger_level = "HIGH"
        elif external_temp > 100:
            self.state.danger_level = "ELEVATED"
        else:
            self.state.danger_level = "SAFE"

        self.history.append(LavaState(**vars(self.state)))
        return self.state

    def get_actions(self) -> List[str]:
        actions = []
        if self.state.thermal_shield_active:
            actions.append(f"Thermal shield ACTIVE — Insulation: {self.state.insulation_integrity:.0f}%")
        if self.state.cooling_system_active:
            actions.append(f"Cooling at {self.state.cooling_power_percent:.0f}% power")
        if self.state.danger_level == "CRITICAL":
            actions.append("CRITICAL: Increasing insulation and reducing oxygen burn rate")
            actions.append(f"Insulation failure in: {self.state.time_to_insulation_failure_minutes:.0f} minutes")
        if self.state.danger_level == "LETHAL":
            actions.append("LETHAL HEAT — EMERGENCY EVACUATION REQUIRED")
        return actions

    def get_status(self) -> str:
        return (f"External: {self.state.external_temp_c:.0f}°C | "
                f"Internal: {self.state.internal_temp_c:.0f}°C | "
                f"Insulation: {self.state.insulation_integrity:.0f}% | "
                f"Danger: {self.state.danger_level}")
