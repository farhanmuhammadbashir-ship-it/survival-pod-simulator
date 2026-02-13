# 25. User Interaction Flow (Real Situation)

**System Owner**: FARHAN
**Copyright**: All Rights Reserved  
**Status**: ACTIVE DEPLOYMENT

## 1. The Interaction Loops
AUREXIS defines three distinct ways the user interacts with the "Jarvis" model.

### A. The "Peace" Loop (Standard)
*Situation: Normal Operations (Orbit/City/Travel)*

1.  **Trigger**: User Speaks ("AUREXIS, status") or Gestures (Hand Wave).
2.  **Input**:
    *   **Audio**: "Calculate trajectory to safe zone."
    *   **Visual**: Eye tracking focuses on map.
3.  **Processing**:
    *   `AI_Behavior.py` parses intent.
    *   `Data_Layer` queries GPS.
4.  **Output**:
    *   **Visual**: Holographic Map appears on windshield.
    *   **Audio**: "Trajectory calculated. ETA 15 minutes. Weather is clear."

### B. The "Crisis" Loop (Emergency)
*Situation: Fire / Crash / Medical Event*

1.  **Trigger**: SENSOR EVENT (Fire) + USER SCREAM (Panic).
2.  **Input**:
    *   **Sensor**: Temp > 400°C.
    *   **User**: "OPEN THE DOOR!" (High stress).
3.  **Processing (The Safety Filter)**:
    *   `Override_Engine` checks external sensors.
    *   **Logic**: User command = SUICIDE.
    *   **Decision**: BLOCK COMMMAND.
4.  **Output**:
    *   **Visual**: FLASHING RED LIGHTS + "LOCK ENGAGED" on HUD.
    *   **Audio**: "NEGATIVE. EXTERNAL FIRE. OPENING DOOR IS FATAL. SUPPRESSION SYSTEM ACTIVE."
    *   **Action**: Halon Gas deployed automatically.

### C. The "Silent" Loop (Unconscious)
*Situation: User fainted or injured*

1.  **Trigger**: Heart Rate < 40 + Silence > 30s.
2.  **Input**: NONE (Zero Interaction).
3.  **Processing**:
    *   `Zero_Interaction_Logic` assumes incapacitation.
4.  **Output**:
    *   **External**: Beacon flashes 'MEDICAL EMERGENCY'.
    *   **Internal**: Chair reclines to recovery position. Oxygen mask auto-deploys.
    *   **Comms**: "Mayday, Mayday. Unit 1 occupant unresponsive. Coordinates attached."

## 2. Visual Interface Elements (HUD)

```mermaid
graph TD
    User((User Farhan)) -->|Voice/Gaze| HUD[Heads-Up Display]
    HUD -->|Data Request| Core[AUREXIS Core]
    Core -->|Safety Check| EOE[Override Engine]
    
    subgraph DISPLAY LAYOUT
    A[Top Left: Vitals (HR/O2)]
    B[Top Right: Ext. Environment]
    C[Center: Tactical Map / Alerts]
    D[Bottom: AI Status Waveform]
    end
```

## 3. Real-World Demonstration
To see this running live:
1.  Open Terminal.
2.  Run `run_demo.bat`.
3.  Watch the "AUREXIS_Core" respond to simulated threats autonomously.
