# 6. DIGITAL LOGIC DESIGN (DLD – HARD SAFETY LAYER)

## Overview

The DLD Safety Layer is the **"Unthinking Guardian"**. It is a hard-coded, hardware-level control system (FPGA/ASIC based) that functions independently of the software AI. It has the ultimate authority to **CUT POWER**, **DEPLOY EVACUATION**, or **LOCK DOWN** the system based on simple, undeniable truth tables.

**Philosophy:** Software can crash. AI can hallucinate. Logic gates do not argue.

---

## Architecture: Finite State Machine (FSM)

The system is governed by a supervisory FSM with 5 distinct states.

### States
1. **NORMAL (S0):** All systems nominal. AI has full control.
2. **ALERT (S1):** Minor parameter variance. AI is warned. DLD monitors closely.
3. **EMERGENCY (S2):** Critical failure imminent. DLD overrides specific subsystems.
4. **SURVIVAL_LOCKDOWN (S3):** Catastrophic failure. Max conservation. AI bypassed.
5. **EVACUATION (S4):** Pod integrity lost. Release sequence initiated.

### State Transition Logic (Simplified)
- S0 → S1: `IF (Temp > Warn) OR (Power < 50%)`
- S1 → S2: `IF (Hull_Stress > Critical) OR (Fire_Detected = 1)`
- S2 → S3: `IF (Power < 5%) OR (Life_Support_Fail = 1)`
- S2 → S4: `IF (Hull_Breach = 1) AND (Ext_Environment == Safe)`
- S4 → S0: `RESET_KEY_PHYSICAL_ONLY`

---

## Critical Logic Gates & Overrides

### 1. The "Dead Man" Hull Breach Logic
**Rule:** If the hull is breached, seal sections immediately regardless of AI intent.
```verilog
// Hardware Logic (Concept)
wire Hull_Breach_Sector_A; // Input from continuity loop in hull
wire Seal_Sector_A_Cmd;    // Output to actuator

assign Seal_Sector_A_Cmd = Hull_Breach_Sector_A | AI_Seal_Cmd; 
// OR Gate guarantees sealing if breach detected, even if AI says "Open"
```

### 2. Evacuation Truth Table (Priority Encoder)
Logic to decide if Evacuation is triggered.

| Hull Integrity | Fire | Life Support | Ext. Environment | **ACTION** |
|:---:|:---:|:---:|:---:|:---:|
| OK | OK | OK | - | NORMAL |
| FAIL | - | - | SAFE | **EVACUATE** |
| FAIL | - | - | TOXIC | **LOCKDOWN** (Seal suits, do not eject) |
| OK | FAIL | OK | - | FIRE_SUPPRESS |
| OK | FAIL | FAIL | SAFE | **EVACUATE** |

### 3. Power Cutoff (Safety Interlock)
**Rule:** If battery temp is critical, cut charge input immediately to prevent explosion.
`Charge_Relay_Enable = (AI_Request_Charge) AND (NOT Battery_Temp_Critical) AND (NOT Batt_Over_Volt)`

---

## Physical Implementation

- **Hardware:** Radiation-hardened FPGA (Field Programmable Gate Array).
- **Power:** Independent coin-cell backup (lasts 10 years).
- **Isolation:** Optocouplers isolate DLD from main CPU (prevents high-voltage spikes from frying logic).

## Watchdog Timers

The DLD monitors the "Heartbeat" of the AI system.
1. AI must send a pulse to DLD every 100ms.
2. If pulse is missing for > 500ms (Software Hang):
   - **Action 1:** DLD triggers "Soft Reset" of Main CPU.
   - **Action 2:** If fail persists, DLD takes over Life Support (running in "Safe Mode" - max fans, passive temp control).

## Human Hardware Override
There is a physical **"MASTER ARM"** switch and an **"EMERGENCY DUMP"** button.
- These provide direct voltage to actuators, bypassing BOTH the AI and the DLD (Ultimate Authority).
