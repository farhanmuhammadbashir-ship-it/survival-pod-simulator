# 27. Jarvis Interaction Protocol (JIP)

## 1. The Interaction Model
Unlike the previous "Command Line Menu", the new **Unified Jarvis Core** uses a **Conversational State Engine**.
*   **You don't press buttons.**
*   **You speak.** (Typed input simulates voice).
*   **The AI speaks back.** (With personality and context).

## 2. Capability Matrix
The AI is now aware of all previously implemented subsystems:

| Feature | Voice Trigger (Example) | AI Response Action |
| :--- | :--- | :--- |
| **Status Check** | "Report status", "How are we?" | Checks Power, O2, Hull. Reports anomalies. |
| **Medical** | "I'm hurt", "Scan me", "Medical" | Activates `19-Human-State` logic. Checks inventory. Deploys aid. |
| **Inventory** | "Check supplies", "Inventory" | Checks `26-Resource-Management` stock. Warns if low. |
| **Satellite** | "Call home", "Connect", "Help" | Aligns dish. Establishes Uplink. |
| **Emergency** | "Fire!", "Shields up!" | Activates `18-Zero-Interaction` safety protocols immediately. |
| **Users** | "Switch user", "Log off" | Checks `02-Multi-User-Management` database. |

## 3. Personality & Proactivity
The AI is no longer passive.
*   **Old System**: Waited for you to click "Medical".
*   **New System**: "Sir, I detect elevated heart rate. Shall I prepare a sedative?"
*   It performs random **"Sensor Sweeps"** in the background and reports minor fluctuations to keep you informed.

## 4. How to Use
1.  Run `run_jarvis.bat`.
2.  Wait for the "Neural Net" to initialize.
3.  **Talk to it.**
    *   *Try*: "Scan the area."
    *   *Try*: "I am injured."
    *   *Try*: "Call for help."
    *   *Try*: "Switch user."

This is the **Iron Man** experience you requested.
