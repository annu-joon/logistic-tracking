"""
anomaly_detector.py — Anomaly Detection Engine for logistics shipments.

Detects two types of anomalies:
1. Temperature breaches — when cargo temperature exceeds safe thresholds
2. Delay anomalies — when a shipment falls behind its expected position

Each alert includes severity (WARNING/CRITICAL) and descriptive context.
"""

import math
import pandas as pd
from utils.constants import (
    TEMP_WARNING_THRESHOLD, TEMP_CRITICAL_THRESHOLD,
    DELAY_THRESHOLD_KM, DELAY_WARNING_THRESHOLD_KM,
    ROUTES,
)


def _haversine_km(lat1, lon1, lat2, lon2):
    """
    Calculate the great-circle distance between two points
    on Earth using the Haversine formula. Returns distance in kilometers.
    """
    R = 6371.0  # Earth's radius in km

    lat1_r, lon1_r = math.radians(lat1), math.radians(lon1)
    lat2_r, lon2_r = math.radians(lat2), math.radians(lon2)

    dlat = lat2_r - lat1_r
    dlon = lon2_r - lon1_r

    a = math.sin(dlat / 2) ** 2 + \
        math.cos(lat1_r) * math.cos(lat2_r) * math.sin(dlon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


def detect_temperature_anomalies(readings_df):
    """
    Detect temperature threshold breaches from a DataFrame of sensor readings.

    Args:
        readings_df: DataFrame with columns [shipment_id, temperature, timestamp]

    Returns:
        List of alert dicts: {shipment_id, temperature, timestamp, severity, message}
    """
    alerts = []

    if readings_df.empty:
        return alerts

    for _, row in readings_df.iterrows():
        temp = row["temperature"]
        shipment_id = row["shipment_id"]

        if temp >= TEMP_CRITICAL_THRESHOLD:
            route = ROUTES.get(shipment_id, {})
            cargo = route.get("cargo", "Unknown")
            alerts.append({
                "type": "temperature",
                "icon": "🌡️",
                "shipment_id": shipment_id,
                "temperature": temp,
                "timestamp": row["timestamp"],
                "severity": "CRITICAL",
                "message": (
                    f"CRITICAL: {shipment_id} temperature at {temp}°C "
                    f"(threshold: {TEMP_CRITICAL_THRESHOLD}°C). "
                    f"Cargo: {cargo}. Immediate action required!"
                ),
            })
        elif temp >= TEMP_WARNING_THRESHOLD:
            route = ROUTES.get(shipment_id, {})
            cargo = route.get("cargo", "Unknown")
            alerts.append({
                "type": "temperature",
                "icon": "🌡️",
                "shipment_id": shipment_id,
                "temperature": temp,
                "timestamp": row["timestamp"],
                "severity": "WARNING",
                "message": (
                    f"WARNING: {shipment_id} temperature at {temp}°C "
                    f"approaching critical threshold ({TEMP_CRITICAL_THRESHOLD}°C). "
                    f"Cargo: {cargo}. Monitor closely."
                ),
            })

    return alerts


def detect_delay_anomalies(readings_df):
    """
    Detect shipment delays by comparing actual vs expected positions.

    Args:
        readings_df: DataFrame with columns
                     [shipment_id, latitude, longitude, expected_lat, expected_lng]

    Returns:
        List of alert dicts: {shipment_id, distance_behind_km, severity, message}
    """
    alerts = []

    if readings_df.empty:
        return alerts

    for _, row in readings_df.iterrows():
        # Skip if no expected position data or if delivered
        if (pd.isna(row.get("expected_lat")) or pd.isna(row.get("expected_lng"))
                or row.get("status") == "delivered"):
            continue

        distance_km = _haversine_km(
            row["latitude"], row["longitude"],
            row["expected_lat"], row["expected_lng"]
        )

        shipment_id = row["shipment_id"]
        route = ROUTES.get(shipment_id, {})
        route_name = route.get("name", "Unknown Route")

        if distance_km >= DELAY_THRESHOLD_KM:
            alerts.append({
                "type": "delay",
                "icon": "⏱️",
                "shipment_id": shipment_id,
                "distance_behind_km": round(distance_km, 1),
                "severity": "CRITICAL",
                "message": (
                    f"CRITICAL DELAY: {shipment_id} ({route_name}) is "
                    f"{distance_km:.1f} km behind schedule. "
                    f"Estimated significant delivery delay."
                ),
            })
        elif distance_km >= DELAY_WARNING_THRESHOLD_KM:
            alerts.append({
                "type": "delay",
                "icon": "⏱️",
                "shipment_id": shipment_id,
                "distance_behind_km": round(distance_km, 1),
                "severity": "WARNING",
                "message": (
                    f"DELAY WARNING: {shipment_id} ({route_name}) is "
                    f"{distance_km:.1f} km behind schedule. "
                    f"May impact delivery timeline."
                ),
            })

    return alerts


def get_all_alerts(readings_df):
    """
    Run all anomaly detectors and return combined, severity-sorted alerts.

    Args:
        readings_df: DataFrame of latest readings (one per shipment)

    Returns:
        List of alert dicts sorted by severity (CRITICAL first)
    """
    temp_alerts = detect_temperature_anomalies(readings_df)
    delay_alerts = detect_delay_anomalies(readings_df)

    all_alerts = temp_alerts + delay_alerts

    # Sort: CRITICAL first, then WARNING
    severity_order = {"CRITICAL": 0, "WARNING": 1}
    all_alerts.sort(key=lambda a: severity_order.get(a["severity"], 2))

    return all_alerts


def update_shipment_statuses(readings_df):
    """
    Update the status field in readings_df based on detected anomalies.
    Returns the modified DataFrame (does not write to DB).
    """
    if readings_df.empty:
        return readings_df

    df = readings_df.copy()

    for idx, row in df.iterrows():
        statuses = []

        # Check temperature
        if row["temperature"] >= TEMP_CRITICAL_THRESHOLD:
            statuses.append("alert")
        elif row["temperature"] >= TEMP_WARNING_THRESHOLD:
            statuses.append("warning")

        # Check delay
        if (not pd.isna(row.get("expected_lat"))
                and not pd.isna(row.get("expected_lng"))
                and row.get("status") != "delivered"):
            distance = _haversine_km(
                row["latitude"], row["longitude"],
                row["expected_lat"], row["expected_lng"]
            )
            if distance >= DELAY_THRESHOLD_KM:
                statuses.append("delayed")
            elif distance >= DELAY_WARNING_THRESHOLD_KM:
                statuses.append("warning")

        # Set the worst status
        if row.get("status") == "delivered":
            df.at[idx, "status"] = "delivered"
        elif "alert" in statuses or "delayed" in statuses:
            df.at[idx, "status"] = "alert" if "alert" in statuses else "delayed"
        elif "warning" in statuses:
            df.at[idx, "status"] = "warning"
        else:
            df.at[idx, "status"] = "on_schedule"

    return df
