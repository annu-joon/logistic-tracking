"""
constants.py — Central configuration for the AI Logistics Tracking Dashboard.

All thresholds, route definitions, and simulation parameters are defined here
to keep the system easily tunable without modifying business logic.
"""

import os

# ─── DATABASE ────────────────────────────────────────────────────────────────
DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
DB_PATH = os.path.join(DB_DIR, "shipments.db")

# ─── SIMULATION ──────────────────────────────────────────────────────────────
NUM_SHIPMENTS = 5
SIMULATION_INTERVAL_SECONDS = 5   # How often new readings are generated
MAX_TICKS = 200                   # Maximum simulation ticks before route loops

# ─── TEMPERATURE THRESHOLDS (Cold Chain — Pharmaceutical) ────────────────────
TEMP_NORMAL_MIN = 2.0      # °C — Normal operating minimum
TEMP_NORMAL_MAX = 8.0      # °C — Normal operating maximum
TEMP_NORMAL_MEAN = 5.0     # °C — Center of normal distribution
TEMP_NORMAL_STD = 1.5      # °C — Standard deviation for normal readings
TEMP_WARNING_THRESHOLD = 8.0   # °C — Above this = WARNING
TEMP_CRITICAL_THRESHOLD = 10.0  # °C — Above this = CRITICAL

# ─── DELAY DETECTION ────────────────────────────────────────────────────────
DELAY_THRESHOLD_KM = 15.0           # km behind expected position = delayed
DELAY_WARNING_THRESHOLD_KM = 10.0   # km behind = warning
SPEED_NORMAL_FACTOR = 1.0           # Normal speed multiplier
SPEED_SLOW_FACTOR = 0.4             # Slow shipment speed multiplier (for SHP-002)

# ─── GPS JITTER ─────────────────────────────────────────────────────────────
GPS_JITTER_DEG = 0.008  # Degrees of random noise added to GPS coordinates

# ─── ROUTE DEFINITIONS ─────────────────────────────────────────────────────
# Each route is a list of (latitude, longitude) waypoints.
# Shipments interpolate between consecutive waypoints.

ROUTES = {
    "SHP-001": {
        "name": "Mumbai → Delhi",
        "origin": "Mumbai",
        "destination": "Delhi",
        "cargo": "Pharmaceuticals",
        "waypoints": [
            (19.0760, 72.8777),   # Mumbai
            (20.0110, 73.7900),   # Nashik
            (21.1458, 79.0882),   # Nagpur
            (23.2599, 77.4126),   # Bhopal
            (24.5854, 73.7125),   # Udaipur
            (26.9124, 75.7873),   # Jaipur
            (28.4595, 77.0266),   # Gurgaon
            (28.7041, 77.1025),   # Delhi
        ],
    },
    "SHP-002": {
        "name": "Chennai → Bangalore",
        "origin": "Chennai",
        "destination": "Bangalore",
        "cargo": "Electronics",
        "waypoints": [
            (13.0827, 80.2707),   # Chennai
            (12.9165, 79.1325),   # Vellore
            (12.7409, 78.3800),   # Krishnagiri
            (12.5266, 78.2141),   # Hosur
            (12.9716, 77.5946),   # Bangalore
        ],
    },
    "SHP-003": {
        "name": "Kolkata → Hyderabad",
        "origin": "Kolkata",
        "destination": "Hyderabad",
        "cargo": "Vaccines (Cold Chain)",
        "waypoints": [
            (22.5726, 88.3639),   # Kolkata
            (22.2587, 84.7932),   # Rourkela
            (21.2514, 81.6296),   # Raipur
            (20.9374, 79.3070),   # Chandrapur
            (19.8762, 79.0500),   # Adilabad
            (18.6725, 78.0940),   # Nizamabad
            (17.3850, 78.4867),   # Hyderabad
        ],
    },
    "SHP-004": {
        "name": "Pune → Ahmedabad",
        "origin": "Pune",
        "destination": "Ahmedabad",
        "cargo": "Auto Parts",
        "waypoints": [
            (18.5204, 73.8567),   # Pune
            (19.0760, 72.8777),   # Mumbai
            (19.9975, 73.7898),   # Nashik
            (20.9042, 74.7749),   # Dhule
            (21.1702, 72.8311),   # Surat
            (22.3072, 73.1812),   # Vadodara
            (23.0225, 72.5714),   # Ahmedabad
        ],
    },
    "SHP-005": {
        "name": "Delhi → Jaipur",
        "origin": "Delhi",
        "destination": "Jaipur",
        "cargo": "Textiles",
        "waypoints": [
            (28.7041, 77.1025),   # Delhi
            (28.4595, 77.0266),   # Gurgaon
            (28.1500, 76.7200),   # Rewari
            (27.7600, 76.3900),   # Alwar
            (27.2046, 76.3614),   # Dausa
            (26.9124, 75.7873),   # Jaipur
        ],
    },
}

# ─── PROBLEM SHIPMENTS (for demo realism) ───────────────────────────────────
# SHP-003: Prone to temperature spikes (cold-chain vaccines in summer)
TEMP_PROBLEM_SHIPMENT = "SHP-003"
TEMP_SPIKE_PROBABILITY = 0.15     # 15% chance of temp spike per tick

# SHP-002: Deliberately slow (simulates traffic/mechanical issues)
DELAY_PROBLEM_SHIPMENT = "SHP-002"

# ─── DASHBOARD ──────────────────────────────────────────────────────────────
DEFAULT_REFRESH_SECONDS = 5
MAP_CENTER_LAT = 22.0   # Center of India (approx)
MAP_CENTER_LNG = 78.0
MAP_ZOOM = 5

# Status display colors
STATUS_COLORS = {
    "on_schedule": "#2ecc71",    # Green
    "warning": "#f39c12",        # Orange
    "delayed": "#e74c3c",        # Red
    "alert": "#e74c3c",          # Red
    "delivered": "#3498db",      # Blue
}

STATUS_ICONS = {
    "on_schedule": "truck",
    "warning": "exclamation-triangle",
    "delayed": "clock",
    "alert": "thermometer-full",
    "delivered": "check-circle",
}
