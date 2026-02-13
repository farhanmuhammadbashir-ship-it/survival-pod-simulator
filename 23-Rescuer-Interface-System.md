# 23. Local Rescuer Interface System

## 1. Goal: "Don't Open the Box if it Kills You"
Rescuers approaching a sealed pod in a disaster zone (or space/underwater) need to know two things immediately:
1.  Is the occupant alive?
2.  Is it safe to open?

## 2. External Communicators

### 2.1 The Passive Signal Panel (E-Ink)
*   **Why E-Ink?**: Readable in direct sunlight, zero power draw for static image.
*   **Display Data**:
    *   **OCCUPANT STATUS**: ALIVE / CRITICAL / DECEASED (Large Text).
    *   **HAZARD WARNING**: BIOHAZARD / RADIATION / PRESSURE (Icons).
    *   **TIME ELAPSED**: "Sealed for 48h".

### 2.2 Active LED beacons
*   **Green Pulse**: Safe. Occupant conscious.
*   **Yellow Strobe**: Caution. Environmental hazard outside or occupant unconscious.
*   **Red Solid**: DANGER. DO NOT OPEN (e.g., Internal Fire, Viral Containment).
*   **Blue Flash**: Medical Emergency.

### 2.3 QR / NFC Medical Link
*   **Action**: Rescuer scans QR code on the hatch.
*   **Result**: Instant download of "Triage Card" to rescuer's device.
    *   Blood Type
    *   Allergies
    *   Heart Rate History (Last 1hr)
    *   Injury Probability (from internal sensors).

## 3. Physical Interfaces

### 3.1 "Knock-to-Talk"
*   **Sensor**: Piezoelectric vibration sensor on hull.
*   **Action**: Rescuer knocks 3 times.
*   **Response**: Internal lights flash 3 times (confirming systems active) + Audio "System Active. Voice Loop Open."

### 3.2 Manual Override Port
*   **Location**: Recessed panel, clearly marked.
*   **Tool**: Standard Hex Key or Universal Firefighter Key.
*   **Action**: Mechanical release of door bolts (bypasses all electronics).
*   **Safety**: If internal pressure > external, mechanical interlock prevents turning.

## 4. Language-Free Signaling
*   **Universal Symbols**: ISO standard icons for "Air", "Medical", "Biohazard".
*   **Audio Beacon**: Rhythmic "thump" (simulated heartbeat sound) audible through hull if occupant is alive but silent.
