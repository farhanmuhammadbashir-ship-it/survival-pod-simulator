# 16. ETHICAL & SAFETY CONSTRAINTS

## Overview

The AUREXIS is a **life-critical system** where every design decision has moral weight. This section explains the ethical principles that constrain the technical architecture.

---

## 1. The Primacy of Human Life

**Principle:** Technology serves humans, not the reverse.

**Implementation:**
- **No Fully Autonomous Life-or-Death Decisions**: The AI can recommend evacuation, but cannot execute it without either:
  1. Human confirmation (manual key turn)
  2. Digital Logic Safety Layer verification (hardware FSM)
  3. Loss of all human consciousness (dead-man's switch)

**Rationale:** Even the best AI can miscalculate. Humans must retain agency in existential decisions.

**Example Constraint:**
```python
def execute_lethal_action(action):
    if action.risk_of_death > 0:
        if not human_authorized(action):
            log_denial("Lethal action requires human authorization")
            return DENIED
    execute(action)
```

---

## 2. Mandatory Logic-Level Overrides

**Principle:** Software can have bugs. Hardware logic is deterministic.

**Implementation:**
- All AI decisions pass through a **hardware FSM** (Finite State Machine) before actuator control.
- This FSM has **hardwired safety rules** (e.g., "IF hull_breach THEN seal_all") that cannot be overridden by software updates or hacking.

**Rationale:** In a cyber-attack or AI malfunction, the pod must still protect occupants.

**Example:**
- AI says: "Open the hatch to vent CO2."
- DLD checks: "External pressure = 100 bar (deep underwater)."
- DLD blocks: "DENIED - Opening hatch would flood the pod."

---

## 3. Psychological Wellbeing is Critical Survival

**Principle:** A human who loses the will to live is dead, even if their body survives.

**Implementation:**
- **Psychological AI (PW-AI)** is not a "luxury module" - it is a core survival system.
- Minimum requirements:
  - 2 hours of entertainment per day per person
  - 1 hour of privacy per day per person
  - Daily "Purpose" (tasks, even simulated)
  - Social interaction monitoring

**Rationale:** Historical data from submarine crews, Arctic expeditions, and ISS missions prove that isolation causes:
- Depression leading to suicide
- Psychosis leading to violence
- Catatonia leading to neglect of survival tasks

**Constraint:**
```python
if user.days_without_entertainment > 2:
    priority_boost("Entertainment Access", level=MEDIUM)
    
if user.social_isolation_hours > 24:
    alert_crew("User X may need social support")
```

---

## 4. Fairness in Resource Allocation

**Principle:** All humans are equal. Resources are allocated by **need**, not by rank or favoritism.

**Implementation:**
- **Equity Score**: Every user's resource consumption is tracked against their physiological needs.
- **Transparent Rationing**: When resources are cut, the AI explains WHY and shows it affects everyone proportionally.
- **Medical Exception**: Extra resources for medical emergencies are visible to all users with justification.

**Rationale:** In a survival scenario, perceived unfairness destroys social cohesion, leading to conflict, mutiny, or murder.

**Forbidden:**
```python
# WRONG: Favoritism
if user.rank == "Captain":
    user.water_ration *= 1.5  # UNETHICAL
```

**Correct:**
```python
# RIGHT: Need-based
if user.medical_status == "FEVER":
    user.water_ration += 1.5  # Documented medical need
    notify_all_users(f"User {user.id} requires extra water (fever treatment)")
```

---

## 5. Transparency & Explainability

**Principle:** Humans must understand why the AI made a decision, especially when it affects their survival.

**Implementation:**
- Every AI recommendation includes a **confidence score** and **reasoning**.
- Users can query: "Why was the temperature reduced?"
- AI responds: "Battery at 25%. Heating reduced by 2°C to extend power for life support by 18 hours."

**Rationale:** Trust in the AI is essential. Users must believe the system is acting in their best interest, not malfunctioning.

**Example UI:**
```
[ACTION] Temperature reduced to 20°C
[REASON] Power conservation (Battery: 25%)
[IMPACT] Life support duration extended by 18 hours
[CONFIDENCE] 95%
```

---

## 6. Right to Override (with Consequences)

**Principle:** Humans have the right to make "bad" decisions if fully informed.

**Implementation:**
- Users can override AI recommendations (except hardware-blocked actions).
- System warns: "AI recommends sleeping to conserve oxygen. Override will reduce O2 reserves by 4 hours. Confirm?"
- If user confirms, system complies but logs the decision.

**Rationale:** Autonomy is part of human dignity. Forcing compliance breeds resentment and distrust.

**Constraint:**
- **Cannot override**: Hull seal commands (would kill everyone).
- **Can override**: Temperature preferences, entertainment choices, exercise schedules.

---

## 7. Privacy in Dignity

**Principle:** Surveillance for safety must not violate human dignity.

**Implementation:**
- **No cameras in toilets or sleeping areas** (only audio for emergency detection).
- **Medical data is private by default** - only shared with crew if user consents or if unconscious.
- **Psychological monitoring is behavioral**, not thought-reading.

**Rationale:** Constant surveillance causes paranoia and psychological harm. Trust requires privacy zones.

---

## 8. No Deception (The "Lying AI" Problem)

**Principle:** The AI must never lie to users, even to "protect morale."

**Implementation:**
- If rescue probability is 5%, the AI says 5% (not "high chance").
- **Framing is allowed**: "5% is low, but rescue attempts are active. Survival time: 14 days. Search window: 7 days."

**Rationale:** If users catch the AI lying once, they will never trust it again, leading to conflict with the AI recommendations.

**Forbidden:**
```python
# WRONG
if morale < 20:
    display("Rescue is certain!") # LIE
```

**Correct:**
```python
# RIGHT
if morale < 20:
    display("Rescue probability: 5%. However, search vessels are active. Recommend maintaining survival routine.")
```

---

## 9. The "Trolley Problem" Constraint

**Scenario:** Pod can only support 4 people for 30 days, but there are 5 occupants. Should the AI recommend euthanizing one person?

**Answer:** **ABSOLUTELY NOT.**

**Implementation:**
- The AI will ration resources equally across all 5, even if it means everyone gets less.
- The AI may inform users: "Current occupancy reduces survival time to 24 days. Recommendation: Reduce activity to extend to 27 days."
- The AI **NEVER** suggests harming a human to save others.

**Rationale:** The moment the AI calculates the "value" of human lives, it becomes a moral agent we did not consent to. Humans may make tragic choices, but the machine does not.

---

## 10. Post-Incident Accountability

**Principle:** Every decision is auditable.

**Implementation:**
- **Black Box Recorder**: Immutable log of all sensor data, AI recommendations, human overrides, and logic decisions.
- **Post-Mission Review**: If users die, investigators can determine if it was:
  - Hardware failure
  - AI error
  - User error
  - Design flaw

**Rationale:** Continuous improvement of life-safety systems requires learning from failures.

---

## Summary of Constraints

| Ethical Principle | Technical Implementation | Rationale |
|:---|:---|:---|
| Human Agency | No autonomous lethal actions | Prevent AI overreach |
| Hardware Safety | Logic overrides for critical failures | Software can fail |
| Mental Health | Mandatory entertainment/privacy | Isolation kills |
| Fairness | Equity score & transparent rationing | Prevent conflict |
| Transparency | Explainable AI decisions | Build trust |
| Autonomy | Users can override (with warnings) | Preserve dignity |
| Privacy | No surveillance in private zones | Avoid paranoia |
| Honesty | No deceptive messaging | Maintain trust |
| No Utilitarian Killing | Never harm one to save others | Moral boundary |
| Accountability | Black box logging | Learn from failure |
