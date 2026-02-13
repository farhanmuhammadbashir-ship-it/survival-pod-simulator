# 20. Environment-Driven Override Engine

## 1. The Core Law
**"The environment dictates the response, not the user."**
In a critical survival scenario, human judgment is impaired by panic. The Environment Override Engine (EOE) exists to prevent suicide-by-stupidity (e.g., opening the door during a fire).

## 2. Priority Conflict Resolution Hierarchy
When sensors detect multiple simultaneous threats, the system prioritizes based on **Time-To-Lethality (TTL)**.

| Priority | Threat Type | TTL | System Action | Override Status |
| :--- | :--- | :--- | :--- | :--- |
| **P0 (MAX)** | **Fire (Internal/External)** | < 30s | Seal Pod, Flood Halon/CO2 suppression, Cut O2 flow to flames | **TOTAL LOCKOUT** |
| **P1** | **Pressure Loss / Vacuum** | < 2m | Seal all vents, pressurize suit/pod, dump O2 reserves | **Manual Override allowed with 2-step confirm** |
| **P2** | **Flood/Submersion** | < 5m | Seal watertight, inflate buoyancy aids, activate sonar beacon | **Manual Override allowed** |
| **P3** | **Toxic/Biohazard** | < 10m | Air scrubber MAX, positive pressure mode | **Advisory Only (Override permitted)** |
| **P4** | **Temperature Extreme** | Slow | HVAC Max Power, thermal insulation mode | **Full Control** |

## 3. Automatic Override Rules
The EOE automatically **seizes control** of specific subsystems depending on the threat.

### 3.1 The "Door Lock" Logic
*   **Scenario**: User tries to open the door.
*   **Sensor Check**:
    *   External Temp > 200°C (Fire)? -> **DENIED**.
    *   External Water Pressure > 1.2 ATM (Deep Flood)? -> **DENIED**.
    *   External Radiation > 500 mSv? -> **WARNING -> DENIED**.
*   **User Action**: "AUREXIS, Open Door!"
*   **System Reply**: "Negative. External environment fatal. Override disabled."

### 3.2 The "Oxygen Rationing" Logic
*   **Scenario**: O2 levels critical (<10%).
*   **Action**: System **cuts power** to non-essential systems (Entertainment, Internal Lights, charging ports) to preserve battery for CO2 scrubbing.
*   **User Action**: "Turn on lights."
*   **System Reply**: "Power routed to Life Support. Request denied."

## 4. No-Permission Actions (Autonomous Defense)
The system does *not* ask for permission for these actions:
1.  **Fire Suppression**: If flame detected -> Extinguish immediately.
2.  **Hull Breach Seal**: If pressure drops -> Deploy sealant foam immediately.
3.  **Crash Brace**: If impact imminent (Radar/Lidar) -> Tighten restraints, deploy airbags.
4.  **Emergency Beacon**: If heart rate stops -> Blast SOS on all frequencies.

## 5. The "Suicide Preventer"
If the system implies the user is attempting self-harm (e.g., trying to disable air scrubbers in a sealed room), it locks out the interface entirely and requires a **Biometric Reset** (Pulse check + Voice confirm of a safety code) to restore control.
