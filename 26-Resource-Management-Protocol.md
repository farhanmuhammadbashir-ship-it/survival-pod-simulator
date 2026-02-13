# 26. Resource Management & Satellite Uplink Protocol

## 1. The Challenge
Survival is finite. Oxygen tanks empty, medical kits run dry, and batteries fade. A "smart" pod must not only track these but act when they reach **Critical Zero**.

## 2. Inventory Tracking System
The AUREXIS continuously monitors:
*   **Consumables**: Water (L), Rations (kCal), O2 (Psi).
*   **Medical**: Morphine, Epinephrine, Bandages, Bio-Gel.
*   **Power**: Main Battery (kWh), Backup Cell (kWh).

## 3. The "Out of Stock" Logic (OOS-L)
When a user attempts to use a depleted resource (e.g., "AUREXIS, apply bandage"):

1.  **Check Stock**: `IF MedKit == 0`.
2.  **User Alert**: "WARNING: Medical Supplies Depleted."
3.  **Suggestion Engine**: "I cannot treat the wound locally. Shall I request a drone drop?"
4.  **Action**: User confirms -> Satellite Uplink Initiated.

## 4. Satellite Uplink & Resupply
This feature allows the pod to "phone home" even when local resources fail.

### 4.1 Connection Priority
1.  **Low Orbit Satellites (Starlink/Iridium)**: Visual/Voice Comms.
2.  **High Orbit (Geostationary)**: Text/Data Only (Backups).
3.  **Mesh Network**: Connect to other nearby AUREXIS pods to relay signal.

### 4.2 The "Amazon of Survival"
*   **Request**: "Critical Medical Resupply (Type A)."
*   **Targeting**: GPS coordinates broadcasted.
*   **Delivery**: Autonomous Drone Drop (ETA calculated based on nearest hub).
*   **User Feedback**: "Resupply inbound. ETA 45 minutes. Conserve energy."

## 5. Interaction Demonstration
This logic is now **LIVE** in the demo.
*   Run `aurexis_main_control.py`.
*   Select "Medical Bay".
*   Use all medkits until stock is 0.
*   Watch the system prompt you for Satellite Uplink.
