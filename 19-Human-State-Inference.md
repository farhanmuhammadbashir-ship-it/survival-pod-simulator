# 19. Human State Inference Layer

## 1. Objective
This layer moves beyond simple biometric data (Heart Rate: 80bpm) to **Higher-Order State Inference** (User is: Panicked). It fuses data from multiple sensors to determine the physical and emotional condition of the occupant.

## 2. Core Inference Models

### 2.1 Panic Detection Algorithm (PDA)
*   **Inputs**:
    *   HR Variability (reduction = stress)
    *   Voice Pitch/Volume (rapid modulation/shouting)
    *   Respiration Rate (>25 breaths/min)
    *   Movement (Erratice/Tremors via accelerometer)
*   **Logic**: IF (HR > 120) AND (Voice_Vol > 80dB) AND (Movement == Erratic) THEN **State = PANIC**.
*   **Response**: Soft lighting (blue/green), Calm voice prompt ("Stable. Breathe."), Activate Oxygen stabilization.

### 2.2 Unconsciousness vs. Sleeping
*   **Inputs**:
    *   Eye Tracking (closed vs rapid movement)
    *   HR (Sleep: <60, Unconscious: variable)
    *   CO2 Output (Rhythmic vs Shallow)
    *   Response to Stimuli (Audio/Light)
*   **Logic**:
    1.  Detect "Eyes Closed + No Movement".
    2.  Flash Strobe (200ms).
    3.  IF (Recall == Normal) THEN **State = SLEEP**.
    4.  IF (Recall == None) AND (Vitals == Abnormal) THEN **State = UNCONSCIOUS**.
*   **Response**: Activate `ZIP-Alpha` (Medical Scan + Alert).

### 2.3 Injury Probability Estimation (IPE)
*   **Inputs**:
    *   Impact Sensors (G-Force on chassis)
    *   Audio (Screaming/groaning vs Silence)
    *   Visual (Blood detection/Thermal variance)
*   **Logic**:
    *   IF (G-Force > 50g) -> **High Probability of Concussion/Fracture**.
    *   IF (Audio == "Groan") -> **Conscious Pain**.
    *   IF (Sudden Silence after Impact) -> **Critical Injury/Unconscious**.
*   **Response**: Assume injury. Lock movement controls. Alert Rescue with injury probability data (e.g., "Poss. Head Trauma").

### 2.4 Child vs. Adult Inference
*   **Non-Invasive Analysis**:
    *   **Weight**: Load cells in seat/floor.
    *   **Height**: Time-of-flight sensors.
    *   **Voice**: Fundamental frequency (Child: >250Hz, Adult: <150Hz).
*   **Logic**:
    *   IF (Weight < 40kg) AND (Height < 140cm) -> **Occupant = CHILD**.
*   **Response**: Change UI to "Sympathetic Mode" (Simpler language, comforting visuals). Lock manual overrides.

## 3. Data Privacy
All inference data is processed **locally**.
*   **Storage**: Encrypted RAM disk.
*   **Transmission**: Only "State Summary" (e.g., "Critical - Unconscious") is sent to rescuers, not raw video/audio unless authorized.
