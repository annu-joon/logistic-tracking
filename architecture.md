# Architecture — AI Logistics Command Center

This document describes the technical architecture of the AI Logistics Tracking Dashboard, a full-stack Python application that simulates real-time IoT sensor data, detects operational anomalies, and leverages Generative AI for natural language querying.

## System Architecture Diagram

```mermaid
flowchart TD
    subgraph IoT Simulation Layer
        SIM["simulator.py"]
        GPS["GPS Sensor (Lat/Lng)"]
        TEMP["Temperature Sensor (°C)"]
        MOT["Motion/Vibration Sensor (g)"]
        
        SIM --> GPS
        SIM --> TEMP
        SIM --> MOT
    end
    
    subgraph Data Persistence
        DB[("SQLite — shipments.db")]
        
        GPS --> DB
        TEMP --> DB
        MOT --> DB
    end
    
    subgraph Anomaly Detection Engine
        AD["anomaly_detector.py"]
        TD["Temperature Breach Detector"]
        DD["Delay Detector (Haversine)"]
        SS["Status Classifier"]
        
        DB --> AD
        AD --> TD
        AD --> DD
        TD --> SS
        DD --> SS
    end
    
    subgraph Streamlit Dashboard
        UI["app.py — Main UI"]
        MAP["Folium Live Map"]
        TBL["Shipment Status Table"]
        KPI["KPI Metrics Row"]
        ALR["Alert Center Panel"]
        
        SS --> UI
        DB --> UI
        UI --> MAP
        UI --> TBL
        UI --> KPI
        UI --> ALR
    end
    
    subgraph GenAI Engine
        GE["genai_engine.py"]
        CTX["Context Builder"]
        API["Google Gemini 3.1 API"]
        
        DB --> CTX
        SS --> CTX
        CTX --> GE
        GE --> API
        API --> UI
    end
```

## Component Breakdown

### 1. IoT Simulation Engine (`src/simulator.py`)

* **Technology:** NumPy for statistical distributions, datetime for timestamping.
* **Role:** Simulates 5 concurrent shipments traversing predefined Indian logistics routes. Each simulation "tick" generates one sensor reading per shipment containing:
  - **GPS coordinates** — Interpolated positions along waypoint-based routes with ±0.008° random jitter to simulate real GPS noise.
  - **Temperature** — Normal distribution (mean 5°C, std 1.5°C) for cold-chain cargo, with deliberate spike injection on SHP-003 (15% probability per tick).
  - **Vibration/Motion** — Normal distribution (mean 1.5g, std 0.6g) simulating road conditions, with rough-road spikes on SHP-002.
* **Design Decisions:**
  - Waypoint interpolation uses linear segment-based progress (0.0→1.0) for smooth, realistic movement.
  - SHP-002 runs at 40% speed factor to deliberately trigger delay anomalies.
  - Data is persisted to SQLite on every tick, enabling historical queries.

### 2. Data Persistence Layer (`utils/db.py`)

* **Technology:** SQLite3 (lightweight, zero-config, file-based).
* **Role:** Provides the single source of truth for all sensor readings. Functions include:
  - `init_db()` — Schema creation with automatic migration.
  - `insert_reading()` — Atomic writes per sensor reading.
  - `get_latest_readings()` — Efficient "latest per shipment" query using self-join on MAX(id).
  - `get_all_readings()` — Full history retrieval for AI context building.
  - `clear_all_data()` — Reset capability for demo scenarios.
* **Schema:** 11 columns including `shipment_id`, `timestamp`, `latitude`, `longitude`, `temperature`, `vibration`, `status`, `expected_lat`, `expected_lng`, `tick_number`.
* **Why SQLite:** Chosen over CSV for concurrent read/write safety, indexed queries, and structured schema — while remaining zero-infrastructure (no server needed).

### 3. Anomaly Detection Engine (`src/anomaly_detector.py`)

