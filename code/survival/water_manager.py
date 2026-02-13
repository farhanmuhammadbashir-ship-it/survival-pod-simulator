"""
================================================================================
AUREXIS SURVIVAL — Water Manager
================================================================================
Water reserves management: tracking, recycling, purification, consumption.
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import List


@dataclass
class WaterState:
    total_liters: float = 100.0
    recycled_liters: float = 0.0
    consumed_today_liters: float = 0.0
    recycling_efficiency: float = 0.85  # 85% water recovery
    purification_active: bool = True
    contamination_level: float = 0.0  # 0-1
    days_remaining: float = 50.0


class WaterManager:
    """Manages water reserves, recycling, and purification."""

    DAILY_NEED_PER_PERSON = 2.0  # liters
    MINIMUM_RESERVE = 5.0  # emergency reserve

    def __init__(self, initial_liters: float = 100.0, user_count: int = 1):
        self.state = WaterState(total_liters=initial_liters)
        self.user_count = user_count
        self.log: List[str] = []
        self._update_days_remaining()

    def consume(self, liters: float = 0.5) -> str:
        """Consume water and track recycling."""
        if self.state.total_liters <= self.MINIMUM_RESERVE:
            return "⚠ CRITICAL: Water at emergency reserve level. Rationing enforced."

        if self.state.total_liters < liters:
            liters = self.state.total_liters - self.MINIMUM_RESERVE

        self.state.total_liters -= liters
        self.state.consumed_today_liters += liters

        # Recycling recovery
        recovered = liters * self.state.recycling_efficiency
        self.state.recycled_liters += recovered
        self.state.total_liters += recovered

        self._update_days_remaining()
        self.log.append(f"Consumed {liters:.1f}L, recovered {recovered:.1f}L")

        return (f"Dispensed {liters:.1f}L water. Recovered {recovered:.1f}L via recycling. "
                f"Reserve: {self.state.total_liters:.1f}L ({self.state.days_remaining:.0f} days).")

    def _update_days_remaining(self):
        daily = self.DAILY_NEED_PER_PERSON * self.user_count
        net_daily = daily * (1 - self.state.recycling_efficiency)
        self.state.days_remaining = round(
            self.state.total_liters / net_daily if net_daily > 0 else 999, 1
        )

    def reset_daily(self):
        self.state.consumed_today_liters = 0

    def get_status(self) -> str:
        warning = " ⚠ LOW" if self.state.days_remaining < 7 else ""
        return (f"Water: {self.state.total_liters:.1f}L | "
                f"Recycling: {self.state.recycling_efficiency:.0%} | "
                f"Est. {self.state.days_remaining:.0f} days{warning}")
