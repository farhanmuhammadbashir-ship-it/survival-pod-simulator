"""
================================================================================
AUREXIS ENVIRONMENT — Arctic / Extreme Cold Handler
================================================================================
Manages survival in extreme cold environments:
  - Hypothermia risk tracking
  - Frostbite time-to-onset calculation
  - Internal heating management
  - Cold exposure duration tracking
  - Wind chill factor calculation
================================================================================
"""

import time
import math
from dataclasses import dataclass, field
from typing import List


@dataclass
class ArcticState:
    external_temp_c: float = 15.0
    internal_temp_c: float = 22.0
    wind_speed_kmh: float = 0.0
    wind_chill_c: float = 15.0
    heating_active: bool = False
    heating_power_percent: float = 0.0
    hypothermia_risk: str = "NONE"   # NONE, LOW, MODERATE, HIGH, CRITICAL
    frostbite_onset_minutes: float = float('inf')
    cold_exposure_minutes: float = 0.0
    thermal_blankets_deployed: bool = False
    ice_buildup_percent: float = 0.0


class ArcticHandler:
    """Manages extreme cold survival."""

    # Hypothermia thresholds (internal temp)
    MILD_HYPOTHERMIA_C = 35.0
    MODERATE_HYPOTHERMIA_C = 32.0
    SEVERE_HYPOTHERMIA_C = 28.0

    def __init__(self):
        self.state = ArcticState()
        self.history: List[ArcticState] = []

    def update(self, external_temp: float, internal_temp: float,
               wind_speed_kmh: float = 0.0) -> ArcticState:
        """Update arctic state from sensor readings."""
        self.state.external_temp_c = external_temp
        self.state.internal_temp_c = internal_temp
        self.state.wind_speed_kmh = wind_speed_kmh

        # Wind chill calculation (Environment Canada formula)
        if wind_speed_kmh > 4.8 and external_temp < 10:
            wc = (13.12 + 0.6215 * external_temp
                  - 11.37 * math.pow(wind_speed_kmh, 0.16)
                  + 0.3965 * external_temp * math.pow(wind_speed_kmh, 0.16))
            self.state.wind_chill_c = round(wc, 1)
        else:
            self.state.wind_chill_c = external_temp

        # Auto-activate heating
        if internal_temp < 18:
            self.state.heating_active = True
            self.state.heating_power_percent = min(100, (18 - internal_temp) * 12)

        # Deploy thermal blankets
        if internal_temp < 15:
            self.state.thermal_blankets_deployed = True

        # Hypothermia risk (based on internal temp as proxy for body temp)
        if internal_temp < self.SEVERE_HYPOTHERMIA_C:
            self.state.hypothermia_risk = "CRITICAL"
        elif internal_temp < self.MODERATE_HYPOTHERMIA_C:
            self.state.hypothermia_risk = "HIGH"
        elif internal_temp < self.MILD_HYPOTHERMIA_C:
            self.state.hypothermia_risk = "MODERATE"
        elif internal_temp < 20:
            self.state.hypothermia_risk = "LOW"
        else:
            self.state.hypothermia_risk = "NONE"

        # Frostbite onset time (simplified from wind chill)
        if self.state.wind_chill_c < -27:
            self.state.frostbite_onset_minutes = max(1, 30 + self.state.wind_chill_c)
        elif self.state.wind_chill_c < -10:
            self.state.frostbite_onset_minutes = 60.0
        else:
            self.state.frostbite_onset_minutes = float('inf')

        # Ice buildup
        if external_temp < -10:
            self.state.ice_buildup_percent = min(100, self.state.ice_buildup_percent + 0.2)

        # Track cold exposure
        if external_temp < 0:
            self.state.cold_exposure_minutes += 1.0

        self.history.append(ArcticState(**vars(self.state)))
        return self.state

    def get_actions(self) -> List[str]:
        actions = []
        if self.state.heating_active:
            actions.append(f"Heating system at {self.state.heating_power_percent:.0f}% power")
        if self.state.thermal_blankets_deployed:
            actions.append("Thermal blankets deployed for occupant warmth")
        if self.state.hypothermia_risk in ("HIGH", "CRITICAL"):
            actions.append(f"⚠ HYPOTHERMIA RISK: {self.state.hypothermia_risk}")
            actions.append("Recommend warm fluids and reduced movement")
        if self.state.ice_buildup_percent > 50:
            actions.append(f"Ice buildup at {self.state.ice_buildup_percent:.0f}% — de-icing recommended")
        if self.state.frostbite_onset_minutes < 30:
            actions.append(f"Frostbite risk: {self.state.frostbite_onset_minutes:.0f} min to onset (external)")
        return actions

    def get_status(self) -> str:
        return (f"External: {self.state.external_temp_c:.0f}°C (wind chill: {self.state.wind_chill_c:.0f}°C) | "
                f"Internal: {self.state.internal_temp_c:.0f}°C | "
                f"Hypothermia risk: {self.state.hypothermia_risk}")
