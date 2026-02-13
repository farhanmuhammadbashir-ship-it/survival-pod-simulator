"""
================================================================================
AUREXIS RESCUE — Satellite Link Manager
================================================================================
Manages satellite uplink/downlink for communication and rescue:
  - Signal quality monitoring
  - Redundant frequency management
  - Data packet transmission (location, health, environment)
  - Link persistence and retry logic
================================================================================
"""

import time
import random
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class SatelliteState:
    connected: bool = False
    signal_quality: float = 0.0  # 0-100%
    frequency_mhz: float = 406.0  # COSPAS-SARSAT emergency
    backup_frequency_mhz: float = 121.5  # Aviation emergency
    data_sent_packets: int = 0
    last_uplink_time: Optional[float] = None
    link_attempts: int = 0
    link_failures: int = 0
    satellite_name: str = "COSPAS-SARSAT"


class SatelliteLink:
    """Manages satellite communication for rescue coordination."""

    FREQUENCIES = {
        "emergency": 406.0,
        "aviation": 121.5,
        "maritime": 156.8,
        "military": 243.0,
    }

    def __init__(self):
        self.state = SatelliteState()
        self.transmission_log: List[str] = []

    def connect(self, frequency: str = "emergency") -> str:
        """Attempt satellite connection."""
        freq = self.FREQUENCIES.get(frequency, 406.0)
        self.state.frequency_mhz = freq
        self.state.link_attempts += 1

        # Simulate connection (90% success rate)
        success = random.random() < 0.9
        if success:
            self.state.connected = True
            self.state.signal_quality = round(random.uniform(65, 98), 1)
            self.state.last_uplink_time = time.time()
            self.state.satellite_name = random.choice([
                "COSPAS-SARSAT-14", "GOES-16", "Iridium-42", "NOAA-20"
            ])
            return (f"Satellite link ESTABLISHED on {freq} MHz. "
                    f"Signal: {self.state.signal_quality}%. "
                    f"Connected to: {self.state.satellite_name}.")
        else:
            self.state.link_failures += 1
            self.state.connected = False
            return f"Link attempt failed on {freq} MHz. Retry #{self.state.link_failures}. Switching to backup."

    def transmit_data(self, location: str, health_summary: str,
                      environment_summary: str, is_autonomous: bool = False) -> str:
        """Transmit a data packet with pod status."""
        if not self.state.connected:
            auto_connect = self.connect()
            if not self.state.connected:
                return f"Cannot transmit — no satellite link. {auto_connect}"

        packet = {
            "type": "DISTRESS" if is_autonomous else "STATUS",
            "location": location,
            "health": health_summary,
            "environment": environment_summary,
            "autonomous_mode": is_autonomous,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        }

        self.state.data_sent_packets += 1
        self.transmission_log.append(
            f"[{time.strftime('%H:%M:%S')}] TX Packet #{self.state.data_sent_packets}: "
            f"{'DISTRESS' if is_autonomous else 'STATUS'} → {self.state.satellite_name}"
        )

        return (f"Data packet #{self.state.data_sent_packets} transmitted to {self.state.satellite_name}. "
                f"Signal: {self.state.signal_quality}%. "
                f"Contents: Location, Health, Environment data.")

    def disconnect(self):
        self.state.connected = False
        self.state.signal_quality = 0.0

    def get_status(self) -> str:
        if self.state.connected:
            return (f"📡 CONNECTED to {self.state.satellite_name} | "
                    f"Signal: {self.state.signal_quality}% | "
                    f"Packets sent: {self.state.data_sent_packets}")
        return f"📡 DISCONNECTED | Attempts: {self.state.link_attempts} | Failures: {self.state.link_failures}"