* **Technology:** Pure Python with math (Haversine formula), pandas for DataFrame operations.
* **Role:** Runs two independent detectors on real-time sensor data:
  
  **Temperature Breach Detection:**
  - WARNING threshold: ≥ 8°C (approaching risk for cold-chain cargo)
  - CRITICAL threshold: ≥ 10°C (immediate intervention required)
  - Each alert includes cargo type, severity, and recommended action.
  
  **Delay Detection (Haversine Distance):**
  - Compares actual GPS position vs. expected position using great-circle distance.
  - WARNING: ≥ 10 km behind schedule.
  - CRITICAL: ≥ 15 km behind schedule.
  - Uses the Haversine formula (Earth radius: 6,371 km) for geodetically accurate distance.

* **Status Classifier:** Combines both detectors to assign a unified status:
  `on_schedule` → `warning` → `delayed` → `alert` → `delivered`

### 4. Streamlit Dashboard (`app.py`)

* **Technology:** Streamlit (reactive UI), Folium + streamlit-folium (interactive maps), custom CSS.
* **Role:** Serves as the operations command center with four functional areas:
  
  | Section | Components | Data Source |
  |---|---|---|
  | KPI Row | Active Shipments, On-Schedule %, Alert Count, Avg Temp | Latest readings |
  | Live Map | CartoDB dark tiles, color-coded markers, route polylines | Latest readings + routes |
  | Status Table | st.dataframe with emoji status/temp indicators | Latest readings |
  | Alert Center | Severity-sorted CRITICAL/WARNING cards | Anomaly detector output |
  
* **Auto-Refresh:** Uses `time.sleep(interval) + st.rerun()` loop when simulation is active, configurable from 3–15 seconds via sidebar slider.
* **Theme:** Premium dark-mode operations aesthetic via `.streamlit/config.toml` and 200+ lines of custom CSS.

### 5. GenAI Engine (`src/genai_engine.py`)

* **Technology:** Google Generative AI SDK (`google.generativeai`), Gemini 3.1 Flash Lite Preview model.
* **Role:** Transforms raw operational data into natural language insights via Retrieval-Augmented Generation (RAG)-like context injection:
  
  **Context Building Pipeline:**
  1. Serialize latest sensor readings (GPS, temp, vibration, status) per shipment.
  2. Serialize active alerts with severity and descriptions.
  3. Append static route metadata (origin, destination, cargo type).
  4. Inject into a system prompt defining the AI as a "Logistics Operations Analyst."
  
  **Supported Query Types:**
  - Specific shipment queries: *"What's the status of SHP-003?"*
  - Fleet-wide queries: *"Which shipments are delayed?"*
  - Risk summaries: *"Summarize current operational risks."*
  - Sensor queries: *"Any temperature issues?"*

## Data Flow Summary

```
Every 5 seconds (configurable):
  simulator.py → generates readings → writes to SQLite
  ↓
  app.py reads latest from SQLite
  ↓
  anomaly_detector.py evaluates readings → produces alerts
  ↓
  Dashboard renders: Map + Table + Alerts + KPIs
  ↓
  (On user query) genai_engine.py builds context → calls Gemini → returns analysis
```

## Configuration

All tunable parameters are centralized in `utils/constants.py`:

| Category | Parameter | Default | Description |
|---|---|---|---|
| Temperature | `TEMP_WARNING_THRESHOLD` | 8.0°C | Warning trigger |
| Temperature | `TEMP_CRITICAL_THRESHOLD` | 10.0°C | Critical trigger |
| Delay | `DELAY_THRESHOLD_KM` | 15.0 km | Critical delay distance |
| Delay | `DELAY_WARNING_THRESHOLD_KM` | 10.0 km | Warning delay distance |
| Simulation | `SIMULATION_INTERVAL_SECONDS` | 5s | Data generation rate |
| Simulation | `GPS_JITTER_DEG` | 0.008° | GPS noise amplitude |
| Speed | `SPEED_SLOW_FACTOR` | 0.4x | Delay shipment speed |
