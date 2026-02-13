"""
================================================================================
AUREXIS ENVIRONMENT — Tsunami Handler
================================================================================
Manages survival during tsunami / flood / submersion events:
  - Water pressure calculations
  - Buoyancy management
  - Hull stress monitoring
  - Depth tracking and ascent planning
  - Emergency surfacing protocols
================================================================================
"""

import time
import math
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class TsunamiState:
    depth_meters: float = 0.0
    water_pressure_atm: float = 1.0
    hull_stress_percent: float = 0.0
    buoyancy_status: str = "NEUTRAL"  # POSITIVE, NEUTRAL, NEGATIVE
    wave_height_meters: float = 0.0
    current_speed_knots: float = 0.0
    is_submerged: bool = False
    safe_to_surface: bool = True
    time_submerged_seconds: float = 0.0
    max_safe_depth: float = 200.0


class TsunamiHandler:
    """Manages survival during water-based emergencies."""

    # Constants
    WATER_DENSITY = 1025.0  # kg/m³ (seawater)
    GRAVITY = 9.81
    MAX_HULL_PRESSURE_ATM = 25.0  # ~250m depth
    CRUSH_DEPTH_METERS = 300.0

    def __init__(self):
        self.state = TsunamiState()
        self.history: List[TsunamiState] = []

    def update(self, external_pressure_hpa: float, wave_detected: bool = False,
               wave_height: float = 0.0) -> TsunamiState:
        """Update tsunami state from sensor data."""

        # Calculate depth from pressure (P = ρgh + P_atm)
        pressure_pa = external_pressure_hpa * 100
        atm_pa = 101325.0
        depth = max(0.0, (pressure_pa - atm_pa) / (self.WATER_DENSITY * self.GRAVITY))

        self.state.depth_meters = round(depth, 1)
        self.state.water_pressure_atm = round(pressure_pa / atm_pa, 2)
        self.state.is_submerged = depth > 0.5
        self.state.wave_height_meters = wave_height

        # Hull stress
        stress = (self.state.water_pressure_atm / self.MAX_HULL_PRESSURE_ATM) * 100
        self.state.hull_stress_percent = round(min(100.0, stress), 1)

        # Buoyancy
        if depth > self.CRUSH_DEPTH_METERS * 0.8:
            self.state.buoyancy_status = "CRITICAL_NEGATIVE"
        elif depth > 50:
            self.state.buoyancy_status = "NEGATIVE"
        elif depth > 5:
            self.state.buoyancy_status = "NEUTRAL"
        else:
            self.state.buoyancy_status = "POSITIVE"

        # Safe to surface?
        self.state.safe_to_surface = not wave_detected and self.state.hull_stress_percent < 80
        self.state.max_safe_depth = self.CRUSH_DEPTH_METERS * 0.75

        self.history.append(TsunamiState(**vars(self.state)))
        return self.state

    def get_actions(self) -> List[str]:
        """Get recommended actions based on current state."""
        actions = []
        if self.state.depth_meters > self.CRUSH_DEPTH_METERS * 0.6:
            actions.append("EMERGENCY_BALLAST_BLOW — Ascending to safe depth")
        if self.state.hull_stress_percent > 70:
            actions.append("REINFORCE_HULL — Deploying structural supports")
        if self.state.hull_stress_percent > 90:
            actions.append("CRITICAL: HULL FAILURE IMMINENT — Emergency ascent")
        if self.state.wave_height_meters > 10:
            actions.append("DIVE_DEEPER — Avoiding surface wave impact")
        if self.state.is_submerged:
            actions.append(f"Monitoring depth: {self.state.depth_meters}m | Pressure: {self.state.water_pressure_atm} ATM")
        return actions

    def get_status(self) -> str:
        if not self.state.is_submerged:
            return "Surface level. No submersion detected."
        return (f"SUBMERGED at {self.state.depth_meters}m | "
                f"Pressure: {self.state.water_pressure_atm} ATM | "
                f"Hull stress: {self.state.hull_stress_percent}% | "
                f"Buoyancy: {self.state.buoyancy_status}")
