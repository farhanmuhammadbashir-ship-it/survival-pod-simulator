"""
================================================================================
AUREXIS CORE — World Model
================================================================================
Maintains a unified understanding of the entire survival situation:
  - Environment state (temp, pressure, radiation, etc.)
  - User state (health, consciousness, panic level)
  - Resource levels (food, water, medkits, power)
  - Active threats and their severity
  - Causal reasoning: "radiation rising + user silent → lockdown"

The World Model is the SINGLE SOURCE OF TRUTH for all AI decisions.
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum, auto


class ThreatType(Enum):
    NONE = auto()
    FIRE = auto()
    RADIATION = auto()
    PRESSURE = auto()
    HYPOXIA = auto()
    HYPOTHERMIA = auto()
    HYPERTHERMIA = auto()
    FLOOD = auto()
    LAVA = auto()
    STRUCTURAL = auto()


class ThreatSeverity(Enum):
    CLEAR = 0
    LOW = 1
    MODERATE = 2
    HIGH = 3
    CRITICAL = 4
    LETHAL = 5


@dataclass
class Threat:
    """An active or potential threat."""
    threat_type: ThreatType
    severity: ThreatSeverity
    description: str
    time_to_critical_seconds: float = float('inf')
    auto_response_triggered: bool = False


@dataclass
class EnvironmentState:
    """Current environment snapshot."""
    temperature_c: float = 22.0
    external_temp_c: float = 15.0
    oxygen_percent: float = 21.0
    co2_ppm: float = 400.0
    pressure_hpa: float = 1013.0
    radiation_msv: float = 0.05
    humidity_percent: float = 45.0
    hull_integrity: float = 100.0
    fire_detected: bool = False
    water_breach: bool = False


@dataclass
class ResourceState:
    """Current resource levels."""
    food_rations: int = 30
    water_liters: float = 100.0
    medkits: int = 5
    battery_percent: float = 98.0
    oxygen_reserve_hours: float = 720.0  # 30 days
    fuel_percent: float = 100.0


@dataclass
class WorldSnapshot:
    """Complete world state at a point in time."""
    environment: EnvironmentState
    resources: ResourceState
    active_threats: List[Threat]
    system_mode: str  # NORMAL, ALERT, EMERGENCY, AUTONOMOUS
    overall_danger_score: float  # 0.0 to 1.0
    causal_reasoning: List[str]
    timestamp: float = field(default_factory=time.time)


class WorldModel:
    """
    The AI's understanding of the world.
    Aggregates all sensor data, infers threats, and reasons about causality.
    """

    # Thresholds for threat detection
    THRESHOLDS = {
        "oxygen_low": 19.5,
        "oxygen_critical": 16.0,
        "temp_high": 40.0,
        "temp_critical": 55.0,
        "temp_low": 8.0,
        "temp_freezing": 0.0,
        "radiation_high": 20.0,
        "radiation_critical": 100.0,
        "radiation_lethal": 500.0,
        "pressure_high": 1500.0,
        "pressure_critical": 2500.0,
        "co2_high": 2000.0,
        "co2_critical": 5000.0,
        "hull_warning": 85.0,
        "hull_critical": 60.0,
    }

    def __init__(self):
        self.environment = EnvironmentState()
        self.resources = ResourceState()
        self.active_threats: List[Threat] = []
        self.system_mode = "NORMAL"
        self.reasoning_log: List[str] = []
        self.history: List[WorldSnapshot] = []

    def update_environment(self, **kwargs):
        """Update environment parameters."""
        for key, value in kwargs.items():
            if hasattr(self.environment, key):
                setattr(self.environment, key, value)

    def update_resources(self, **kwargs):
        """Update resource levels."""
        for key, value in kwargs.items():
            if hasattr(self.resources, key):
                setattr(self.resources, key, value)

    def assess(self, user_conscious: bool = True,
               user_panic_score: float = 0.0,
               silence_duration: float = 0.0) -> WorldSnapshot:
        """
        Run full world assessment.
        Detects threats, reasons about causality, and determines system mode.
        """
        self.active_threats = []
        self.reasoning_log = []
        env = self.environment

        # --- THREAT DETECTION ---

        # Oxygen
        if env.oxygen_percent < self.THRESHOLDS["oxygen_critical"]:
            self._add_threat(ThreatType.HYPOXIA, ThreatSeverity.CRITICAL,
                             f"Oxygen at {env.oxygen_percent}% — CRITICAL HYPOXIA",
                             time_to_critical=120.0)
        elif env.oxygen_percent < self.THRESHOLDS["oxygen_low"]:
            self._add_threat(ThreatType.HYPOXIA, ThreatSeverity.MODERATE,
                             f"Oxygen at {env.oxygen_percent}% — below safe threshold")

        # Temperature — high
        if env.temperature_c > self.THRESHOLDS["temp_critical"]:
            self._add_threat(ThreatType.HYPERTHERMIA, ThreatSeverity.CRITICAL,
                             f"Internal temp {env.temperature_c}°C — CRITICAL HEAT",
                             time_to_critical=180.0)
        elif env.temperature_c > self.THRESHOLDS["temp_high"]:
            self._add_threat(ThreatType.HYPERTHERMIA, ThreatSeverity.MODERATE,
                             f"Internal temp {env.temperature_c}°C — elevated")

        # Temperature — low
        if env.temperature_c < self.THRESHOLDS["temp_freezing"]:
            self._add_threat(ThreatType.HYPOTHERMIA, ThreatSeverity.CRITICAL,
                             f"Internal temp {env.temperature_c}°C — FREEZING",
                             time_to_critical=300.0)
        elif env.temperature_c < self.THRESHOLDS["temp_low"]:
            self._add_threat(ThreatType.HYPOTHERMIA, ThreatSeverity.MODERATE,
                             f"Internal temp {env.temperature_c}°C — cold risk")

        # Radiation
        if env.radiation_msv > self.THRESHOLDS["radiation_lethal"]:
            self._add_threat(ThreatType.RADIATION, ThreatSeverity.LETHAL,
                             f"Radiation {env.radiation_msv} mSv — LETHAL EXPOSURE",
                             time_to_critical=60.0)
        elif env.radiation_msv > self.THRESHOLDS["radiation_critical"]:
            self._add_threat(ThreatType.RADIATION, ThreatSeverity.CRITICAL,
                             f"Radiation {env.radiation_msv} mSv — critical exposure")
        elif env.radiation_msv > self.THRESHOLDS["radiation_high"]:
            self._add_threat(ThreatType.RADIATION, ThreatSeverity.MODERATE,
                             f"Radiation {env.radiation_msv} mSv — elevated")

        # Pressure
        if env.pressure_hpa > self.THRESHOLDS["pressure_critical"]:
            self._add_threat(ThreatType.PRESSURE, ThreatSeverity.CRITICAL,
                             f"Pressure {env.pressure_hpa} hPa — STRUCTURAL RISK",
                             time_to_critical=240.0)
        elif env.pressure_hpa > self.THRESHOLDS["pressure_high"]:
            self._add_threat(ThreatType.PRESSURE, ThreatSeverity.MODERATE,
                             f"Pressure {env.pressure_hpa} hPa — elevated")

        # Fire
        if env.fire_detected:
            self._add_threat(ThreatType.FIRE, ThreatSeverity.CRITICAL,
                             "Active fire detected inside pod",
                             time_to_critical=120.0)

        # Water breach
        if env.water_breach:
            self._add_threat(ThreatType.FLOOD, ThreatSeverity.CRITICAL,
                             "Water breach detected — hull compromised",
                             time_to_critical=180.0)

        # Hull
        if env.hull_integrity < self.THRESHOLDS["hull_critical"]:
            self._add_threat(ThreatType.STRUCTURAL, ThreatSeverity.CRITICAL,
                             f"Hull integrity at {env.hull_integrity}% — failure imminent")
        elif env.hull_integrity < self.THRESHOLDS["hull_warning"]:
            self._add_threat(ThreatType.STRUCTURAL, ThreatSeverity.MODERATE,
                             f"Hull integrity at {env.hull_integrity}% — monitor closely")

        # --- CAUSAL REASONING ---
        if any(t.threat_type == ThreatType.RADIATION for t in self.active_threats) and not user_conscious:
            self.reasoning_log.append("Radiation rising + user unresponsive → AUTONOMOUS LOCKDOWN recommended")

        if any(t.threat_type == ThreatType.FIRE for t in self.active_threats) and env.oxygen_percent < 19.5:
            self.reasoning_log.append("Fire + low oxygen → compound suffocation risk → seal compartment")

        if user_panic_score > 0.6 and len(self.active_threats) > 0:
            self.reasoning_log.append("User in panic + active threat → suppress non-critical alarms")

        if silence_duration > 120 and len(self.active_threats) > 0:
            self.reasoning_log.append("Prolonged silence during threat → user may be incapacitated")

        if self.resources.food_rations <= 7:
            self.reasoning_log.append(f"Food reserves at {self.resources.food_rations} — below 7-day threshold")

        if self.resources.water_liters <= 14:
            self.reasoning_log.append(f"Water reserves at {self.resources.water_liters}L — critical hydration risk")

        # --- SYSTEM MODE ---
        danger = self._calculate_danger_score()
        if danger >= 0.8 or not user_conscious:
            self.system_mode = "AUTONOMOUS"
        elif danger >= 0.5:
            self.system_mode = "EMERGENCY"
        elif danger >= 0.2:
            self.system_mode = "ALERT"
        else:
            self.system_mode = "NORMAL"

        snapshot = WorldSnapshot(
            environment=EnvironmentState(**vars(self.environment)),
            resources=ResourceState(**vars(self.resources)),
            active_threats=list(self.active_threats),
            system_mode=self.system_mode,
            overall_danger_score=round(danger, 3),
            causal_reasoning=list(self.reasoning_log),
        )
        self.history.append(snapshot)
        return snapshot

    def _add_threat(self, threat_type: ThreatType, severity: ThreatSeverity,
                    description: str, time_to_critical: float = float('inf')):
        self.active_threats.append(Threat(
            threat_type=threat_type,
            severity=severity,
            description=description,
            time_to_critical_seconds=time_to_critical,
        ))

    def _calculate_danger_score(self) -> float:
        """Calculate overall danger score from active threats."""
        if not self.active_threats:
            return 0.0
        severity_weights = {
            ThreatSeverity.CLEAR: 0.0,
            ThreatSeverity.LOW: 0.1,
            ThreatSeverity.MODERATE: 0.3,
            ThreatSeverity.HIGH: 0.5,
            ThreatSeverity.CRITICAL: 0.8,
            ThreatSeverity.LETHAL: 1.0,
        }
        max_severity = max(severity_weights[t.severity] for t in self.active_threats)
        count_bonus = min(0.2, len(self.active_threats) * 0.05)
        return min(1.0, max_severity + count_bonus)

    def get_threat_summary(self) -> str:
        """Human-readable threat summary."""
        if not self.active_threats:
            return "No active threats. All systems nominal."
        lines = [f"⚠ {t.severity.name}: {t.description}" for t in self.active_threats]
        return "\n".join(lines)
