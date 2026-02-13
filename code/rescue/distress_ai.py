"""
================================================================================
AUREXIS RESCUE — Distress AI
================================================================================
Auto-broadcasts distress signals with:
  - Location data
  - Health state summary
  - Environment data
  - Works even when user is unconscious
  - Sends periodic updates until rescue arrives
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class DistressSignal:
    priority: str  # ROUTINE, URGENT, MAYDAY
    location: str
    health_summary: str
    environment_summary: str
    user_conscious: bool
    autonomy_level: str
    broadcast_count: int = 0
    timestamp: float = field(default_factory=time.time)


class DistressAI:
    """Autonomous distress signal management."""

    BROADCAST_INTERVAL_SECONDS = {
        "ROUTINE": 3600,     # hourly
        "URGENT": 300,       # every 5 min
        "MAYDAY": 60,        # every minute
    }

    def __init__(self):
        self.active_signal: Optional[DistressSignal] = None
        self.broadcast_history: List[DistressSignal] = []
        self.broadcasting = False
        self.last_broadcast_time: float = 0

    def initiate_distress(self, priority: str, location: str,
                          health_summary: str, environment_summary: str,
                          user_conscious: bool = True,
                          autonomy_level: str = "HUMAN_CONTROL") -> DistressSignal:
        """Initiate or update a distress signal."""
        signal = DistressSignal(
            priority=priority,
            location=location,
            health_summary=health_summary,
            environment_summary=environment_summary,
            user_conscious=user_conscious,
            autonomy_level=autonomy_level,
        )
        self.active_signal = signal
        self.broadcasting = True
        return signal

    def should_broadcast(self) -> bool:
        """Check if it's time to send another broadcast."""
        if not self.broadcasting or not self.active_signal:
            return False
        interval = self.BROADCAST_INTERVAL_SECONDS.get(self.active_signal.priority, 3600)
        return (time.time() - self.last_broadcast_time) >= interval

    def broadcast(self) -> str:
        """Send a distress broadcast."""
        if not self.active_signal:
            return "No active distress signal."

        self.active_signal.broadcast_count += 1
        self.last_broadcast_time = time.time()
        self.broadcast_history.append(DistressSignal(**vars(self.active_signal)))

        return (f"🚨 DISTRESS BROADCAST #{self.active_signal.broadcast_count} "
                f"[{self.active_signal.priority}]\n"
                f"  Location: {self.active_signal.location}\n"
                f"  Health: {self.active_signal.health_summary}\n"
                f"  Environment: {self.active_signal.environment_summary}\n"
                f"  User conscious: {'Yes' if self.active_signal.user_conscious else 'NO'}\n"
                f"  AI mode: {self.active_signal.autonomy_level}")

    def cancel(self) -> str:
        self.broadcasting = False
        self.active_signal = None
        return "Distress signal cancelled."

    def get_status(self) -> str:
        if not self.broadcasting:
            return "No active distress signal."
        return (f"🚨 BROADCASTING: {self.active_signal.priority} | "
                f"Broadcasts sent: {self.active_signal.broadcast_count} | "
                f"User conscious: {'Yes' if self.active_signal.user_conscious else 'NO'}")
