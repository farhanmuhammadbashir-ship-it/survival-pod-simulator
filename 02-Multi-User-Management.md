# 2. MULTI-USER MANAGEMENT SYSTEM

## Overview

The Multi-User Management System ensures fair, optimal, and ethical resource allocation among all pod occupants. It balances individual needs with collective survival while maintaining human dignity and autonomy.

## User Identification & Profiling

### User Registration

Each occupant is registered upon entry with:

**Biometric Identification:**
- Fingerprint scan
- Facial recognition
- Voice profile
- Retinal scan (backup)

**Medical Profile:**
- Age, sex, weight, height
- Pre-existing conditions
- Current medications
- Allergies
- Blood type
- Medical history summary

**Baseline Health Metrics:**
- Resting heart rate
- Blood pressure
- Oxygen saturation (SpO2)
- Body temperature
- Stress markers

**Resource Requirements:**
- Caloric needs (based on age, weight, activity)
- Water requirements
- Oxygen consumption baseline
- Special dietary needs
- Medical supply requirements

### Individual Health Monitoring

**Continuous Tracking (Per User):**
- Real-time heart rate and variability
- Blood oxygen saturation
- Blood pressure (periodic automated checks)
- Body temperature
- Respiratory rate
- Activity levels
- Sleep quality and duration
- Stress indicators (cortisol proxies, behavior analysis)
- Fatigue scores

**Health Status Categories:**
- HEALTHY: All vitals normal
- MONITORED: One minor deviation
- AT_RISK: Multiple deviations or one major
- CRITICAL: Immediate intervention required

## Resource Allocation Logic

### Allocation Principles

1. **Survival First**: Critical needs always met before comfort
2. **Equity**: Base allocation equal per person
3. **Need-Based**: Extra resources for medical necessity
4. **Efficiency**: Minimize waste, optimize usage
5. **Transparency**: Users see allocation rationale

### Oxygen Allocation

**Base Allocation:**
- Each user: 550-750 L/day (varies by activity)
- Calculated by: `BaseO2 = (0.75 * bodyWeight_kg + age_adjustment + activity_multiplier)`

**Dynamic Adjustment:**
```
IF user.healthStatus == CRITICAL THEN
    user.oxygen_priority = 1
ELSE IF user.healthStatus == AT_RISK THEN
    user.oxygen_priority = 2
ELSE IF user.activity == HIGH THEN
    user.oxygen_priority = 3
ELSE
    user.oxygen_priority = 4
END IF
```

**Total Oxygen Management:**
- Monitor O2 levels continuously
- If O2 < 21% AND reserves < 24hr:
  - Reduce activity for all LOW_PRIORITY users
  - Alert all users to oxygen conservation
  - AI recommends sleep schedules to reduce consumption

### Water Allocation

**Base Allocation:**
- Minimum: 2 liters/day per person (survival)
- Standard: 3.5 liters/day per person (health maintenance)
- Adjusted for: temperature, activity, medical needs

**Priority Logic:**
```
DailyWater_per_user = BASE_WATER

IF environment.temperature > 30°C THEN
    DailyWater_per_user += 1.0 L
END IF

IF user.medicalCondition == FEVER OR DIARRHEA THEN
    DailyWater_per_user += 1.5 L
    user.water_priority = CRITICAL
END IF

IF totalWaterRemaining < (occupants * 7 days * 2L) THEN
    DailyWater_per_user = 2.0 L  // Survival rationing
    alert_users("Water rationing in effect")
END IF
```

### Food Allocation

**Caloric Needs Calculation:**
```
BasalMetabolicRate = 10 * weight_kg + 6.25 * height_cm - 5 * age + sex_offset

ActivityMultiplier = {
    SEDENTARY: 1.2,
    LIGHT: 1.375,
    MODERATE: 1.55
}

DailyCalories = BMR * ActivityMultiplier
```

**Rationing Tiers:**
- **Tier 1 (Reserves > 30 days)**: Full caloric needs + comfort foods
- **Tier 2 (15-30 days)**: Full caloric needs, limited comfort
- **Tier 3 (7-15 days)**: 90% caloric needs
- **Tier 4 (< 7 days)**: Survival minimum (1200-1500 cal/day)

**Medical Exceptions:**
- Diabetic users: Receive appropriate carbohydrates and insulin
- Pregnant/nursing: +300-500 calories
- Injured/recovering: +200 calories, extra protein

### Power Allocation

