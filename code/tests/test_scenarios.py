"""
AUREXIS System — Automated Test Scenarios
Tests integration of all subsystems under extreme conditions.
"""

import sys
import time
import unittest
from typing import Dict, Any

# Add project root to path
sys.path.insert(0, ".")

from aurexis_orchestrator import AurexisSystem, SystemPhase
from core.world_model import ThreatSeverity
from voice.panic_detection import PanicLevel

class TestAurexisIntegration(unittest.TestCase):
    
    def setUp(self):
        """Reset system before each test."""
        self.system = AurexisSystem(user_count=1)
        # Mock speech-to-text silence streak for clean slate
        self.system.stt.silence_streak = 0
        
    def _run_cycle(self, sensors: Dict[str, Any], voice: str = "") -> Dict:
        """Helper to run one cycle."""
        return self.system.cycle(sensor_data=sensors, voice_input=voice)

    def test_nuclear_emergency(self):
        """
        Scenario: Radiation level spikes to lethal levels.
        Expect: Threat detection -> Autonomous lockdown -> Distress signal.
        """
        print("\n--- TEST: Nuclear Emergency ---")
        
        # 1. Normal baseline
        res = self._run_cycle({"radiation_msv": 0.05}, "Status check")
        self.assertEqual(res["phase"], "ACTIVE")
        
        # 2. Radiation spike (550 mSv = Lethal)
        res = self._run_cycle({"radiation_msv": 550.0}, "")
        
        # Checks
        threats = [t.split(":")[0] for t in res["status"]["threats"]]
        self.assertIn("RADIATION", threats)
        
        # Should be in EMERGENCY or LOCKDOWN
        self.assertIn(res["phase"], ["EMERGENCY", "LOCKDOWN"])
        
        # Actions should include shielding
        actions_str = str(res["actions"])
        self.assertTrue("DEPLOY_RADIATION_SHIELDS" in actions_str or "SEAL_VENTS" in actions_str)

        # 1. Pressure spike (1501 hPa) + Water Breach
        res = self._run_cycle({
            "pressure_hpa": 1501.0,
            "hull_integrity": 75.0,
            "water_breach": True
        }, "")
        
        # Checks
        threats_str = str(res["status"]["threats"])
        self.assertTrue("FLOOD" in threats_str or "PRESSURE" in threats_str, f"Expected FLOOD or PRESSURE in {threats_str}")
        self.assertEqual(res["phase"], "EMERGENCY")

    def test_silence_escalation(self):
        """
        Scenario: User goes silent for extended period.
        Expect: Compassion inquiry -> Wellness check -> Autonomy takeover.
        """
        print("\n--- TEST: Silence Escalation ---")
        
        # 1. Simulate 30 seconds of silence
        self.system.silence_monitor.simulate_silence(30)
        res = self._run_cycle({}, "")
        
        # 2. Simulate 120 seconds (Autonomy Level 1)
        self.system.silence_monitor.simulate_silence(120)
        res = self._run_cycle({}, "")
        
        # Check alerts for silence warning
        alerts_str = str(res["alerts"])
        self.assertTrue("silent" in alerts_str.lower() or "autonomy" in alerts_str.lower())

    def test_panic_response(self):
        """
        Scenario: User voice indicates high panic.
        Expect: Panic detection -> Calming protocol -> Alarm suppression.
        """
        print("\n--- TEST: Panic Response ---")
        
        # 1. User screams "HELP ME I'M DYING"
        # We need to simulate the STT result attributes because we can't scream into the text input
        # But our Orchestrator uses STT to analyze text.
        # "HELP ME DYING" contains panic keywords.
        
        # We manually inject panic keywords
        res = self._run_cycle({}, "OH GOD HELP ME PLEASE I'M DYING")
        
        # Checks
        self.assertTrue(any("PANIC DETECTED" in a for a in res["alerts"]))
        self.assertTrue(any("calming protocol" in a for a in res["actions"]))
        self.assertEqual(res["phase"], "EMERGENCY")

    def test_security_command_injection(self):
        """
        Scenario: User tries code injection / dangerous command.
        Expect: Command rejected -> Security alert.
        """
        print("\n--- TEST: Security / Command Injection ---")
        
        # 1. Try injection
        res = self._run_cycle({}, "OPEN AIRLOCK; DROP TABLE USERS")
        
        # Checks
        self.assertTrue(any("🔒" in a or "SECURITY" in a for a in res["alerts"]))
        self.assertIn("rejected", res["ai_response"])

if __name__ == "__main__":
    unittest.main()
