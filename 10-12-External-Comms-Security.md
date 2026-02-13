# 10. EXTERNAL AWARENESS & VISUALIZATION

## Overview

Occupants need to know what is happening outside to maintain situational awareness and hope. However, **direct viewing** might be dangerous (e.g., blinding radiation, deep sea darkness, terrifying destruction). The system mediates external reality.

## 1. Safety-Filtered Visualization
Windows are structural weaknesses. The AUREXIS uses **Virtual Windows** (OLED screens).

- **Augmented Reality Overlay:**
  - Raw feed: Pitch black ocean.
  - AR View: Terrain wireframe, sonar highlights of sea life, distance to surface.
- **Risk Indicators:**
  - **Green Border:** Environment Survivable (Safe to EVAC).
  - **Red Border:** Environment Hostile (Do NOT open).

## 2. "Rescue Probability" Display
To counter despair, the AI calculates and displays a **positive** metric.
- **Bad:** "We are stuck."
- **Good:** "Rescue Probability: 42% and rising. Search vessel detected within 50km."
- **Logic:** The AI never lies, but it frames data to maintain hope (unless preparing for immediate action).

---

# 11. COMMUNICATION & SATELLITE CONNECTIVITY

## Overview

The AUREXIS is not an island; it is a node in a rescue network.

## 1. Multi-Band Uplink
- **Sat-Com:** Low-Earth Orbit (Starlink/Iridium) for data/voice.
- **VLF (Very Low Frequency):** For underwater receiving (submarine mode).
- **LoRaWAN / Mesh:** For connecting to other nearby pods.

## 2. Emergency Beacons (EPIRB/PLB)
- **Active:** 406 MHz Global Distress Signal.
- **Passive:** Radar Reflectors deployed on tethers.

## 3. "Blackout Mode" Protocol
If the pod detects it is being hunted (e.g., War Zone survival):
- **Action:** Emission Control (EMCON). All radios OFF.
- **Passive Listen:** System only listens for encrypted "Handshake" from friendly forces.

---

# 12. CYBERSECURITY ARCHITECTURE

## Overview

The AUREXIS assumes it is operating in a hostile cyber-environment. An adversary may try to hack the pod to disable life support or hold occupants ransom.

## 1. The Air-Gapped Survival Core
**Rule:** The code that controls Oxygen and Airlocks has **NO PHYSICAL CONNECTION** to the internet / Satellite system.
- **Bridging:** Data moves from "Comms Module" to "Survival Core" via a **unidirectional optical diode**. Information flows IN, but code cannot change.

## 2. Zero-Trust Internal Network
- Every sensor and actuator has a crypto-chip.
- **Handshake:** "I am TempSensor #4, signed with Private Key X."
- **Spoof Defense:** If a hacker plugs in a laptop to the internal bus, the system ignores it because it lacks the manufacturer certificate.

## 3. AI Model Poisoning Defense
- **Frozen Weights:** The AI models are Read-Only. They cannot be "retrained" by malicious input data to ignore alarms.
- **Consensus:** 3 separate AI models (running on separate chips) vote. 1 hacked model is outvoted.

## 4. Intrusion Detection System (IDS)
- **Heuristic:** Monitors traffic patterns.
- **Alert:** "Unauthorized command sequence on Bus B."
- **Response:** **Bus Isolation.** The affected subsystem is physically disconnected from the main controller and runs on local backup logic.