**Per-User Power Budget:**
- Personal device charging: 50W-hr/day
- Entertainment access: proportional to total availability
- Exercise equipment: scheduled time-slots
- Personal heating/cooling: adjusted by need

**Conservation Mode:**
```
IF batteryLevel < 30% AND solarCharging < 100W THEN
    Disable: entertainment, non-critical personal devices
    Enable: life support only (O2, temp control, health monitors)
    Notify: users of power crisis
END IF
```

## Conflict Resolution Logic

### Scenario 1: Limited Resource Contention

**Example: Two users want the exercise equipment simultaneously**

```
1. Check scheduled reservations
2. If no reservation:
   a. User who exercised least recently gets priority
   b. If tie, user with highest stress score gets priority
   c. If still tie, lottery system
3. Loser offered next available slot with priority
```

### Scenario 2: Medical Emergency Requiring Extra Resources

**Example: One user develops infection requiring extra oxygen**

```
1. AI classifies user as CRITICAL priority
2. All other users notified: "Medical emergency - temporary resource reallocation"
3. Critical user receives needed oxygen
4. Other users' allocation reduced proportionally
5. AI recommends reduced activity for others
6. Situation reviewed every 4 hours
7. Return to normal when crisis resolved
```

### Scenario 3: Interpersonal Conflict

**AI Detection:**
- Monitors voice stress
- Detects argument keywords
- Observes physical separation patterns

**Intervention:**
```
IF conflict_detected THEN
    1. Alert Psychology AI
    2. Offer mediation session
    3. Suggest separate rest periods
    4. Provide calming entertainment
    5. Monitor stress levels
    6. If conflict escalates → recommend assigned time in separate zones
END IF
```

## Fairness Algorithms

### Resource Equity Score

Each user has a continuously calculated equity score:

```
EquityScore = Σ(resources_received) / Σ(resources_deserved)

Where:
- resources_deserved = base_need + medical_need + age_adjustment
- resources_received = actual allocated amount
```

**Target: All users maintain EquityScore between 0.95 - 1.05**

If any user falls below 0.90:
- System alerts AI
- Reallocation analysis performed
- Justification logged
- Users notified if intentional (medical need elsewhere)

### Time-Based Fairness

For shared amenities (entertainment, exercise, cooking):

```
FairnessIndex = (user_usage_hours / total_hours_available) / (1 / num_users)

Target: FairnessIndex ≈ 1.0 for all users

IF user_FairnessIndex < 0.7 FOR 3 days THEN
    Grant priority scheduling for next 2 days
END IF
```

## Multi-User Decision Making

### Voting System

For non-critical decisions:
- Entertainment selection
- Temperature preferences (within safe range)
- Meal choices (when multiple options available)

**Implementation:**
```
majority_vote = mode(user_preferences)
minority_accommodation = offer_alternatives OR time_sharing

Example:
- 3 users want 22°C, 1 wants 24°C
- Set temp to 22°C
- Offer personal heated blanket to dissenting user
```

### Emergency Decisions

In life-critical situations:
- AI makes immediate decision
- Digital logic validates
- Users informed but NOT consulted (time-critical)
- Decision logged with full justification
- Post-crisis review conducted

## User Privacy & Dignity

### Private Zones

- Physical curtain/partition for sleeping areas
- Audio privacy (white noise generation)
- Medical data visible only to AI and user (optional sharing)

### Dignity Preservation

- Toilet/hygiene facilities with privacy
- Personal item storage (limited)
- Ability to decline non-critical monitoring
- Respect for cultural/religious needs (dietary, prayer time)

## System Capacity Limits

### Optimal Capacity: 4 Users

- Resources last longest
- Social dynamics manageable
- Fair allocation easiest

### Maximum Capacity: 8 Users

- Resource depletion 2x faster
- Increased conflict probability
- Tighter rationing necessary
- Requires stricter scheduling

### Emergency Overcapacity (>8 Users)

```
IF occupants > 8 THEN
    mode = EMERGENCY_OVERCAPACITY
    ration_all_resources = TRUE
    priority_medical_only = TRUE
    notify_rescue = URGENT
    evacuation_prep = ACTIVE
END IF
```

## User Interface Dashboard

Each user sees:

**Personal Panel:**
- Current health status
- Resource allocation today
- Remaining reserve estimate
- Schedule (exercise, entertainment, meals)
- Privacy controls

**Collective Panel:**
- Total pod status
- Shared resource levels
- Environmental conditions
- Estimated time to evacuation/rescue

**Transparency:**
- Why allocation decisions were made
- How fairness is maintained
- Current pod priorities
