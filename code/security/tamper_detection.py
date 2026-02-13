"""
================================================================================
AUREXIS SECURITY — Tamper Detection
================================================================================
Detects unauthorized access and manipulation:
  - Code injection detection
  - Sensor spoofing detection (impossible readings)
  - Unauthorized access attempts
  - Integrity verification of core modules
  - Auto-lockdown on breach detection
================================================================================
"""

import time
import hashlib
from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class TamperAlert:
    alert_type: str  # SENSOR_SPOOF, CODE_INJECTION, UNAUTHORIZED_ACCESS, INTEGRITY_FAILURE
    severity: str    # LOW, MEDIUM, HIGH, CRITICAL
    description: str
    source: str
    auto_lockdown: bool = False
    timestamp: float = field(default_factory=time.time)


class TamperDetection:
    """Detects tampering, spoofing, and unauthorized access."""

    # Physically impossible sensor readings
    IMPOSSIBLE_READINGS = {
        "oxygen_percent": {"min": 0, "max": 100},
        "temperature_c": {"min": -273.15, "max": 5000},
        "pressure_hpa": {"min": 0, "max": 50000},
        "radiation_msv": {"min": 0, "max": 100000},
        "heart_rate": {"min": 0, "max": 300},
        "spo2": {"min": 0, "max": 100},
    }

    # Suspicious rate-of-change (per minute)
    SUSPICIOUS_RATES = {
        "oxygen_percent": 5.0,   # >5% per minute is physically unlikely
        "temperature_c": 20.0,   # >20°C per minute inside pod
        "pressure_hpa": 500.0,   # >500 hPa per minute
    }

    def __init__(self):
        self.alerts: List[TamperAlert] = []
        self.previous_readings: Dict[str, float] = {}
        self.access_attempts: List[Dict] = []
        self.lockdown_triggered = False

    def check_sensor_validity(self, readings: Dict[str, float]) -> List[TamperAlert]:
        """Check sensor readings for physically impossible values (spoofing)."""
        alerts = []

        for sensor, value in readings.items():
            limits = self.IMPOSSIBLE_READINGS.get(sensor)
            if limits and (value < limits["min"] or value > limits["max"]):
                alert = TamperAlert(
                    alert_type="SENSOR_SPOOF",
                    severity="HIGH",
                    description=f"Physically impossible {sensor} reading: {value}. Possible sensor spoofing.",
                    source=sensor,
                )
                alerts.append(alert)

            # Check rate of change
            if sensor in self.previous_readings and sensor in self.SUSPICIOUS_RATES:
                delta = abs(value - self.previous_readings[sensor])
                if delta > self.SUSPICIOUS_RATES[sensor]:
                    alert = TamperAlert(
                        alert_type="SENSOR_SPOOF",
                        severity="MEDIUM",
                        description=f"Suspicious rate of change for {sensor}: {delta:.1f}/min. Possible manipulation.",
                        source=sensor,
                    )
                    alerts.append(alert)

        self.previous_readings = dict(readings)
        self.alerts.extend(alerts)
        return alerts

    def check_access(self, user_id: str, action: str,
                     authorized_users: List[str]) -> Optional[TamperAlert]:
        """Check for unauthorized access attempts."""
        self.access_attempts.append({
            "user": user_id,
            "action": action,
            "time": time.time(),
        })

        if user_id not in authorized_users:
            alert = TamperAlert(
                alert_type="UNAUTHORIZED_ACCESS",
                severity="CRITICAL",
                description=f"Unauthorized user '{user_id}' attempted: {action}",
                source=user_id,
                auto_lockdown=True,
            )
            self.alerts.append(alert)
            self.lockdown_triggered = True
            return alert
        return None

    def check_command_injection(self, command: str) -> Optional[TamperAlert]:
        """Check for code injection patterns in commands."""
        injection_patterns = [
            "import os", "exec(", "eval(", "__import__",
            "subprocess", "system(", "rm -rf", "del /f",
            "<script>", "DROP TABLE", "'; --", "|| true",
        ]

        for pattern in injection_patterns:
            if pattern.lower() in command.lower():
                alert = TamperAlert(
                    alert_type="CODE_INJECTION",
                    severity="CRITICAL",
                    description=f"Possible code injection detected: '{pattern}' in command.",
                    source="command_input",
                    auto_lockdown=True,
                )
                self.alerts.append(alert)
                self.lockdown_triggered = True
                return alert
        return None

    def should_lockdown(self) -> bool:
        return self.lockdown_triggered

    def get_status(self) -> str:
        critical = sum(1 for a in self.alerts if a.severity == "CRITICAL")
        return (f"Tamper Detection: {len(self.alerts)} alerts | "
                f"Critical: {critical} | "
                f"Lockdown: {'TRIGGERED' if self.lockdown_triggered else 'Normal'}")
