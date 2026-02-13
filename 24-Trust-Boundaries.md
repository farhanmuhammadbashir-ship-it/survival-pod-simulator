# 24. Trust Boundaries & Cybersecurity Architecture

## 1. The Question: "Who is in Charge?"
In a survival system, clarity of command is critical. This document defines the **Trust Boundaries**—the hard limits on what software, hardware, and humans can do.

## 2. Trust Boundary Diagram
This diagram illustrates the separation between the **Life-Critical Core** (Hardened) and the **User Interface Layer** (Flexible/Vulnerable).

```mermaid
graph TD
    subgraph "Untrusted User Zone (Layer 3)"
        UI[Touchscreen / App Interface]
        Voice[Voice Recognition Module]
        Net[Public Internet / WiFi]
        BT[Bluetooth Sensors]
    end

    subgraph "Trusted Logic Zone (Layer 2)"
        AI[AI Governance Engine]
        EOE[Environment Override Engine]
        Log[Black Box Recorder]
    end

    subgraph "Hardened Survival Core (Layer 1 - AIR GAPPED)"
        Bio[Biometric Verification Unit]
        Life[Life Support Controller (O2, Temp)]
        Act[Physical Actuators (Door Bolts, Valves)]
        Radio[Emerg. Beacon (Hardware Switch)]
    end

    %% Connections
    UI -->|Request| AI
    Voice -->|Command| AI
    Net -.->|Updates (Signed Only)| AI

    AI -->|Validated Command| EOE
    EOE -->|Safety Check Passed| Life
    EOE -->|Safety Check Passed| Act

    %% Critical Overrides
    Bio -->|Override Authority| EOE
    Life -->|Vitals Critical| EOE

    %% Attack Vectors Blocked
    Net -.-x|HACK ATTEMPT| Life
    Net -.-x|HACK ATTEMPT| Act
    UI -.-x|Dangerous Command| Life
```

## 3. The Three Layers of Trust

### Layer 1: The Hardened Core (The "Lizard Brain")
*   **Components**: Life Support Microcontroller, Door Mechanism, Emergency Beacon.
*   **Connectivity**: **PHYSICALLY DISCONNECTED** from the Internet.
*   **Authority**: Absolute.
*   **Cybersecurity**: Cannot be hacked remotely because it has no receiver. It only accepts serial commands from Layer 2 if they match a specific checksum.

### Layer 2: The Trusted Logic (The "Pilot")
*   **Components**: AUREXIS Main CPU, AI Governance, Environment Override Engine.
*   **Connectivity**: Local network only.
*   **Authority**: High, but subject to Layer 1 physics checks.
*   **Role**: Validates user requests against environmental data.

### Layer 3: The Untrusted Zone (The "Passenger")
*   **Components**: WiFi/Bluetooth interfaces, Mobile App, Voice Assistant.
*   **Connectivity**: Internet-facing.
*   **Authority**: **ZERO**. Can only *request* actions.
*   **Risk**: If this layer is hacked, the hacker can only *ask* for the door to open. The Layer 2 EOE will reject the request because the Layer 1 sensors detect a vacuum outside.

## 4. Cyber-Attack Survival
*   **Scenario**: malicious actor hacks the WiFi and tries to vent the oxygen.
*   **Defense**:
    1.  Hacker sends "Vent O2" command via WiFi.
    2.  Layer 3 passes request to Layer 2.
    3.  Layer 2 (EOE) checks Layer 1 sensors.
    4.  Layer 1 says "External Pressure = Vacuum".
    5.  Layer 2 **REJECTS** command.
    6.  Layer 1 continues pumping O2.
*   **Outcome**: System safe. Hacker frustrated.
