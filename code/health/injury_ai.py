"""
================================================================================
AUREXIS HEALTH — Injury AI
================================================================================
Diagnoses injuries from descriptions and vital signs:
  - Bleeding assessment (severity, location)
  - Fracture detection indicators
  - Burn classification (1st-3rd degree)
  - Crush injury protocols
  - Triage priority assignment
================================================================================
"""

from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum, auto


class InjuryType(Enum):
    LACERATION = auto()
    FRACTURE = auto()
    BURN_FIRST_DEGREE = auto()
    BURN_SECOND_DEGREE = auto()
    BURN_THIRD_DEGREE = auto()
    CRUSH_INJURY = auto()
    CONCUSSION = auto()
    SPRAIN = auto()
    INTERNAL_BLEEDING = auto()
    UNKNOWN = auto()


class TriagePriority(Enum):
    GREEN = "Non-urgent (minor)"
    YELLOW = "Delayed (moderate)"
    RED = "Immediate (critical)"
    BLACK = "Expectant (survivability unlikely)"


@dataclass
class InjuryDiagnosis:
    injury_type: InjuryType
    severity: float  # 0.0 to 1.0
    location: str
    triage: TriagePriority
    treatment_steps: List[str]
    requires_medkit: bool
    bleeding_rate: str  # NONE, MINOR, MODERATE, SEVERE
    immobilize: bool


class InjuryAI:
    """Diagnoses injuries and recommends treatment priority."""

    # Keyword-to-injury mapping
    INJURY_INDICATORS = {
        InjuryType.LACERATION: ["cut", "laceration", "bleeding", "slash", "gash", "wound"],
        InjuryType.FRACTURE: ["broken", "fracture", "snap", "bone", "crack"],
        InjuryType.BURN_FIRST_DEGREE: ["sunburn", "mild burn", "red skin", "slight burn"],
        InjuryType.BURN_SECOND_DEGREE: ["blister", "burn", "scalded", "boiling"],
        InjuryType.BURN_THIRD_DEGREE: ["charred", "severe burn", "white skin", "deep burn"],
        InjuryType.CRUSH_INJURY: ["crush", "pinned", "trapped", "debris", "collapsed"],
        InjuryType.CONCUSSION: ["head", "dizzy", "concussion", "blurry", "ringing"],
        InjuryType.SPRAIN: ["twisted", "sprain", "swollen", "ankle", "wrist"],
        InjuryType.INTERNAL_BLEEDING: ["internal", "coughing blood", "bruise deep", "abdomen pain"],
    }

    def __init__(self):
        self.active_injuries: List[InjuryDiagnosis] = []

    def diagnose(self, description: str, heart_rate: float = 75,
                 spo2: float = 98, body_location: str = "unknown") -> InjuryDiagnosis:
        """Diagnose injury from description and vitals."""
        desc_lower = description.lower()
        injury_type = InjuryType.UNKNOWN
        best_match_count = 0

        for itype, keywords in self.INJURY_INDICATORS.items():
            matches = sum(1 for kw in keywords if kw in desc_lower)
            if matches > best_match_count:
                best_match_count = matches
                injury_type = itype

        # Assess severity from vitals
        severity = 0.3
        if heart_rate > 120:
            severity += 0.2
        if heart_rate > 150:
            severity += 0.2
        if spo2 < 92:
            severity += 0.2
        if spo2 < 85:
            severity += 0.2

        severity = min(1.0, severity)

        # Triage
        if severity >= 0.8:
            triage = TriagePriority.RED
        elif severity >= 0.5:
            triage = TriagePriority.YELLOW
        else:
            triage = TriagePriority.GREEN

        # Treatment steps
        treatment = self._get_treatment(injury_type, severity)

        # Bleeding rate
        bleeding = "NONE"
        if injury_type in (InjuryType.LACERATION, InjuryType.INTERNAL_BLEEDING):
            bleeding = "SEVERE" if severity > 0.7 else "MODERATE" if severity > 0.4 else "MINOR"

        diagnosis = InjuryDiagnosis(
            injury_type=injury_type,
            severity=round(severity, 3),
            location=body_location,
            triage=triage,
            treatment_steps=treatment,
            requires_medkit=severity > 0.3,
            bleeding_rate=bleeding,
            immobilize=injury_type in (InjuryType.FRACTURE, InjuryType.SPRAIN, InjuryType.CRUSH_INJURY),
        )

        self.active_injuries.append(diagnosis)
        return diagnosis

    def _get_treatment(self, injury_type: InjuryType, severity: float) -> List[str]:
        """Generate treatment steps."""
        treatments = {
            InjuryType.LACERATION: [
                "Apply direct pressure to stop bleeding",
                "Clean wound with antiseptic",
                "Apply sterile bandage",
                "Monitor for infection signs",
            ],
            InjuryType.FRACTURE: [
                "Immobilize the affected area — do NOT attempt to realign",
                "Apply cold compress to reduce swelling",
                "Administer pain relief if available",
                "Splint the injury for stability",
            ],
            InjuryType.BURN_SECOND_DEGREE: [
                "Cool the burn with clean water (10-20 min)",
                "Do NOT pop blisters",
                "Apply burn cream from MedKit",
                "Cover loosely with sterile dressing",
            ],
            InjuryType.BURN_THIRD_DEGREE: [
                "DO NOT apply water or ointment",
                "Cover loosely with sterile, non-stick dressing",
                "Elevate the burned area above heart level",
                "PRIORITY: Seek advanced medical care immediately",
            ],
            InjuryType.CRUSH_INJURY: [
                "Do NOT remove debris rapidly — risk of crush syndrome",
                "Monitor for compartment syndrome",
                "Prepare IV fluids if available",
                "Contact rescue immediately",
            ],
            InjuryType.CONCUSSION: [
                "Keep user awake and alert",
                "Monitor pupil response every 15 minutes",
                "Restrict physical activity",
                "Watch for vomiting or loss of consciousness",
            ],
        }
        return treatments.get(injury_type, [
            "Assess injury visually",
            "Apply first aid from MedKit",
            "Monitor vital signs",
        ])

    def get_most_critical(self) -> Optional[InjuryDiagnosis]:
        if not self.active_injuries:
            return None
        return max(self.active_injuries, key=lambda i: i.severity)

    def get_summary(self) -> str:
        if not self.active_injuries:
            return "No active injuries recorded."
        lines = []
        for i, inj in enumerate(self.active_injuries, 1):
            lines.append(f"  {i}. {inj.injury_type.name} ({inj.location}) — "
                        f"Severity: {inj.severity:.0%} — Triage: {inj.triage.name}")
        return "Active injuries:\n" + "\n".join(lines)
