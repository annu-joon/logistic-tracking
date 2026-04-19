# 🚚 AI Logistics Command Center

An AI-powered logistics tracking dashboard that simulates real-time IoT sensor data (GPS, temperature, vibration/motion), detects anomalies, and provides natural language insights via Gemini AI — built for Operations Managers who need quick visibility into shipment status.

> 📄 **[Architecture](architecture.md)** · 📄 **[Business Benefits](benefit.md)** · 📄 **[How to Use](how_to_use.md)**

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                    STREAMLIT DASHBOARD                        │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────────────┐  │
│  │  Folium   │  │  Status      │  │  GenAI Command        │  │
│  │  Live Map │  │  Table +     │  │  Center               │  │
│  │           │  │  KPI Cards   │  │  (Gemini 3.1 Flash)   │  │
│  └─────┬────┘  └──────┬───────┘  └───────────┬───────────┘  │
│        │               │                      │              │
│        └───────────────┼──────────────────────┘              │
│                        │                                     │
│                 ┌──────┴──────┐                               │
│                 │  SQLite DB  │                               │
│                 │  (data/)    │                               │
│                 └──────┬──────┘                               │
│                        │                                     │
│        ┌───────────────┼───────────────┐                     │
│        │               │               │                     │
│  ┌─────┴─────┐  ┌──────┴──────┐  ┌────┴─────┐              │
│  │ Simulator │  │  Anomaly    │  │  GenAI   │              │
│  │ (IoT)     │  │  Detector   │  │  Engine  │              │
│  └───────────┘  └─────────────┘  └──────────┘              │
└──────────────────────────────────────────────────────────────┘
```

---

## ✨ Features

| Feature | Description |
|---|---|
| **Live Tracking Map** | Folium map with CartoDB dark tiles showing real-time shipment positions |
| **IoT Simulation** | GPS + temperature + vibration/motion sensor data for 5 shipments across Indian logistics corridors |
| **Anomaly Detection** | Temperature breach (cold chain) + delay detection (Haversine distance) |
| **Alert Center** | Real-time alerts with CRITICAL/WARNING severity levels |
| **GenAI Insights** | Natural language Q&A powered by Gemini 3.1 Flash Lite |
| **KPI Dashboard** | Active shipments, on-schedule rate, alert count, avg temperature |
| **Dark Theme** | Premium operations-center aesthetic |

---

## 🗺️ Simulated Routes

| Shipment | Route | Cargo | Notes |
|---|---|---|---|
| SHP-001 | Mumbai → Delhi | Pharmaceuticals | Normal shipment |
| SHP-002 | Chennai → Bangalore | Electronics | ⚠️ Deliberately slow (delay demo) |
| SHP-003 | Kolkata → Hyderabad | Vaccines (Cold Chain) | 🌡️ Temperature spike prone |
| SHP-004 | Pune → Ahmedabad | Auto Parts | Normal shipment |
| SHP-005 | Delhi → Jaipur | Textiles | Normal shipment |

---

## 🚀 Setup

### Prerequisites
- Python 3.9+
- Gemini API key ([Get one here](https://aistudio.google.com/apikey))

### Installation

```bash
# Clone & navigate
cd logistic_tracking

# Install dependencies
pip install -r requirements.txt

# Set API key
# Edit .env file and add your Gemini API key:
# GEMINI_API_KEY=your_key_here

# Run
streamlit run app.py
```

### Environment Variables

| Variable | Required | Description |
|---|---|---|
| `GEMINI_API_KEY` | Yes (for AI features) | Google Gemini API key |

---

## 📁 Project Structure

```
logistic_tracking/
├── .env                        # API key (gitignored)
├── .gitignore
├── .streamlit/config.toml      # Dark theme
├── requirements.txt
├── README.md                   # This file
├── architecture.md             # Technical architecture & diagrams
├── benefit.md                  # Business benefits & value realization
├── how_to_use.md               # Step-by-step usage guide
├── app.py                      # Main Streamlit dashboard
├── data/
│   └── shipments.db            # SQLite (auto-created)
├── src/
│   ├── __init__.py
│   ├── simulator.py            # IoT data generation (GPS, temp, vibration)
│   ├── anomaly_detector.py     # Temp breach + delay detection
│   └── genai_engine.py         # Gemini AI integration
└── utils/
    ├── __init__.py
    ├── db.py                   # SQLite helpers
    └── constants.py            # Routes, thresholds, config
```

---

## 🛠️ Tech Stack

- **Frontend**: Streamlit + Folium (maps) + Custom CSS (Inter font, dark theme)
- **Backend**: Python + SQLite
- **AI**: Google Gemini 3.1 Flash Lite Preview
- **Data**: Synthetic IoT simulation (GPS + temperature + vibration/motion)

---

## 📚 Documentation

| Document | Description |
|---|---|
| [architecture.md](architecture.md) | System diagrams, component breakdown, data flow, configuration table |
| [benefit.md](benefit.md) | Business value — visibility, response time, compliance, cost savings |
| [how_to_use.md](how_to_use.md) | Step-by-step setup, feature guide, demo script, troubleshooting |

---

## 📝 License

MIT License
