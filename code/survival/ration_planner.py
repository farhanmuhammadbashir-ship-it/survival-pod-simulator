"""
================================================================================
AUREXIS SURVIVAL — Ration Planner
================================================================================
Calculates optimal daily rations based on user count, activity level,
and remaining supplies. Adjusts automatically as conditions change.
================================================================================
"""

from dataclasses import dataclass
from typing import List


@dataclass
class RationPlan:
    meals_per_day: int
    calories_per_meal: int
    water_liters_per_day: float
    rationing_level: str  # NORMAL, REDUCED, MINIMAL, EMERGENCY
    days_sustainable: float
    notes: str


class RationPlanner:
    """Calculates sustainable ration plans."""

    ACTIVITY_MULTIPLIERS = {
        "resting": 0.7,
        "light": 1.0,
        "moderate": 1.3,
        "heavy": 1.6,
    }

    def plan(self, food_items_count: int, food_total_calories: int,
             water_liters: float, user_count: int,
             activity_level: str = "light",
             target_days: int = 30) -> RationPlan:
        """Calculate optimal ration plan."""
        multiplier = self.ACTIVITY_MULTIPLIERS.get(activity_level, 1.0)
        daily_cal_need = 2000 * multiplier * user_count
        daily_water_need = 2.0 * user_count

        # How many days can we sustain?
        if daily_cal_need > 0:
            days_by_food = food_total_calories / daily_cal_need
        else:
            days_by_food = 999

        if daily_water_need > 0:
            days_by_water = water_liters / (daily_water_need * 0.15)  # With recycling
        else:
            days_by_water = 999

        days_sustainable = min(days_by_food, days_by_water)

        # Determine rationing level
        if days_sustainable >= target_days:
            level = "NORMAL"
            meals = 3
            cal_per_meal = int(daily_cal_need / 3)
            water_per_day = 2.0 * user_count
        elif days_sustainable >= target_days * 0.7:
            level = "REDUCED"
            meals = 2
            cal_per_meal = int(daily_cal_need * 0.8 / 2)
            water_per_day = 1.5 * user_count
        elif days_sustainable >= target_days * 0.4:
            level = "MINIMAL"
            meals = 2
            cal_per_meal = int(daily_cal_need * 0.6 / 2)
            water_per_day = 1.2 * user_count
        else:
            level = "EMERGENCY"
            meals = 1
            cal_per_meal = int(daily_cal_need * 0.5)
            water_per_day = 1.0 * user_count

        notes = f"Plan for {user_count} users, {activity_level} activity."
        if level == "EMERGENCY":
            notes += " ⚠ EMERGENCY RATIONING — Prioritize rescue signal."

        return RationPlan(
            meals_per_day=meals,
            calories_per_meal=cal_per_meal,
            water_liters_per_day=round(water_per_day, 1),
            rationing_level=level,
            days_sustainable=round(days_sustainable, 1),
            notes=notes,
        )

    def get_plan_summary(self, plan: RationPlan) -> str:
        return (f"Ration Level: {plan.rationing_level} | "
                f"{plan.meals_per_day} meals/day ({plan.calories_per_meal} cal each) | "
                f"Water: {plan.water_liters_per_day}L/day | "
                f"Sustainable for: {plan.days_sustainable} days")
