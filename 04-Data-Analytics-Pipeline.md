# 4. DATA SCIENCE & ANALYTICS PIPELINE

## Overview

The Data Science Pipeline transforms raw sensor telemetry into actionable survival intelligence. It is responsible for **cleaning, analyzing, predicting, and storing** system data to prevent critical failures before they happen.

## Pipeline Architecture

```mermaid
graph LR
    A[Raw Sensor Data] --> B[Ingestion & Validation]
    B --> C[Noise Filtering]
    C --> D[Feature Extraction]
    D --> E[Time-Series DB]
    D --> F[Real-Time Analytics]
    F --> G[Predictive Models]
    G --> H[AI Decision Engine]
```

## 1. Data Acquisition & Validation (The Gatekeeper)

**Ingestion Rate:** ~500 MB/day (raw)
**Buffer:** 5-minute circular buffer for immediate crash dumping.

**Validation Rules:**
1. **Range Check:** Is value within physical distinct possibility?
   - *Example:* `BodyTemp > 60°C` → **INVALID**
2. **Gradient Check:** Is the rate of change physically possible?
   - *Example:* `Pressure drops 50% in 1ms` → **SENSOR_ERROR** or **EXPLOSION** (Cross-reference needed)
3. **Consistency Check:** Do related sensors agree?
   - *Example:* `Temp rises` but `Pressure constant` in sealed volume → **Warning**

## 2. Noise Filtering & Pre-processing

- **Moving Average (SMA-5):** For display values (UI) to prevent jitter.
- **Kalman Filters:** For navigation and structural stress data to estimate true state from noisy measurements.
- **Debouncing:** For digital switch sensors (e.g., door open/close).

## 3. Storage Layer (TimeStamp Series)

To optimize storage for long missions (6 months):
- **Hot Storage (RAM):** Last 1 hour of full-resolution data.
- **Warm Storage (SSD):** Last 7 days, downsampled to 1Hz.
- **Cold Storage (Archive):** >7 days, downsampled to 1 min + Anomaly Events (Full Res).

**Compression:** Delta-encoding (Gorilla or similar) to reduce size by ~90%.

## 4. Analytics & Methods

### A. Trend Analysis (Linear & Polynomial Regression)
- **Goal:** Detect slow leaks or degradation.
- **Application:**
  - Oxygen tank pressure decay rate vs. usage.
  - Battery capacity fade over charge cycles.
- **Alert:** "Projected O2 depletion in 14 days (previous est: 16 days)."

### B. Anomaly Detection (Isolation Forests / Autoencoders)
- **Goal:** specific "unknown unknowns" - things that look weird but aren't programmed failures.
- **Technique:** Unsupervised learning model trained on "Normal" operation data.
- **Trigger:** Reconstruction error > Threshold.
- **Response:** "Anomaly in subsystem C - Vibrations matching pattern 'Unknown'."

### C. Predictive Risk Modeling (LSTM / GRU)
- **Goal:** Forecast future states based on complex history.
- **Inputs:** Temp + Pressure + Power Draw + External Conditions.
- **Output:** Probability of component failure in next 24h.
- **Example:** "High probability (85%) of HVAC failure in < 4 hours due to rising current draw + decreasing airflow."

## 5. Specific Predictive Models

### I. Resource Depletion Model
- **Algorithm:** Time-series forecasting (Prophet or ARIMA).
- **Function:** continually updates "Days Remaining" for Food, Water, O2, Power.
- **Adaptive:** Adjusts consumption factors based on current user health/activity.

### II. Health Degradation Prediction
- **Algorithm:** Random Forest Classifier.
- **Features:** HRV trends, Sleep quality (last 3 days), O2 levels, Stress markers.
- **Output:** Risk score (0-100) for Medical Emergency.
- **Action:** If Risk > 70, suggest preventative rest/medication.

### III. Environmental Worsening Forecast
- **Algorithm:** Vector Autoregression (VAR).
- **Context:** Predicts external conditions (storm severity, temp drop).
- **Action:** Pre-emptive heating/cooling or structural bracing.

## 6. Adaptive Thresholds

Static thresholds (e.g., "Alert at 10% battery") are insufficient.
**Dynamic Thresholding:**
- If **External Environment** is hostile, Battery Alert moves from 10% → 30%.
- If **Rescue** is 2 days away, Rationing Threshold tightens automatically.

## 7. Data Privacy (Black Box)

- **Audit Log:** Every AI decision and critical sensor value is hashed and written to a separate, write-only "Black Box" partition.
- **Use Case:** Post-incident analysis (like a Flight Data Recorder).
- **Encryption:** User medical data is encrypted at rest (AES-256).

