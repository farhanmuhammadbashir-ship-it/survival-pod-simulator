# 7. EMERGENCY RELEASE & EVACUATION SYSTEM

## Overview

The Emergency Release System is the pod's "eject button." It is designed to safely remove occupants from a compromised AUREXIS when staying implies 100% fatality. The system balances **speed of escape** with **survivability of the environment**.

## Evacuation Mechanisms

### 1. The Survival Spheres (Individual)
Instead of ejecting the whole pod (which might be heavy/damaged), the AUREXIS contains **Personal Survival Spheres (PSS)**.
- **Capacity:** 1 Person per sphere.
- **Protection:** Hard-shell, buoyant, insulated, pressurized.
- **Resources:** 24h O2, beacon, thermal blanket.
- **Deployment:** Explosive bolts blow outer hatches; hydraulic rams eject spheres.

### 2. Whole-Pod Surface Blow (Submersible Mode)
- **Mechanism:** Emergency ballast tank dump (compressed air blows out all water).
- **Result:** Max positive buoyancy to surface rapidly.
- **Risk:** Decompression sickness (mitigated by pressurizing internal cabin during ascent).

### 3. Separation Bolts (Space/Orbital)
- **Mechanism:** Pyrotechnic separation from docking adapters or service modules.
- **Propulsion:** Cold-gas thrusters (Nitrogen) provide separation velocity.

---

## Decision Logic: "Stay or Go?"

The logic follows a rigid probability tree calculated by the **ED-AI (Emergency Decision)** and verified by **DLD**.

**Formula:** `P(Survival_Eject) > P(Survival_Stay)`

### Scenarios:

**A. Fire in Cabin (Uncontrollable)**
- **Stay:** 0% Survival (Smoke/Heat).
- **Eject:** 80% Survival (Depends on ext environment).
- **Decision:** **IMMEDIATE EJECT.**

**B. Toxic External Environment (e.g., Space Vacuum / Deep Sea)**
- **Hull Breach:**
  - If sealable: **STAY & SEAL.**
  - If unsealable: **DON SUITS -> EJECT.** (Ejecting without suits = 0% survival).
- **Note:** The system will **LOCK** ejection handles if users are not detecting as "Suited Up" in a vacuum scenario.

**C. Safe Zone Detection**
- Sensors (Sonar/Lidar) scan for solid ground or surface.
- **Logic:** Do not eject into a lava flow or crushing pressure depth.
- If "Nowhere Safe": **STAY** (Hunker down mode is safer than certain death outside).

---

## Activation Methods

1. **Automatic (AI + DLD):**
   - Triggered by: Structural Disintegration, Total Fire, Imminent Explosion.
   - Countdown: 10 seconds (Audio warning: "EJECTION IN 10...").
   
2. **Manual (Captain's Key):**
   - Requires: Physical Key Turn + Button Press.
   - Override: Bypasses all "Safe Zone" checks (Human discretion).

3. **Remote (Rescue Command):**
   - Authenticated encrypted signal from Rescue Team.
   - Used if crew is incapacitated.

## Post-Ejection Behavior
Once ejected, the Personal Spheres:
1. **Beacon Mode:** Activate GPS/Sonar/Radio SOS.
2. **Stabilize:** Gyros keep user upright.
3. **Hibernate:** Minimize O2 usage; user instructed to sleep.

