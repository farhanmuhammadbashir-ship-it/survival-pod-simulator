"""
================================================================================
AUREXIS SURVIVAL — Expiration Monitor
================================================================================
Tracks expiration dates, prioritizes near-expiry items, warns of spoilage.
================================================================================
"""

import time
from dataclasses import dataclass, field
from typing import List


@dataclass
class ExpiryAlert:
    item_name: str
    days_remaining: int
    severity: str  # OK, SOON, URGENT, EXPIRED
    recommendation: str


class ExpirationMonitor:
    """Monitors food/medicine expiration and recommends consumption order."""

    def check_expiry(self, items: list) -> List[ExpiryAlert]:
        """
        Check expiry for a list of items.
        Each item should have: name, quantity, days_until_expiry
        """
        alerts = []
        for item in items:
            name = getattr(item, 'name', str(item))
            days = getattr(item, 'days_until_expiry', 999)
            qty = getattr(item, 'quantity', 0)

            if qty <= 0:
                continue

            if days <= 0:
                alerts.append(ExpiryAlert(name, days, "EXPIRED",
                    f"⚠ {name} has EXPIRED. Dispose immediately."))
            elif days <= 3:
                alerts.append(ExpiryAlert(name, days, "URGENT",
                    f"🔴 {name} expires in {days} days — consume NOW."))
            elif days <= 14:
                alerts.append(ExpiryAlert(name, days, "SOON",
                    f"🟡 {name} expires in {days} days — prioritize consumption."))
            else:
                alerts.append(ExpiryAlert(name, days, "OK",
                    f"✅ {name}: {days} days remaining."))

        # Sort by urgency
        severity_order = {"EXPIRED": 0, "URGENT": 1, "SOON": 2, "OK": 3}
        alerts.sort(key=lambda a: severity_order.get(a.severity, 4))
        return alerts

    def get_consumption_order(self, items: list) -> List[str]:
        """Return recommended consumption order (eat near-expiry first)."""
        valid = [i for i in items if getattr(i, 'quantity', 0) > 0]
        valid.sort(key=lambda i: getattr(i, 'days_until_expiry', 999))
        return [f"{getattr(i, 'name', '?')} (exp: {getattr(i, 'days_until_expiry', '?')}d)" for i in valid]

    def get_summary(self, items: list) -> str:
        alerts = self.check_expiry(items)
        expired = sum(1 for a in alerts if a.severity == "EXPIRED")
        urgent = sum(1 for a in alerts if a.severity == "URGENT")
        soon = sum(1 for a in alerts if a.severity == "SOON")
        return (f"Expiry status: {expired} expired, {urgent} urgent, {soon} expiring soon, "
                f"{len(alerts) - expired - urgent - soon} OK")
