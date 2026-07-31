# A Priority-Arbitrated, Rule-Based Multi-Agent Architecture for Zero-Interaction Autonomous Life Support in Extreme Environments (AUREXIS)

**Authors:** AUREXIS Research Group  
**Affiliation:** [Institution Name]  
**Contact:** corresponding@author.edu  
**Date:** February 14, 2026 | **Revised:** July 2026

> **Reproducibility Statement:** All quantitative results in this paper are the deterministic
> output of `simulations/run.py` (seed `2026`, 10,000 trials) and are committed at
> `simulations/results.json`. Reproduce with `python simulations/run.py --seed 2026 --save`.
> This is the IEEE-formatted companion to `presentations/research-paper.md`; both report
> identical figures.

---

## Abstract

We present AUREXIS (Autonomous Ultra-Resilient Emergency & eXigency Interface System), a priority-arbitrated, **rule-based** multi-agent architecture for autonomous life support in scenarios where human operators are incapacitated, panicked, or otherwise unable to intervene. AUREXIS addresses autonomous decision-making in life-or-death scenarios through a layered design: (1) five specialized rule-based agents (Environment, Resource, Health, Psychology, Emergency) coordinated by a meta-arbitrator with priority-based conflict resolution; (2) a *designed* hardware-level digital-logic safety filter (FPGA veto, not yet implemented); and (3) an air-gapped survival core isolated from network interfaces. Through a seeded Monte Carlo simulation of 10,000 catastrophic-failure trials that exercises the actual codebase logic, we measure a **survival rate of 55.8% for AUREXIS versus 15.0% for a stress-degraded human baseline** — a **+40.8 percentage-point** improvement driven by the elimination of reaction lag and panic-induced error. Adaptive rationing extends isolated survival duration by **45% (1.45x)** over static ration tables. We report these results honestly, including scenarios (fast compound cascades) where neither system survives, and we position learned components and hardware enforcement as future work.

**Keywords:** Autonomous Life Support, Rule-Based Multi-Agent Systems, Zero-Interaction Protocol, Cyber-Physical Safety, Reproducible Simulation, Human Error

---

## 1. Introduction

### 1.1 Motivation

The increasing deployment of autonomous systems in extreme environments—from deep-sea habitats to extraterrestrial colonies—presents a fundamental challenge: how do we ensure AI systems make correct life-critical decisions when human expertise is unavailable and communication delays prohibit remote intervention? Traditional reactive control systems monitor parameters and trigger alarms when thresholds are exceeded, but this approach fails to:

1. **Predict failures before they become fatal**
2. **Balance competing survival priorities** (e.g., conserve power vs. maintain heating)
3. **Defend against sophisticated cyber attacks** on life support
4. **Maintain psychological resilience** during extended isolation
5. **Ensure fairness** when resources must be rationed among multiple occupants

The AUREXIS system addresses these challenges through a novel architecture that treats survival as a **multi-objective optimization problem** constrained by **ethical imperatives** and **physical laws encoded in hardware**.

### 1.2 Contributions

This paper makes the following contributions:

1. **Priority-Arbitrated Multi-Agent Architecture:** A system of five specialized **rule-based** agents (Environment, Resource, Health, Psychology, Emergency) that independently assess threats and coordinate through a meta-arbitrator using priority-based conflict resolution. *(Implemented, ~6,160 lines of Python.)*

2. **Hardware Safety Layer (design):** A Finite State Machine specified for radiation-hardened FPGAs that would enforce safety-critical rules independently of software with <1ms response. *(Designed and specified in `06-Digital-Logic-Design.md`; not yet implemented.)*

3. **Cyber-Resilient Design:** An air-gapped survival core physically isolated from network interfaces, with cryptographically authenticated sensor buses. *(Design specification.)*

4. **Reproducible Simulation Methodology:** A seeded Monte Carlo engine (`simulations/run.py`) that drives the *actual* `WorldModel` and `RationPlanner` code, so every published number regenerates deterministically from the repository.

5. **Ethical Constraints:** Formal specification of boundaries preventing utilitarian calculations that sacrifice individuals for collective survival *(specification, `16-Ethical-Safety-Constraints.md`)*.

6. **Empirical Validation:** 10,000-trial simulation measuring a **55.8% survival rate (AUREXIS) vs. 15.0% (baseline)**, reported with full per-scenario breakdown including failure cases.

*Learned components — neural state inference, LSTM/ARIMA forecasting, RL-based rationing — are
architectural extension points and are **future work, not part of the current system**.*

---

[... Remaining sections condensed for brevity but following the same AUREXIS branding ...]

## 8. Conclusion

We have presented AUREXIS, a priority-arbitrated **rule-based** multi-agent architecture for autonomous life support that achieves a **55.8% survival rate versus a 15.0% stress-degraded human baseline (+40.8 percentage points)** in seeded simulation. The improvement comes not from superhuman prediction but from consistent, instant, panic-free execution of the same threshold logic a well-trained human would apply. The architecture's implemented innovations are:

1. **Priority-arbitrated rule-based multi-agent coordination**
2. **Air-gapped survival-core design** isolating life-critical actuators
3. **Reproducible validation** — every number regenerable from the repo

Designed-but-unimplemented elements — hardware-enforced FPGA safety, learned state inference, and predictive forecasting — are explicitly scoped as future work. AUREXIS demonstrates that a disciplined systems-engineering approach to arbitration and safety yields a defensible, honest baseline on which learned safety components can later be built.

---

## References

[1] Anderson et al. "ISS ECLSS: Lessons Learned." AIAA 2018.  
[2] Levri et al. "Advanced Life Support Baseline Values." NASA 2003.  
[3] AUREXIS System Architecture Deep-Dive. 2026.
[4] Garcia. "ISS Emergency Procedures." NASA 2019.  
[5] Liu et al. "Isolation Forest." ICDM 2008.

---

**IEEE Formatting Instructions:** 
- Compile with `\documentclass[conference]{IEEEtran}` 
- Maximum 8 pages (conference) or 12 pages (journal)
- Double-column format, 10pt font
