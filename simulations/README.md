# AUREXIS Simulation Engine

This directory contains the Monte Carlo safety validation engine for AUREXIS.

## Running the Simulation

```bash
# From repo root — default (10,000 trials, seed 2026)
python simulations/run.py

# Save results to simulations/results.json
python simulations/run.py --seed 2026 --save

# Custom seed or trial count
python simulations/run.py --seed 42 --trials 5000
```

## What It Proves

The simulation tests two systems across 10 catastrophic scenario types:

| System | Description |
|--------|-------------|
| **BASELINE** | Stress-degraded human: ~2.5 min reaction lag, 12–45% panic error rate, no compound-threat reasoning |
| **AUREXIS** | Rule-based autonomous system: sub-30s cycle response, zero panic errors, compound causal reasoning |

### Results (Seed 2026, 10,000 trials)

| Metric | Baseline | AUREXIS |
|--------|----------|---------|
| Survival Rate | 15.0% | **55.8%** |
| Resource Duration | 1.00x | **1.45x** |

Full per-scenario breakdown is in `simulations/results.json`.

## Scenarios Tested

1. `HYPOXIA_CASCADE` — Rapid O₂ depletion
2. `RADIATION_SPIKE` — Lethal radiation exposure
3. `FIRE_INTERNAL` — Internal fire with O₂ feedback
4. `HYPOTHERMIA` — Temperature plunge
5. `HYPERTHERMIA` — Heat spike
6. `FLOOD_HULL_BREACH` — Water breach + hull degradation
7. `PRESSURE_OVERLOAD` — Structural pressure failure
8. `COMPOUND_FIRE_HYPOXIA` — Fire + hypoxia simultaneously
9. `COMPOUND_RADIATION_INCAPACITATION` — Radiation + user unconscious
10. `RESOURCE_DEPLETION_ISOLATION` — Starvation/dehydration race

## Methodology

All randomness is seeded (`random.Random`). Threat parameters use jitter
(±10%) to vary individual trials. Human reaction delay uses Gaussian
distribution (mean=5 cycles, std=3 cycles). The simulation imports directly
from the AUREXIS codebase (`code/core/world_model.py`, `code/survival/ration_planner.py`)
— it is not a mock; it runs real system logic.

See `simulations/run.py` docstring for full methodology.
