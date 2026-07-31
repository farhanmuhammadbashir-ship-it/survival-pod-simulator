# AUREXIS: Autonomous Ultra-Resilient Emergency & eXigency Interface System

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white" alt="Git" />
  <img src="https://img.shields.io/badge/Architecture-Rule--Based_Multi--Agent-blue?style=for-the-badge" alt="Rule-Based Multi-Agent" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Simulation-10%2C000_Monte_Carlo_Trials-success?style=for-the-badge" alt="Monte Carlo Validated" />
  <img src="https://img.shields.io/badge/Survival_Rate-15%%20→%2055.8%%20(AUREXIS)-critical?style=for-the-badge" alt="Survival Rate" />
</p>

---

## 🏛️ Project Overview
AUREXIS is a software-defined survival habitat architecture designed for humanity's most extreme frontiers — sub-orbital habitats, deep-sea stations, disaster zones. It prioritizes **Zero-Interaction Protocol (ZIP)** and hardware-enforced safety to ensure occupant survival when all other systems fail.

**Project Status:** Research prototype — active development. Core architecture and AI modules are fully implemented and simulation-validated. Hardware integration (FPGA Safety Layer, Raspberry Pi deployment) is planned future work.

### Key Resources
- 📄 **[Research Paper](presentations/research-paper.md)**: Technical deep-dive into ZIP architecture + Monte Carlo validation.
- 🔬 **[Simulation Engine](simulations/run.py)**: Reproduce all survival statistics with `python simulations/run.py --seed 2026`
- 📊 **[Simulation Results](simulations/results.json)**: Raw JSON output from the 10,000-trial experiment.
- 📉 **[Executive Summary](presentations/executive-summary.md)**: High-level business overview.

---

## 📊 Simulation Results (Reproducible)

Run yourself: `python simulations/run.py --seed 2026`

| Metric | Baseline (Human/Reactive) | AUREXIS | Improvement |
|--------|--------------------------|---------|-------------|
| **Survival Rate** (10K trials) | 15.0% | **55.8%** | **+40.8 pp** |
| Deaths | 8,497 | 4,422 | -4,075 |
| Mean Survival Time | 4.9 hrs | 7.8 hrs | +2.9 hrs |
| Resource Isolation Duration | 1.00x | **1.45x** | **+45%** |

*Baseline deaths: primarily delayed human reaction and panic-induced errors. AUREXIS residual failures: compound physical cascades beyond any software intervention.*

---

## 🧠 Intelligence Layer

A **priority-arbitrated, rule-based multi-agent system** — five specialized agents coordinated by a Meta-Arbitrator (`aurexis_orchestrator.py`):

| Agent | Module | Mechanism |
|-------|--------|-----------|
| **Environment (ER-AI)** | `code/core/world_model.py` | Threshold-based threat detection across 10 threat types |
| **Resource (RM-AI)** | `code/survival/ration_planner.py` | Dynamic rationing: activity-scaled + 15% water recycling |
| **Health (HH-AI)** | `code/health/vitals.py` | Vital sign monitoring: HR, SpO2 threshold alerts |
| **Psychology (PW-AI)** | `code/voice/panic_detection.py` | Multi-signal panic scoring: keywords, volume, speech rate, HR |
| **Emergency (ED-AI)** | `code/rescue/distress_ai.py` | Autonomous distress escalation and evacuation logic |

---

## 🛡️ Cyber & Safety Resilience

- **Air-Gapped Core**: Life-critical actuators are physically isolated from external networks.
- **Hardware Safety Layer (HSL)**: FPGA-based logic that overrides software — *designed and specified; hardware implementation is planned future work.*
- **Monte Carlo Validated**: 10,000 seeded trials using `simulations/run.py`. All numbers are reproducible from the committed codebase.

---

## 📂 Repository Structure

```
aurexis-core/
├── code/                     ← Core survival & AI logic (Python)
│   ├── core/                 ← WorldModel, planner, human state inference
│   ├── voice/                ← Panic detection, speech-to-text (simulated input)
│   ├── health/               ← Vitals monitoring, medical AI
│   ├── survival/             ← Ration planner, water manager, food manager
│   ├── security/             ← Air-gap core, command validation
│   ├── rescue/               ← Distress AI, satellite link, beacon
│   ├── environment/          ← Arctic, fire, flood, nuclear, lava modules
│   └── tests/                ← Integration test scenarios
├── simulations/              ← Monte Carlo safety validation engine
│   ├── run.py                ← 10,000-trial experiment (seeded, reproducible)
│   └── results.json          ← Committed output from seed 2026
├── presentations/            ← Research paper, executive summary, pitch decks
└── diagrams/                 ← System flowcharts and architecture diagrams
```

---

## 📋 Honest Implementation Status

| Subsystem | Status | Location |
|-----------|--------|----------|
| Core Orchestrator | ✅ Implemented | `code/aurexis_orchestrator.py` |
| World Model (10 threat types) | ✅ Implemented | `code/core/world_model.py` |
| Dynamic Ration Planner | ✅ Implemented | `code/survival/ration_planner.py` |
| Panic Detection (multi-signal) | ✅ Implemented | `code/voice/panic_detection.py` |
| Vital Signs Monitoring | ✅ Implemented | `code/health/vitals.py` |
| Air-Gap Security Core | ✅ Implemented | `code/security/air_gap_core.py` |
| Monte Carlo Simulation Engine | ✅ Implemented | `simulations/run.py` |
| Speech-to-Text | 🔬 Simulated | Text input; no STT engine wired |
| FPGA Hardware Safety Layer | 📐 Designed-only | `06-Digital-Logic-Design.md` |
| Raspberry Pi Deployment | 🔮 Future | Planned; not yet implemented |
| Physics-Informed Neural Networks| 🔮 Future | Architecture decision only |

---

## ⚡ Running Locally

```bash
# Clone
git clone https://github.com/FarhanRajputFelix/aurexis-core
cd aurexis-core/code

# Run interactive demo
python aurexis_interactive.py

# Run API server
python rajput_server.py
# Dashboard: http://localhost:5000
```

### Reproduce Simulation Results
```bash
# From repo root
python simulations/run.py --seed 2026 --save

# Expected output:
# Survival Rate   BASELINE: 15.0%  |  AUREXIS: 55.8%
# Resource duration: 1.45x longer than static tables
# Results written to simulations/results.json
```

---

**Build for the void. Survive the unknown.**
