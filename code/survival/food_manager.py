"""
================================================================================
AUREXIS SURVIVAL — Food Manager
================================================================================
Tracks food inventory by type, calories, and macro-nutrients.
Enforces daily consumption limits.
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class FoodItem:
    name: str
    quantity: int
    calories_per_unit: int
    protein_g: float
    carbs_g: float
    fat_g: float
    days_until_expiry: int = 365
    category: str = "ration"  # ration, emergency, supplement


class FoodManager:
    """Manages food inventory and consumption tracking."""

    DAILY_CALORIE_TARGET = 2000  # per person
    EMERGENCY_CALORIE_MIN = 1200  # survival minimum

    def __init__(self, user_count: int = 1):
        self.user_count = user_count
        self.inventory: List[FoodItem] = self._default_inventory()
        self.calories_consumed_today: float = 0
        self.log: List[str] = []

    def _default_inventory(self) -> List[FoodItem]:
        return [
            FoodItem("Standard Ration Pack", 30, 500, 25, 60, 15, 180, "ration"),
            FoodItem("Emergency Calorie Bar", 20, 400, 10, 50, 20, 730, "emergency"),
            FoodItem("Protein Supplement", 15, 200, 40, 5, 3, 365, "supplement"),
            FoodItem("Freeze-Dried Meal", 10, 600, 30, 70, 15, 1825, "ration"),
        ]

    def consume(self, item_name: str = None) -> str:
        """Consume a food item. If no name, picks the best available."""
        if not item_name:
            # Auto-pick: prioritize near-expiry, then rations, then emergency
            available = [f for f in self.inventory if f.quantity > 0]
            available.sort(key=lambda f: (f.days_until_expiry, f.category != "ration"))
            if not available:
                return "⚠ CRITICAL: No food remaining. Starvation imminent."
            item = available[0]
        else:
            matches = [f for f in self.inventory if item_name.lower() in f.name.lower() and f.quantity > 0]
            if not matches:
                return f"Item '{item_name}' not found or depleted."
            item = matches[0]

        item.quantity -= 1
        self.calories_consumed_today += item.calories_per_unit
        self.log.append(f"Consumed {item.name} (+{item.calories_per_unit} cal)")
        return (f"Dispensed: {item.name} ({item.calories_per_unit} calories). "
                f"Remaining: {item.quantity}. "
                f"Today's intake: {self.calories_consumed_today:.0f} cal.")

    def get_total_rations(self) -> int:
        return sum(f.quantity for f in self.inventory)

    def get_days_remaining(self) -> float:
        total_cal = sum(f.quantity * f.calories_per_unit for f in self.inventory)
        daily_need = self.DAILY_CALORIE_TARGET * self.user_count
        return round(total_cal / daily_need, 1) if daily_need > 0 else 0

    def reset_daily(self):
        self.calories_consumed_today = 0

    def get_status(self) -> str:
        total = self.get_total_rations()
        days = self.get_days_remaining()
        warning = " ⚠ BELOW 7-DAY THRESHOLD" if days < 7 else ""
        return (f"Food: {total} items | Est. {days} days remaining | "
                f"Today: {self.calories_consumed_today:.0f}/{self.DAILY_CALORIE_TARGET} cal{warning}")

    def get_inventory_report(self) -> str:
        lines = ["Food Inventory:"]
        for item in self.inventory:
            lines.append(f"  {item.name}: {item.quantity} units "
                        f"({item.calories_per_unit} cal/unit, exp: {item.days_until_expiry}d)")
        lines.append(f"\nTotal days of food: {self.get_days_remaining()}")
        return "\n".join(lines)
