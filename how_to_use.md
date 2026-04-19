# How to Use — AI Logistics Command Center

A step-by-step guide for running and interacting with the AI Logistics Tracking Dashboard.

---

## Prerequisites

- **Python 3.9+** installed
- **Gemini API Key** — Get one free at [Google AI Studio](https://aistudio.google.com/apikey)

---

## Step 1: Install Dependencies

Open a terminal in the project directory and run:

```bash
pip install -r requirements.txt
```

This installs: Streamlit, Folium (maps), Pandas, NumPy, Google GenAI SDK, and python-dotenv.

---

## Step 2: Configure Your API Key

Edit the `.env` file in the project root:

```
GEMINI_API_KEY=your_api_key_here
```

> **Note:** The AI query feature requires a valid Gemini API key. All other features (map, simulation, anomaly detection) work without it.

---

## Step 3: Launch the Dashboard

```bash
streamlit run app.py
```

The dashboard opens at **http://localhost:8501** in your default browser.

---

## Step 4: Using the Dashboard

### 🔹 Starting the Simulation

1. Look at the **sidebar** on the left (labeled "⚙️ Control Panel").
2. Click the **▶ Start** button under "Simulation."
3. The dashboard enters **LIVE** mode — new sensor data is generated every 5 seconds.
4. Watch the map markers move, KPIs update, and alerts appear.
5. Click **⏹ Stop** to pause at any time.

### 🔹 Understanding the Map

| Marker Color | Meaning |
|---|---|
| 🟢 Green | Shipment on schedule |
| 🟡 Orange | Warning — approaching threshold |
| 🔴 Red | Alert — delayed or temperature critical |
| 🔵 Blue | Delivered |

- **Click any marker** to see a popup with shipment details (route, cargo, temperature, status).
- **Dashed lines** show the planned route between origin and destination.
- **Cyan circles** = origin cities, **Red circles** = destination cities.

### 🔹 Reading the Shipment Status Table

The table shows all 5 active shipments with color-coded indicators:

| Column | What It Shows |
|---|---|
| Shipment | Shipment ID (SHP-001 through SHP-005) |
| Route | Origin → Destination city pair |
| Cargo | Type of cargo being transported |
| Temperature | Current temp reading with 🟢🟡🔴 indicator |
| Status | Current operational status |
| Last Update | Timestamp of the most recent reading |

### 🔹 Monitoring the Alert Center

The right panel shows active anomalies:

- **🔴 CRITICAL** — Immediate action required (temperature breach or major delay)
- **🟡 WARNING** — Monitor closely (approaching thresholds)

Alerts are sorted by severity (most critical first) and include:
- Which shipment is affected
- What the anomaly is (temperature value, km behind schedule)
- Recommended action

### 🔹 Using the AI Operations Assistant

This is the natural language query feature powered by Google Gemini.

> **💡 You can use the AI assistant anytime — even during live simulation!** When you click "Analyze", the simulation auto-pauses so you can read the response. Click "▶ Resume Simulation" to continue tracking.

**Quick Actions (one-click buttons):**
| Button | What It Does |
|---|---|
| 🚛 Which shipments are delayed? | Identifies all delayed shipments with details |
| ⚠️ Summarize current risks | Produces a structured risk briefing |
| 🌡️ Any temperature issues? | Reports all temperature threshold breaches |

**Custom Queries (type anything):**

Enter your question in the text box and click **🔍 Analyze**. Examples:

| Query | What You Get |
|---|---|
| "What's the status of SHP-003?" | Detailed status including temp, position, alerts |
| "Where is my shipment?" | Position summary of all active shipments |
| "Any risks right now?" | AI-generated risk summary with recommendations |
| "Is the vaccine shipment safe?" | Cold-chain compliance check for SHP-003 |
| "Compare SHP-001 and SHP-002" | Side-by-side status comparison |

### 🔹 Adjusting Settings

In the sidebar Control Panel:

| Control | Purpose |
|---|---|
| Refresh interval slider | Change auto-refresh speed (3–15 seconds) |
| Temp Warning / Critical | View current threshold values |
| System Stats | See total readings, tick count, active shipments |
| 🗑️ Reset Data | Clear all data and restart from scratch |

---

## Step 5: Scenario Walkthrough (Demo Script)

Follow this script to demonstrate all key features:

### Phase 1: Initial State (Tick 0–12)
1. Launch the app → Dashboard shows seeded data with 5 shipments.
2. All shipments should be **ON SCHEDULE** initially.
3. Map shows markers near origin cities.

### Phase 2: Start Simulation
1. Click **▶ Start** in the sidebar.
2. Watch markers move along routes on the map.
3. KPIs update every refresh cycle.

### Phase 3: Anomalies Emerge (Tick 15–30)
1. **SHP-002** (Chennai → Bangalore) starts falling behind → **DELAYED** status + delay alert.
2. **SHP-003** (Kolkata → Hyderabad) occasionally spikes temperature → **WARNING/CRITICAL** alerts.
3. Observe the Alert Center populating with CRITICAL and WARNING cards.

### Phase 4: AI Queries (simulation auto-pauses)
1. Click **🚛 Which shipments are delayed?** → Simulation pauses, AI identifies SHP-002 with distance behind.
2. Click **▶ Resume Simulation** → then click **⚠️ Summarize current risks** → Get a structured risk briefing.
3. Type: *"Is the vaccine shipment safe?"* → AI checks SHP-003's temperature history.

### Phase 5: Resume & Review
1. Click **▶ Resume Simulation** or **🗑️ Clear Response** to dismiss the AI answer.
2. Review the full status table and alert history.
3. Use AI to generate a final summary.

---

## Troubleshooting

| Issue | Solution |
|---|---|
| "ModuleNotFoundError: No module named 'folium'" | Run `pip install folium streamlit-folium` |
| "GEMINI_API_KEY not found" | Ensure `.env` file exists with valid key |
| Map not loading | Check internet connection (map tiles load from CartoDB) |
| Dashboard blank / no data | Click **🗑️ Reset Data**, then **▶ Start** |
| Port 8501 already in use | Run `streamlit run app.py --server.port 8502` |

---

## File Reference

| File | Purpose |
|---|---|
| `app.py` | Main dashboard entry point |
| `src/simulator.py` | IoT sensor data generation |
| `src/anomaly_detector.py` | Temperature + delay detection |
| `src/genai_engine.py` | Gemini AI integration |
| `utils/db.py` | SQLite database helpers |
| `utils/constants.py` | All configuration & routes |
| `.env` | API key storage |
| `data/shipments.db` | SQLite database (auto-created) |
