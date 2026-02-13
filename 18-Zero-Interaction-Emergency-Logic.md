# 18. Zero-Interaction Emergency Logic (CORE)

## 1. Overview
This module defines the **Emergency-First Boot Sequence** and **Autonomous Decision Layer**. It ensures the AUREXIS system functions effectively when the user is incapacitated, unconscious, or unable to interact. This is the "Jarvis" layer—acting on behalf of the user when they cannot act for themselves.

## 2. Default State: "The Silent Guardian"
Unlike standard operating systems that wait for login, AUREXIS boots into a **Passive Monitoring State**.

### 2.1 Boot Sequence (Cold Start)
1.  **Hardware Check**: verify sensors, life support, power.
2.  **Environment Scan**: rapid assessment of external threat (fire, flood, radiation).
3.  **Occupant Scan**: thermal/optical scan for human presence.
4.  **Mode Select**:
    *   No Human + Safe Env -> **Standby / Beacon Mode**
    *   No Human + Danger -> **Beacon Mode (High Power)**
    *   Human Detected -> **Life Support Auto-Start** (Skip Login)

### 2.2 The "No-Login" Rule
**CRITICAL**: In an emergency, authentication is **suspended** for life-critical functions.
*   **Oxygen**: ON
*   **Temperature Control**: ON
*   **Emergency Beacon**: ON
*   **Door Lock**: AUTO-LOCK (External Threat) / AUTO-UNLOCK (Rescue Verified)

## 3. Automatic Mode Switching
The system continuously evaluates the **Defcon State** based on sensor fusion.

| Condition | System State | Action |
| :--- | :--- | :--- |
| **Normal** | Interactive | Await Voice/Touch Command |
| **User Unconscious** | Auto-Pilot | Activate Life Support, Monitor Vitals, beacon "Medical Emergency" |
| **External Threat (Fire/Flood)** | Fortress | Seal Pod, Recirculate Air, Ping GPS location every 30s |
| **System Failure** | Fail-Safe | Mechanical overrides trigger, digital systems reboot |

## 4. Zero-Interaction Protocols (ZIP)
When the user is silent (audio < 10dB for 60s) and immobile:
1.  **Query**: "User, confirm status." (Soft chime)
2.  **Wait**: 10 seconds.
3.  **escalate**: "User, confirm status!" (Loud alarm)
4.  **Wait**: 10 seconds.
5.  **ASSUME INCAPACITATION**:
    *   Trigger `ZIP-Alpha`: Full medical scan.
    *   Trigger `ZIP-Beta`: Broadcast SOS with "Unresponsive Occupant" flag.
    *   Trigger `REMOTE-1`: Open channel to pre-set emergency contact (audio only).

## 5. Voice Command Override ("Jarvis" Protocol)
*   **"AUREXIS, help!"** -> Immediate activation of all defensive systems.
*   **"AUREXIS, silent."** -> Kill all lights, beacons, audio. Passive sensors only.
*   **"AUREXIS, medical."** -> Display vitals on external screen (for rescuers).

> **Logic Rule**: The system must *predict* the need for life support before the user asks for it. If O2 drops below 18%, it injects O2 *then* alerts the user.
