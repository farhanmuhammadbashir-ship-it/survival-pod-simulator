"""
================================================================================
AUREXIS CORE — Survival Planner
================================================================================
Multi-horizon survival planner:
  - IMMEDIATE (next 5 minutes): react to active threats
  - SHORT-TERM (next 6 hours): optimize resource usage
  - LONG-TERM (next 7-30 days): rationing, rescue probability

Generates structured action plans with priorities and fallbacks.
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum, auto


class PlanHorizon(Enum):
    IMMEDIATE = "0-5min"
    SHORT_TERM = "0-6hr"
    LONG_TERM = "1-30day"


class ActionPriority(Enum):
    CRITICAL = 0
    HIGH = 1
    MEDIUM = 2
    LOW = 3


@dataclass
class PlannedAction:
    """A single planned action."""
    action: str
    priority: ActionPriority
    horizon: PlanHorizon
    target_system: str  # e.g. "life_support", "rescue", "security"
    reasoning: str
    fallback: Optional[str] = None
    estimated_duration_seconds: float = 0.0
    auto_execute: bool = False  # If True, execute without human approval


@dataclass
class SurvivalPlan:
    """Complete survival plan across all horizons."""
    immediate_actions: List[PlannedAction]
    short_term_actions: List[PlannedAction]
    long_term_actions: List[PlannedAction]
    overall_survival_probability: float  # 0.0 to 1.0
    summary: str
    timestamp: float = field(default_factory=time.time)


class SurvivalPlanner:
    """
    Generates multi-horizon survival plans based on world state.
    """

    def __init__(self):
        self.current_plan: Optional[SurvivalPlan] = None
        self.plan_history: List[SurvivalPlan] = []

    def generate_plan(self, danger_score: float, threats: list,
                      resources: dict, user_conscious: bool,
                      reasoning_log: list, user_count: int = 1) -> SurvivalPlan:
        """
        Generate a comprehensive survival plan.

        Args:
            danger_score: Current overall danger (0.0-1.0)
            threats: List of active Threat objects
            resources: Dict with food_rations, water_liters, medkits, battery_percent
            user_conscious: Whether the user is responsive
            reasoning_log: Causal reasoning from WorldModel
            user_count: Number of users in the pod
        """
        immediate = []
        short_term = []
        long_term = []

        # --- IMMEDIATE ACTIONS (based on threats) ---
        for threat in threats:
            sev = threat.severity.name if hasattr(threat.severity, 'name') else str(threat.severity)

            if sev in ("CRITICAL", "LETHAL"):
                action = self._get_emergency_response(threat)
                immediate.append(action)
            elif sev in ("MODERATE", "HIGH"):
                action = self._get_alert_response(threat)
                immediate.append(action)

        # If user is unconscious, add autonomous control action
        if not user_conscious:
            immediate.append(PlannedAction(
                action="ACTIVATE_FULL_AUTONOMOUS_MODE",
                priority=ActionPriority.CRITICAL,
                horizon=PlanHorizon.IMMEDIATE,
                target_system="autonomy",
                reasoning="User is unresponsive. AI must assume full control.",
                auto_execute=True,
            ))
            immediate.append(PlannedAction(
                action="BROADCAST_DISTRESS_SIGNAL",
                priority=ActionPriority.CRITICAL,
                horizon=PlanHorizon.IMMEDIATE,
                target_system="rescue",
                reasoning="Unconscious user requires external rescue.",
                auto_execute=True,
            ))

        # --- SHORT-TERM ACTIONS (resource optimization) ---
        food = resources.get("food_rations", 30)
        water = resources.get("water_liters", 100)
        battery = resources.get("battery_percent", 100)

        daily_food = max(1, 3 * user_count)
        daily_water = max(1, 2 * user_count)
        food_days = food / daily_food if daily_food > 0 else 0
        water_days = water / daily_water if daily_water > 0 else 0

        if food_days < 7:
            short_term.append(PlannedAction(
                action="ENFORCE_STRICT_RATIONING",
                priority=ActionPriority.HIGH,
                horizon=PlanHorizon.SHORT_TERM,
                target_system="survival",
                reasoning=f"Food supplies last ~{food_days:.0f} days. Rationing required.",
                fallback="Switch to emergency ration mode (1 meal/day).",
            ))

        if water_days < 7:
            short_term.append(PlannedAction(
                action="ACTIVATE_WATER_RECYCLING",
                priority=ActionPriority.HIGH,
                horizon=PlanHorizon.SHORT_TERM,
                target_system="survival",
                reasoning=f"Water supplies last ~{water_days:.0f} days. Recycling critical.",
            ))

        if battery < 30:
            short_term.append(PlannedAction(
                action="REDUCE_NON_ESSENTIAL_SYSTEMS",
                priority=ActionPriority.MEDIUM,
                horizon=PlanHorizon.SHORT_TERM,
                target_system="power",
                reasoning=f"Battery at {battery:.0f}%. Shutting down non-essential systems.",
            ))

        if danger_score > 0.3:
            short_term.append(PlannedAction(
                action="SCHEDULE_RESCUE_CHECK_IN",
                priority=ActionPriority.MEDIUM,
                horizon=PlanHorizon.SHORT_TERM,
                target_system="rescue",
                reasoning="Elevated danger — periodic rescue signal recommended.",
            ))

        # --- LONG-TERM ACTIONS ---
        long_term.append(PlannedAction(
            action="MONITOR_SUPPLY_TRENDS",
            priority=ActionPriority.LOW,
            horizon=PlanHorizon.LONG_TERM,
            target_system="survival",
            reasoning=f"Projected supplies: {food_days:.0f} days food, {water_days:.0f} days water.",
        ))

        if danger_score < 0.2:
            long_term.append(PlannedAction(
                action="MAINTAIN_MORALE_ACTIVITIES",
                priority=ActionPriority.LOW,
                horizon=PlanHorizon.LONG_TERM,
                target_system="entertainment",
                reasoning="Low danger — maintain mental health through scheduled activities.",
            ))

        # --- SURVIVAL PROBABILITY ---
        survival_prob = self._estimate_survival(danger_score, food_days, water_days,
                                                  battery, user_conscious)

        # --- SUMMARY ---
        summary = self._build_summary(immediate, short_term, long_term,
                                       survival_prob, danger_score)

        plan = SurvivalPlan(
            immediate_actions=sorted(immediate, key=lambda a: a.priority.value),
            short_term_actions=sorted(short_term, key=lambda a: a.priority.value),
            long_term_actions=long_term,
            overall_survival_probability=round(survival_prob, 3),
            summary=summary,
        )

        self.current_plan = plan
        self.plan_history.append(plan)
        return plan

    def _get_emergency_response(self, threat) -> PlannedAction:
        """Generate immediate emergency response for a critical threat."""
        threat_name = threat.threat_type.name if hasattr(threat.threat_type, 'name') else str(threat.threat_type)

        response_map = {
            "FIRE": ("DEPLOY_FIRE_SUPPRESSION + SEAL_COMPARTMENT", "life_support"),
            "RADIATION": ("ACTIVATE_RADIATION_SHIELDING + SEAL_VENTS", "environment"),
            "HYPOXIA": ("INJECT_EMERGENCY_O2 + REDUCE_ACTIVITY", "life_support"),
            "HYPOTHERMIA": ("ACTIVATE_HEATING + DEPLOY_THERMAL_BLANKETS", "environment"),
            "HYPERTHERMIA": ("INCREASE_COOLING + REDUCE_INSULATION", "environment"),
            "PRESSURE": ("REINFORCE_HULL + ACTIVATE_EMERGENCY_BALLAST", "structural"),
            "FLOOD": ("SEAL_BREACH + ACTIVATE_PUMPS + DEPLOY_BUOYANCY", "structural"),
            "LAVA": ("MAXIMIZE_INSULATION + EMERGENCY_COOLING", "environment"),
            "STRUCTURAL": ("EMERGENCY_HULL_REPAIR + SEAL_SECTIONS", "structural"),
        }

        action_text, target = response_map.get(threat_name, ("HOLD_SAFETY_PROTOCOLS", "general"))

        return PlannedAction(
            action=action_text,
            priority=ActionPriority.CRITICAL,
            horizon=PlanHorizon.IMMEDIATE,
            target_system=target,
            reasoning=threat.description,
            auto_execute=True,
        )

    def _get_alert_response(self, threat) -> PlannedAction:
        """Generate alert-level response for moderate threats."""
        return PlannedAction(
            action=f"MONITOR_{threat.threat_type.name}_CLOSELY",
            priority=ActionPriority.MEDIUM,
            horizon=PlanHorizon.IMMEDIATE,
            target_system="monitoring",
            reasoning=threat.description,
            auto_execute=False,
        )

    def _estimate_survival(self, danger: float, food_days: float,
                           water_days: float, battery: float,
                           conscious: bool) -> float:
        """Estimate survival probability."""
        base = 0.95

        # Danger penalty
        base -= danger * 0.4

        # Supply penalties
        if food_days < 3:
            base -= 0.3
        elif food_days < 7:
            base -= 0.1

        if water_days < 3:
            base -= 0.35
        elif water_days < 7:
            base -= 0.15

        if battery < 10:
            base -= 0.2

        if not conscious:
            base -= 0.15

        return max(0.0, min(1.0, base))

    def _build_summary(self, immediate, short_term, long_term,
                        survival_prob, danger) -> str:
        """Build a human-readable plan summary."""
        parts = []
        if immediate:
            parts.append(f"{len(immediate)} immediate actions required.")
        if short_term:
            parts.append(f"{len(short_term)} short-term optimizations planned.")
        parts.append(f"Estimated survival probability: {survival_prob*100:.0f}%.")

        if danger >= 0.8:
            parts.append("DANGER LEVEL: CRITICAL. Autonomous protocols active.")
        elif danger >= 0.5:
            parts.append("DANGER LEVEL: HIGH. Emergency protocols engaged.")

        return " ".join(parts)

    def get_auto_execute_actions(self) -> List[PlannedAction]:
        """Return only actions marked for auto-execution."""
        if not self.current_plan:
            return []
        return [a for a in self.current_plan.immediate_actions if a.auto_execute]
