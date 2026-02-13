"""
================================================================================
AUREXIS HEALTH — Medical AI
================================================================================
Treatment plan generator:
  - Allocates medkits based on injury severity
  - Tracks treatment history
  - Manages drug interaction warnings (simulated)
  - Monitors recovery progress
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import List, Optional, Dict


@dataclass
class TreatmentPlan:
    user_id: str
    diagnosis: str
    treatments_applied: List[str] = field(default_factory=list)
    medkits_used: int = 0
    recovery_percent: float = 0.0
    follow_up_hours: float = 4.0
    pain_level: float = 0.5  # 0-1
    timestamp: float = field(default_factory=time.time)


class MedicalAI:
    """Treatment planning and medical resource management."""

    def __init__(self, medkit_count: int = 5):
        self.medkits_available = medkit_count
        self.treatment_plans: Dict[str, TreatmentPlan] = {}
        self.treatment_log: List[str] = []

    def create_treatment(self, user_id: str, diagnosis: str,
                         severity: float) -> TreatmentPlan:
        """Create a treatment plan based on diagnosis."""
        plan = TreatmentPlan(user_id=user_id, diagnosis=diagnosis)

        # Determine treatments
        if severity >= 0.7:
            plan.treatments_applied = [
                "Administer emergency pain relief",
                "Apply pressure bandage",
                "Begin IV fluid replacement (simulated)",
                "Continuous vital monitoring",
            ]
            plan.medkits_used = 2
            plan.follow_up_hours = 1.0
        elif severity >= 0.4:
            plan.treatments_applied = [
                "Administer mild pain relief",
                "Clean and dress wound",
                "Apply antiseptic",
            ]
            plan.medkits_used = 1
            plan.follow_up_hours = 4.0
        else:
            plan.treatments_applied = [
                "Clean area with antiseptic wipe",
                "Apply bandage",
            ]
            plan.medkits_used = 0
            plan.follow_up_hours = 8.0

        # Allocate medkits
        used = min(plan.medkits_used, self.medkits_available)
        self.medkits_available -= used
        plan.medkits_used = used
        plan.pain_level = severity * 0.7

        self.treatment_plans[user_id] = plan
        self.treatment_log.append(
            f"[{time.strftime('%H:%M')}] {user_id}: {diagnosis} — "
            f"Used {used} medkits, {len(plan.treatments_applied)} treatments"
        )
        return plan

    def update_recovery(self, user_id: str, hours_elapsed: float) -> Optional[TreatmentPlan]:
        """Update recovery progress."""
        plan = self.treatment_plans.get(user_id)
        if not plan:
            return None

        # Simple recovery model — 10% per hour for mild, 3% for severe
        rate = 10 if plan.pain_level < 0.4 else 3
        plan.recovery_percent = min(100.0, plan.recovery_percent + rate * hours_elapsed)
        plan.pain_level = max(0.0, plan.pain_level - 0.05 * hours_elapsed)
        return plan

    def get_medkit_status(self) -> str:
        return f"Medical supplies: {self.medkits_available} MedKits remaining."

    def can_treat(self) -> bool:
        return self.medkits_available > 0

    def add_medkits(self, count: int):
        self.medkits_available += count

    def get_treatment_summary(self, user_id: str) -> str:
        plan = self.treatment_plans.get(user_id)
        if not plan:
            return "No active treatment plan."
        return (f"Diagnosis: {plan.diagnosis}\n"
                f"Treatments: {', '.join(plan.treatments_applied)}\n"
                f"Recovery: {plan.recovery_percent:.0f}% | Pain: {plan.pain_level:.0%}\n"
                f"Next follow-up in: {plan.follow_up_hours:.0f}h")
