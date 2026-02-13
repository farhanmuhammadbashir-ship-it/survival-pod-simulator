"""
================================================================================
AUREXIS ENVIRONMENT — Nuclear Handler
================================================================================
Manages survival during nuclear / radiation events:
  - Radiation dose tracking (cumulative exposure)
  - Exposure time limits
  - Shielding effectiveness
  - Decontamination protocols
  - Decay rate modeling (simplified)

Response: "External radiation exceeds safe limit. I have sealed all vents
           and activated internal shielding. Estimated safe duration: 4.2 hours."
================================================================================
"""

import time
import math
from dataclasses import dataclass, field
from typing import List


@dataclass
class NuclearState:
    current_radiation_msv: float = 0.05  # millisieverts/hour
    cumulative_dose_msv: float = 0.0
    shielding_factor: float = 0.95  # 0-1, how well shielded
    vents_sealed: bool = False
    decontamination_active: bool = False
    time_to_safe_dose_limit_hours: float = float('inf')
    exposure_category: str = "SAFE"  # SAFE, ELEVATED, HIGH, CRITICAL, LETHAL
    safe_stay_hours: float = float('inf')


class NuclearHandler:
    """Manages radiation exposure and protection during nuclear events."""

    # Dose limits (millisieverts)
    ANNUAL_LIMIT_MSV = 50.0       # Occupational limit
    EMERGENCY_LIMIT_MSV = 250.0   # Emergency worker limit
    ACUTE_DANGER_MSV = 1000.0     # Acute radiation syndrome onset
    LETHAL_DOSE_MSV = 4000.0      # LD50 (50% fatality)

    # Category thresholds (mSv/hour)
    RATE_SAFE = 0.5
    RATE_ELEVATED = 5.0
    RATE_HIGH = 50.0
    RATE_CRITICAL = 200.0

    def __init__(self):
        self.state = NuclearState()
        self.exposure_start_time = None
        self.history: List[NuclearState] = []

    def update(self, radiation_msv_per_hour: float,
               shielding_active: bool = True,
               hours_elapsed: float = 0.0167) -> NuclearState:
        """
        Update radiation state.
        Args:
            radiation_msv_per_hour: Current external radiation rate
            shielding_active: Whether radiation shielding is deployed
            hours_elapsed: Time since last update (default ~1 minute)
        """
        # Apply shielding
        self.state.shielding_factor = 0.95 if shielding_active else 0.30
        effective_rate = radiation_msv_per_hour * (1.0 - self.state.shielding_factor)
        self.state.current_radiation_msv = round(effective_rate, 4)

        # Accumulate dose
        dose_increment = effective_rate * hours_elapsed
        self.state.cumulative_dose_msv = round(self.state.cumulative_dose_msv + dose_increment, 4)

        # Auto-seal vents if radiation is high
        if radiation_msv_per_hour > self.RATE_ELEVATED:
            self.state.vents_sealed = True

        # Categorize
        if effective_rate < self.RATE_SAFE:
            self.state.exposure_category = "SAFE"
        elif effective_rate < self.RATE_ELEVATED:
            self.state.exposure_category = "ELEVATED"
        elif effective_rate < self.RATE_HIGH:
            self.state.exposure_category = "HIGH"
        elif effective_rate < self.RATE_CRITICAL:
            self.state.exposure_category = "CRITICAL"
        else:
            self.state.exposure_category = "LETHAL"

        # Calculate safe stay time
        remaining_before_danger = max(0, self.EMERGENCY_LIMIT_MSV - self.state.cumulative_dose_msv)
        if effective_rate > 0:
            self.state.safe_stay_hours = round(remaining_before_danger / effective_rate, 1)
        else:
            self.state.safe_stay_hours = float('inf')

        self.state.time_to_safe_dose_limit_hours = self.state.safe_stay_hours

        self.history.append(NuclearState(**vars(self.state)))
        return self.state

    def get_actions(self) -> List[str]:
        actions = []
        cat = self.state.exposure_category

        if cat == "LETHAL":
            actions.append("MAXIMUM SHIELDING — All personnel to core shelter")
            actions.append("BROADCAST DISTRESS — Radiation emergency")
            actions.append(f"Cumulative dose: {self.state.cumulative_dose_msv:.1f} mSv — SEEK IMMEDIATE EVACUATION")
        elif cat == "CRITICAL":
            actions.append("SEAL ALL EXTERNAL OPENINGS")
            actions.append("Activate internal radiation shielding")
            actions.append(f"Safe duration remaining: {self.state.safe_stay_hours:.1f} hours")
        elif cat == "HIGH":
            actions.append("Radiation shielding activated")
            actions.append(f"Monitor exposure — cumulative: {self.state.cumulative_dose_msv:.1f} mSv")
        elif cat == "ELEVATED":
            actions.append(f"Elevated radiation detected — shielding factor: {self.state.shielding_factor:.0%}")

        if self.state.cumulative_dose_msv > self.ANNUAL_LIMIT_MSV:
            actions.append(f"⚠ ANNUAL DOSE LIMIT EXCEEDED ({self.state.cumulative_dose_msv:.0f}/{self.ANNUAL_LIMIT_MSV:.0f} mSv)")

        return actions

    def get_status(self) -> str:
        return (f"Radiation: {self.state.current_radiation_msv:.3f} mSv/hr (shielded) | "
                f"Cumulative: {self.state.cumulative_dose_msv:.1f} mSv | "
                f"Category: {self.state.exposure_category} | "
                f"Safe time: {self.state.safe_stay_hours:.1f}h")

    def start_decontamination(self):
        self.state.decontamination_active = True

    def model_decay(self, initial_rate: float, half_life_hours: float,
                    hours_elapsed: float) -> float:
        """Model radioactive decay: R(t) = R0 * 0.5^(t/t_half)"""
        return initial_rate * math.pow(0.5, hours_elapsed / half_life_hours)
