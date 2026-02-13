# 22. Public & Anonymous Usage Mode

## 1. Concept: "The Lifeboat Has No Owner"
In a catastrophic failure (e.g., city-wide flood, earthquake), AUREXIS units deployed in public spaces must be accessible to **anyone**, regardless of subscription status or identity.

## 2. Access Modes

### 2.1 Private Mode (Default)
*   **Locked**.
*   **Owner**: Biometric ID / Key / Voice Command required.
*   **Network**: Encrypted private link.

### 2.2 Public Disaster Mode (Auto-Triggered)
*   **Trigger**:
    *   Civil Defense Broadcast (EAS Alert).
    *   detectable external catastrophe (e.g., Seismic > 7.0, Radiation > Threshold).
    *   Manual "Emergency Override" break-glass switch (physical).
*   **Status**: **UNLOCKED**.
*   **User Identity**: "Anonymous Survivor #1".
*   **Data Policy**: No recording of personal data. Only vitals/location transmitted.

## 3. The "Guest" Experience
When an anonymous user enters:
1.  **Welcome Message**: "Shelter Active. You are safe. Stay calm."
2.  **Immediate Assessment**: "Are you injured? Say Yes or No."
3.  **Resource Allocation**:
    *   Standard rations unlocked.
    *   Medical kit unlocked.
    *   Satellite phone: "Emergency calls only (911/Rescue)".

## 4. Anti-Abuse Logic
To prevent hijacking or vandalism in Public Mode:
*   **Destination Lock**: User cannot change GPS destination (if mobile).
*   **Comms Lock**: No internet browsing/entertainment. Bandwidth reserved for distress signals.
*   **Time Limit**: If purely changing batteries/shelter (non-critical), system may request vacancy after 24h if other distress signals are nearby (Concept: "Digital Triage").

## 5. Post-Event Sanitization
After the user leaves or is rescued:
*   **Wipe Data**: All voice logs/biometrics usually deleted.
*   **Maintenance Signal**: "Unit used. Cleaning/Restock required."
*   **Lock**: Revert to Private Mode only after authorized reset.
