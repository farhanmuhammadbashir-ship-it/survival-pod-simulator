# 5. AI INTELLIGENCE MODULES

## Overview

The AI layer consists of **five independent, specialized agents** that cooperate to manage the pod. This distributed Multi-Agent System (MAS) architecture prevents a single model failure from compromising the entire system. A "Meta-Arbitrator" resolves conflicts between agents.

## 1. Environment Risk Prediction AI (ER-AI)
**Focus:** External threats & Structural integrity.

- **Inputs:** External cameras, hull stress sensors, radiation detectors, weather api (if sat link active).
- **Core Model:** CNN for vision (crack/debris detection) + Physics-Informed Neural Network (PINN) for structural load prediction.
- **Responsibilities:**
  - Detect micro-fractures before they grow.
  - Predict storm/pressure wave impacts.
  - Advise course corrections (if mobile) or bracing configurations.
- **Safe-Fail:** If AI fails, switches to "High Sensitivity" hardware trigger mode (any impact = alarm).

## 2. Resource Management & Rationing AI (RM-AI)
**Focus:** Logistics & Optimization.

- **Inputs:** Tank levels, power drain, predictive consumption models.
- **Core Model:** Reinforcement Learning (RL) agent optimized for "Longest Survival Duration".
- **Responsibilities:**
  - Calculate daily allowances (Calories, Water, Watts).
  - Dynamically cut power to non-essential subsystems.
  - Schedule heavy power loads (e.g., water recycling) for optimal battery times.
- **Safe-Fail:** If AI fails, reverts to static "Survival Ration" table (hardcoded).

## 3. Human Health & Fatigue AI (HH-AI)
**Focus:** Physiological well-being.

- **Inputs:** Biomarkers (HR, SpO2), sleep trackers, activity logs.
- **Core Model:** Expert System (Medical Guidelines) + Anomaly Detection.
- **Responsibilities:**
  - Early detection of hypoxia, hypothermia, or infection.
  - Recommend exercise adjustments.
  - Manage medicinal dispensing (if authorized).
- **Safe-Fail:** If AI fails, Raw Vitals are displayed directly to UI with simple high/low alarms.

## 4. Psychological Wellbeing AI (PW-AI)
**Focus:** Mental health, morale, and social dynamics.

- **Inputs:** Voice tone analysis (NLP), facial micro-expressions, social interaction frequency.
- **Core Model:** Affective Computing / Sentiment Analysis.
- **Responsibilities:**
  - Detect signs of depression, anxiety, or aggression.
  - Curate entertainment and lighting to improve mood (Circadian rhythm adjustment).
  - Mediate conflicts (suggest "cool off" times).
- **Safe-Fail:** If AI fails, defaults to "Standard Circadian" lighting and generic entertainment shuffle.

## 5. Emergency Decision AI (ED-AI)
**Focus:** Crisis response & Evacuation.

- **Inputs:** Aggregated inputs from all other AIs + Global Safety State.
- **Core Model:** Decision Tree / Bayesian Belief Network (Explainable AI is critical here).
- **Responsibilities:**
  - Determine "Abandon Ship" criteria.
  - Select optimal evacuation route/method.
  - Balance "Risk of Staying" vs "Risk of Evacuating".
- **Safe-Fail:** CANNOT trigger evacuation alone. Must propose to Human or Digital Logic Safety Layer.

---

## Inter-Agent Conflict Resolution (The Arbitrator)

Sometimes agents have conflicting goals:
* **RM-AI:** "Turn off heating to save power."
* **HH-AI:** "Increase heating, user is hypothermic."

**Priority Hierarchy:**
1. **Immediate Survival** (ED-AI) - *Highest*
2. **Physical Health** (HH-AI)
3. **Environment/Structure** (ER-AI)
4. **Resources** (RM-AI)
5. **Psychology** (PW-AI) - *Lowest*

**Resolution:**
The **Meta-Arbitrator** evaluates the request against the Hierarchy.
*In the example above:* **HH-AI wins.** Heating stays on, but RM-AI is instructed to find savings elsewhere (e.g., dim lights).

---

## AI Architecture Specs

- **Inference:** Local edge processing (NPU/GPU). No cloud dependency.
- **Update Cycle:**
  - Safety Critical: 100ms
  - Resource/Health: 1s
  - Psych/environment: 10s
- **Model Updates:** Read-Only during mission to prevent "catastrophic forgetting" or poisoning. Learning is limited to temporary weights for user personalization only.
