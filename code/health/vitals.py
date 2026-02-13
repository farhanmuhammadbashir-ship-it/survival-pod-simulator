"""
================================================================================
AUREXIS HEALTH — Vitals Monitor
================================================================================
Continuous monitoring of human vital signs:
  - Heart rate, SpO2, blood pressure, body temperature
  - Anomaly detection with trend analysis
  - Alert thresholds with auto-escalation
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import List, Optional, Dict


@dataclass
class VitalReading:
    heart_rate: float = 75.0
    spo2: float = 98.0
    systolic_bp: float = 120.0
    diastolic_bp: float = 80.0
    body_temp_c: float = 37.0
    respiratory_rate: float = 16.0
    stress_index: float = 0.2
    timestamp: float = field(default_factory=time.time)


@dataclass
class VitalAlert:
    parameter: str
    value: float
    threshold: str
    severity: str  # INFO, WARNING, CRITICAL
    message: str


class VitalsMonitor:
    """Continuous vital signs monitoring with anomaly detection."""

    THRESHOLDS = {
        "heart_rate": {"low": 50, "high": 120, "critical_low": 40, "critical_high": 160},
        "spo2": {"low": 92, "critical_low": 85},
        "systolic_bp": {"high": 160, "critical_high": 200, "low": 80, "critical_low": 70},
        "body_temp_c": {"high": 38.5, "critical_high": 40.0, "low": 35.0, "critical_low": 33.0},
        "respiratory_rate": {"high": 25, "critical_high": 35, "low": 10, "critical_low": 6},
    }

    def __init__(self):
        self.current: Dict[str, VitalReading] = {}
        self.history: Dict[str, List[VitalReading]] = {}

    def record(self, user_id: str, **kwargs) -> List[VitalAlert]:
        """Record vital readings and check for anomalies."""
        reading = self.current.get(user_id, VitalReading())
        for key, val in kwargs.items():
            if hasattr(reading, key):
                setattr(reading, key, val)
        reading.timestamp = time.time()

        # Calculate stress index from heart rate and respiratory rate
        reading.stress_index = round(min(1.0, max(0.0,
            (reading.heart_rate - 60) / 100 + (reading.respiratory_rate - 14) / 30
        )) / 2, 3)

        self.current[user_id] = reading
        self.history.setdefault(user_id, []).append(VitalReading(**vars(reading)))

        # Keep last 100 readings
        self.history[user_id] = self.history[user_id][-100:]

        return self._check_alerts(user_id, reading)

    def _check_alerts(self, user_id: str, reading: VitalReading) -> List[VitalAlert]:
        """Check all vitals against thresholds."""
        alerts = []

        for param, limits in self.THRESHOLDS.items():
            value = getattr(reading, param, None)
            if value is None:
                continue

            if "critical_high" in limits and value >= limits["critical_high"]:
                alerts.append(VitalAlert(param, value, "critical_high", "CRITICAL",
                    f"CRITICAL: {param} at {value} (max safe: {limits['critical_high']})"))
            elif "high" in limits and value >= limits["high"]:
                alerts.append(VitalAlert(param, value, "high", "WARNING",
                    f"WARNING: {param} elevated at {value}"))
            elif "critical_low" in limits and value <= limits["critical_low"]:
                alerts.append(VitalAlert(param, value, "critical_low", "CRITICAL",
                    f"CRITICAL: {param} dangerously low at {value}"))
            elif "low" in limits and value <= limits["low"]:
                alerts.append(VitalAlert(param, value, "low", "WARNING",
                    f"WARNING: {param} low at {value}"))

        return alerts

    def get_reading(self, user_id: str) -> Optional[VitalReading]:
        return self.current.get(user_id)

    def get_status(self, user_id: str) -> str:
        r = self.current.get(user_id)
        if not r:
            return "No vital data available."
        return (f"HR: {r.heart_rate:.0f} BPM | SpO2: {r.spo2:.0f}% | "
                f"BP: {r.systolic_bp:.0f}/{r.diastolic_bp:.0f} | "
                f"Temp: {r.body_temp_c:.1f}°C | RR: {r.respiratory_rate:.0f}")
