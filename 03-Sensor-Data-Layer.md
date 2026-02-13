# 3. SENSOR & DATA LAYER

## Overview

The Sensor & Data Layer is the nervous system of the AUREXIS. It provides continuous, real-time awareness of internal conditions, structural integrity, external environment, and occupant health. This layer is designed with **redundancy, fault tolerance, and high precision**.

## Sensor Classification

Sensors are categorized into four critical domains:
1. **Environmental (Internal & External)**
2. **Structural & System Integrity**
3. **Biological & Health**
4. **Resource & Supply Monitoring**

## 1. Environmental Sensors

| Sensor ID | Type | Parameter | Range | Sampling Rate | Data Type | Failure Mode |
|:---|:---|:---|:---|:---|:---|:---|
| **ENV-INT-T1** | Thermocouple | Internal Temp | -10°C to 50°C | 1 Hz | 16-bit Float | Last Known Value |
| **ENV-INT-P1** | Barometer | Internal Pressure | 0.8 - 1.2 atm | 1 Hz | 16-bit Float | Alert AI |
| **ENV-EXT-T1** | RTD | External Temp | -270°C to 1000°C | 0.1 Hz | 32-bit Float | Redundant Switch |
| **ENV-EXT-P1** | Piezoelectric | External Pressure | 0 - 1100 bar | 1 Hz | 32-bit Float | Alert AI |
| **ENV-AIR-O2** | Electrochemical | O2 Concentration | 0 - 100% | 1 Hz | 12-bit Int | Safe Default (21%) |
| **ENV-AIR-CO2**| NDIR | CO2 Concentration | 0 - 5000 ppm | 1 Hz | 12-bit Int | Alert AI |
| **ENV-TOX-01** | MOS | Toxic Gas (CO, H2S) | ppm levels | 1 Hz | Bool/Float | Audible Alarm |
| **ENV-RAD-01** | Geiger-Muller | Ionizing Radiation | 0 - 100 Sv/hr | 1 Hz | 32-bit Float | Emergency Shielding |

## 2. Structural & System Sensors

| Sensor ID | Type | Parameter | Range | Sampling Rate | Data Type | Failure Mode |
|:---|:---|:---|:---|:---|:---|:---|
| **STR-STRN-01**| Strain Gauge | Hull Stress | 0 - Yield Point | 100 Hz | 16-bit Float | Logic Override |
| **STR-VIB-01** | Accelerometer | Vibration/Shock | 0 - 50g | 200 Hz | Vector3 | Log & Flag |
| **STR-H2O-01** | Conductivity | Water Intrusion | Wet/Dry | Interrupt | Boolean | **IMMEDIATE EVAC** |
| **PWR-VOLT-01**| Voltage Divider | Battery Voltage | 0 - 400V | 10 Hz | 16-bit Float | Switch Battery |
| **PWR-AMP-01** | Hall Effect | Current Draw | 0 - 100A | 10 Hz | 16-bit Float | Fuse Trip logic |
| **SYS-TEMP-01**| Thermistor | CPU/Battery Temp | 0 - 100°C | 1 Hz | 8-bit Int | Fan Max Speed |

## 3. Biological & Health Sensors (Per User)

| Sensor ID | Type | Parameter | Range | Sampling Rate | Data Type | Failure Mode |
|:---|:---|:---|:---|:---|:---|:---|
| **BIO-HR-01** | PPG Optical | Heart Rate | 30 - 220 bpm | 1 Hz | 8-bit Int | User Alert |
| **BIO-O2-01** | Pulse Ox | SpO2 | 70 - 100% | 1 Hz | 8-bit Int | User Check |
| **BIO-TEMP-01**| IR / Contact | Body Temp | 35 - 42°C | 0.1 Hz | 16-bit Float | Drift Check |
| **BIO-ACT-01** | IMU | Activity Level | Low/Med/High | 50 Hz | Vector3 | Ignore |
| **BIO-STR-01** | GSR | Stress/Galvanic | 0 - 100µS | 1 Hz | 16-bit Float | None |

## 4. Resource & Supply Sensors

| Sensor ID | Type | Parameter | Range | Sampling Rate | Data Type | Failure Mode |
|:---|:---|:---|:---|:---|:---|:---|
| **RES-H2O-L1** | Ultrasonic | Water Tank Level | 0 - 100% | 0.01 Hz | 8-bit Int | Manual Check |
| **RES-FOOD-W1**| Load Cell | Food Storage Wgt | 0 - 500kg | 0.01 Hz | 16-bit Float | Est. by Usage |
| **RES-O2-P1** | Pressure Xducer| O2 Tank Pressure | 0 - 300 bar | 0.1 Hz | 16-bit Float | Alert AI |
| **RES-WST-L1** | Capacitive | Waste Tank Level | 0 - 100% | 0.01 Hz | 8-bit Int | Stop Intake |

## Data Acquisition & Validation Strategy

### ADC & Signal Conditioning
- All analog signals pass through **Low-Pass Filters** (anti-aliasing)
- **16-bit ADC** used for high-precision environmental data
- **24-bit ADC** used for critical structural strain gauges

### Sensor Voting & Redundancy
For critical life-support sensors (O2, Pressure, Hull integrity):
- **Triple Modular Redundancy (TMR)** is applied.
- **Logic:** `Final_Value = Median(Sensor_A, Sensor_B, Sensor_C)`
- If one sensor deviates > 5% from others, it is flagged as **FAULTY** and ignored.

### Out-of-Range Handling
- **Soft Limit:** Warning to AI (e.g., Temp > 30°C)
- **Hard Limit:** Immediate Logic Override (e.g., Hull Pressure > Safety Factor)
- **Sensor Failure:** If output is 0 or Max INT for 5 cycles, trigger **Sensor Fault Protocol**.

## External Vision System

- **Cam-Ext-01 (Visible):** 4K 60fps, redundant
- **Cam-Ext-02 (IR/Thermal):** Night vision, thermal gradients
- **Cam-Ext-03 (LiDAR):** 3D mapping of immediate surroundings
- **Logic:** Physical shutters protect lenses during impact or extreme radiation events.

## Cyber-Physical Security for Sensors

- **Hardwired connections prioritize wireless** to prevent jamming/spoofing.
- **Analog signal verification:** Periodic injection of known reference voltage to verify calibration.
- **Encryption:** Any wireless health sensors use **AES-256** encryption.
- **Anomaly Detection:** AI monitors for "replay attacks" (looping data) or "impossible gradients" (e.g., temp rising 100°C in 1ms).

