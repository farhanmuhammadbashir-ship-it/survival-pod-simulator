"""
================================================================================
AUREXIS RESCUE — Beacon Controller
================================================================================
Physical emergency beacon management:
  - Emergency Position Indicating Radio Beacon (EPIRB)
  - Personal Locator Beacon (PLB)
  - Broadcast interval and power management
  - Frequency cycling for maximum detection probability
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import List


@dataclass
class BeaconState:
    active: bool = False
    frequency_mhz: float = 406.0
    power_mode: str = "NORMAL"  # LOW, NORMAL, HIGH, BURST
    battery_percent: float = 100.0
    broadcasts_sent: int = 0
    estimated_battery_hours: float = 72.0
    cycling_frequencies: bool = False


class BeaconController:
    """Controls physical emergency beacon hardware."""

    POWER_DRAIN_PER_HOUR = {
        "LOW": 0.5,
        "NORMAL": 1.0,
        "HIGH": 2.5,
        "BURST": 5.0,
    }

    def __init__(self):
        self.state = BeaconState()

    def activate(self, power_mode: str = "NORMAL") -> str:
        self.state.active = True
        self.state.power_mode = power_mode
        drain = self.POWER_DRAIN_PER_HOUR.get(power_mode, 1.0)
        self.state.estimated_battery_hours = round(self.state.battery_percent / drain, 1)
        return (f"Emergency beacon ACTIVATED on {self.state.frequency_mhz} MHz. "
                f"Power mode: {power_mode}. "
                f"Estimated battery life: {self.state.estimated_battery_hours}h.")

    def deactivate(self) -> str:
        self.state.active = False
        return "Beacon deactivated."

    def broadcast_pulse(self) -> str:
        if not self.state.active:
            return "Beacon is not active."
        self.state.broadcasts_sent += 1
        drain = self.POWER_DRAIN_PER_HOUR.get(self.state.power_mode, 1.0) / 60
        self.state.battery_percent = max(0, self.state.battery_percent - drain)
        self.state.estimated_battery_hours = round(
            self.state.battery_percent / self.POWER_DRAIN_PER_HOUR.get(self.state.power_mode, 1.0), 1
        )

        if self.state.cycling_frequencies:
            # Cycle through frequencies for visibility
            freqs = [406.0, 121.5, 243.0]
            self.state.frequency_mhz = freqs[self.state.broadcasts_sent % len(freqs)]

        return f"Beacon pulse #{self.state.broadcasts_sent} on {self.state.frequency_mhz} MHz. Battery: {self.state.battery_percent:.1f}%"

    def enable_frequency_cycling(self):
        self.state.cycling_frequencies = True

    def set_power_mode(self, mode: str):
        self.state.power_mode = mode
        drain = self.POWER_DRAIN_PER_HOUR.get(mode, 1.0)
        self.state.estimated_battery_hours = round(self.state.battery_percent / drain, 1)

    def get_status(self) -> str:
        if not self.state.active:
            return "Beacon: INACTIVE"
        return (f"Beacon: ACTIVE on {self.state.frequency_mhz} MHz | "
                f"Power: {self.state.power_mode} | "
                f"Battery: {self.state.battery_percent:.0f}% ({self.state.estimated_battery_hours}h) | "
                f"Pulses: {self.state.broadcasts_sent}")
