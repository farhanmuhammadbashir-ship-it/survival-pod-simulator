# 13. FAILURE MODE & RESPONSE TABLE

## Overview

This matrix drives the **Digital Logic Design (DLD)** and **Emergency Decision AI**. It defines the deterministic response to every major catastrophe.

| Failure Event | Detection Method | AI Response (Soft) | Logic Override (Hard) | Final System State |
|:---|:---|:---|:---|:---|
| **Structural Breach** | Strain Gauge > Max OR Pressure Drop > 10%/s | "Seal Sector 4" | **SEAL ALL BULKHEADS** | **SURVIVAL LOCKDOWN** |
| **Total Power Loss** | Battery Voltage < 20V | "Disable Entertainment" | **KILL NON-CRITICAL LOADS** | **EMERGENCY (Passive)** |
| **Fire (Internal)** | Smoke (Particulate) + Temp Rise | "Vent Sector 2" | **STOP O2 INJECTION** | **ALERT / EVAC** |
| **Toxic Ext. Atmosphere**| Ext Sniffer > PPM Limit | "Recalculate Evac Route" | **DISABLE HATCH OPEN** | **NORMAL (Sealed)** |
| **Cyber Intrusion** | IDS Traffic Anomaly | "Isolate Comms Node" | **PHYSICAL BUS SEVER** | **SURVIVAL (Air-Gapped)** |
| **AI Hallucination** | Heartbeat Mismatch / Vote Fail | "Reboot AI Node" | **IGNORE AI COMMANDS** | **SAFE MODE (Manual)** |
| **Human Incapacitation**| Vitals = 0 (All Crew) | "Hail Rescue" | **AUTO-PILOT BEACON** | **DORMANT** |
| **Water Intrusion** | Conductivity Strip = 1 | "Bilge Pump Max" | **BLOW BALLAST (Surface)**| **EVACUATION** |
| **Food Depletion** | Weight Sensor = 0 | "Reduce Caloric Burn" | **LOCK EXERCISE GEAR** | **HIBERNATION** |

---

# 14. SOFTWARE ARCHITECTURE

## Modular Design

The software is built as a collection of **Microservices** running on a Real-Time Operating System (RTOS) like VxWorks or Green Hills.

### 1. Sensor Interface Module (SIM)
- **Role:** Driver layer. Polls hardware, applies calibration, timestamps data.
- **Output:** Normalized Data Packet (JSON/Protobuf).

### 2. AI Intelligence Module (AIM)
- **Role:** The "Brain". Runs the 5 Agents (Neural Networks).
- **Constraint:** Non-real-time. Can take 100ms to think.
- **Output:** Recommendation Intent (`{"action": "Increase Temp", "confidence": 0.98}`).

### 3. Logic Safety Module (LSM)
- **Role:** The "Judge". Compares AI Intent vs Safety Constraints.
- **Constraint:** Hard Real-time (<1ms).
- **Action:** Approve, Deny, or Override.

### 4. User Management Module (UMM)
- **Role:** Tracks profiles, rations, and preferences.
- **Database:** SQLite (Embedded).

### 5. Cybersecurity Module (CSM)
- **Role:** Encryption/Decryption gateway. Firewall.
- **Action:** Drops packets that fail signature checks.

### 6. Logging & Audit Module (LAM)
- **Role:** The "Black Box" recorder.
- **Storage:** Write-once memory.

## Inter-Module Data Flow (Pub/Sub)

We use a **Data Distribution Service (DDS)** bus.
1. **SIM** publishes `Topic: /sensor/temp`.
2. **AIM** subscribes to `Topic: /sensor/temp`, computes, publishes `Topic: /cmd/heater`.
3. **LSM** intercepts `Topic: /cmd/heater`. Checks `MaxTemp` safety rule.
4. **LSM** forwards valid command to `Topic: /actuator/heater`.

