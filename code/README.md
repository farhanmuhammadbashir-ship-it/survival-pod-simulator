# AUREXIS V3.0 — Autonomous Unified Response & Extreme eXigency Intelligence System

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Architecture](https://img.shields.io/badge/Architecture-Rule--Based_Multi--Agent-blue?style=for-the-badge)
![Tests](https://img.shields.io/badge/Scenario_Tests-4_passing-success?style=for-the-badge)

AUREXIS is a modular, **rule-based** survival system designed for high-stakes environments (Submarines, Surface Havens, Space Pods). It is built on a "Safety-First" architecture that prioritizes human life through autonomous intervention when the user is incapacitated or in extreme distress.

> **Honesty note:** The "AI" modules below are **rule-based / threshold logic**, not machine-learned
> models. Speech-to-Text is **simulated** (text input with language-detection heuristics — see the
> docstring in `voice/speech_to_text.py`); no STT engine is wired. See the implementation-status
> table in the top-level `../README.md`.

## 🚀 Key Features

- **Voice-First Interaction**: Simulated speech-to-text (text input) with rule-based intent reasoning.
- **Panic & Silence Monitoring**: Threshold response to keyword/volume/speech-rate signals and prolonged silence.
- **Rule-Based World Model**: Threshold threat detection and priority-arbitrated survival planning.
- **Extreme Environment Handling**: Specialized modules for Nuclear, Tsunami, Lava, Arctic, and Fire scenarios.
- **Air-Gapped Security (design)**: Air-gap core with command validation; hardware terminal isolation is a design goal.
- **Wellbeing**: Health monitoring (Vitals), injury/medical logic, mental-health support, and entertainment modules.

## 🏗 Modular Architecture

AUREXIS is composed of 8 specialized subsystem packages:

1. **Voice Module**: STT, Semantic Intent Reasoning, Panic Detection, Silence Monitoring.
2. **Core Brain**: World Model, Survival Planner, Autonomy Engine, Human State Model.
3. **Environment Module**: Tsunami, Nuclear, Lava, Arctic, and Fire handlers.
4. **Health Module**: Vitals Monitoring, Injury AI, Medical Treatment, Mental Health AI.
5. **Survival Module**: Food Manager, Water Manager, Ration Planner, Expiration Monitor.
6. **Entertainment Module**: Adaptive Games, Learning AI, Conversation & Companionship.
7. **Rescue Module**: Satellite Uplink, Distress AI, Emergency Beacon Controller.
8. **Security Module**: **Air-Gap Core**, Command Validator, Tamper Detection.

## 🛠 Installation & Setup

### Prerequisites
- Python 3.10+
- `pip install -r requirements.txt`

### Running the System

**Web console (recommended)** — live HUD with browser voice, real-time telemetry, and the Zero-Interaction demo:
```bash
python server.py            # → http://localhost:8000
```

**Terminal demo** — text-only interactive orchestrator:
```bash
python aurexis_orchestrator.py
```

## 🧪 Verification & Testing

AUREXIS includes a scenario-based test suite (`tests/test_scenarios.py`) covering **4 scenarios**.
All 4 pass (`python tests/test_scenarios.py`, exit 0).

### Running Scenario Tests
```bash
python tests/test_scenarios.py
```

| Scenario | Test | Checkpoint | Status |
| :--- | :--- | :--- | :--- |
| **Nuclear Emergency** | `test_nuclear_emergency` | Radiation detection → lockdown | ✅ passing |
| **User Panic** | `test_panic_response` | Speech analysis → calming → alarm suppression | ✅ passing |
| **Silence Escalation** | `test_silence_escalation` | Prolonged silence → wellness check → autonomy takeover | ✅ passing |
| **Security / Injection** | `test_security_command_injection` | Injection attempt → command rejection | ✅ passing |

*These are 4 integration checks, not a formal safety certification. Broader coverage
(Tsunami, Lava, Arctic, Fire handlers) is present in code but not yet under test.*

## 🔒 Security Policy
AUREXIS implements a strict **safety-over-command** protocol. If a command is determined to be life-threatening (e.g., "Open airlock during radiation storm"), the **Command Validator** rejects the action and the **Autonomy Engine** assumes control. (Software-level; the hardware veto layer is designed-only.)

---
*Developed for Advanced Survival Scenarios. Stay Safe. Stay Online.*
