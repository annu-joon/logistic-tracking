"""
simulator.py — IoT Sensor Data Simulation Engine.

Simulates 5 shipments moving along predefined Indian logistics routes.
Each tick generates one GPS + temperature + vibration reading per shipment.
SHP-003 has deliberate temperature spikes, SHP-002 moves slower to trigger delays.
"""

import numpy as np
from datetime import datetime
from utils.constants import (
    ROUTES, GPS_JITTER_DEG,
    TEMP_NORMAL_MEAN, TEMP_NORMAL_STD,
    TEMP_PROBLEM_SHIPMENT, TEMP_SPIKE_PROBABILITY,
    DELAY_PROBLEM_SHIPMENT, SPEED_NORMAL_FACTOR, SPEED_SLOW_FACTOR,
)
from utils.db import insert_reading


def _interpolate_position(waypoints, progress):
    """
    Given a list of waypoints and a progress value (0.0 to 1.0),
    return the interpolated (lat, lng) position along the route.
    """
    if progress >= 1.0:
        return waypoints[-1]
    if progress <= 0.0:
        return waypoints[0]

    total_segments = len(waypoints) - 1
    segment_progress = progress * total_segments
    segment_index = int(segment_progress)
    segment_fraction = segment_progress - segment_index

    # Clamp to valid range
    if segment_index >= total_segments:
        return waypoints[-1]

    start = waypoints[segment_index]
    end = waypoints[segment_index + 1]

    lat = start[0] + (end[0] - start[0]) * segment_fraction
    lng = start[1] + (end[1] - start[1]) * segment_fraction

    return (lat, lng)


def _add_gps_jitter(lat, lng):
    """Add small random noise to GPS coordinates for realism."""
    lat += np.random.uniform(-GPS_JITTER_DEG, GPS_JITTER_DEG)
    lng += np.random.uniform(-GPS_JITTER_DEG, GPS_JITTER_DEG)
    return (lat, lng)


def _generate_temperature(shipment_id):
    """
    Generate a temperature reading.
    SHP-003 (cold-chain vaccines) has a 15% chance of a dangerous spike.
    """
    base_temp = np.random.normal(TEMP_NORMAL_MEAN, TEMP_NORMAL_STD)

    if shipment_id == TEMP_PROBLEM_SHIPMENT:
        if np.random.random() < TEMP_SPIKE_PROBABILITY:
            # Temperature spike: 10°C to 16°C
            base_temp = np.random.uniform(10.0, 16.0)

    # Clamp minimum to something realistic (no negative temps for this cargo)
    return max(0.5, round(base_temp, 1))


def _generate_vibration(shipment_id):
    """
    Generate a vibration/motion reading (in g-force units, 0-10 scale).
    Simulates road conditions and cargo handling vibration.
    Normal: 0.5-2.5g, Rough road: 3.0-6.0g
    """
    # Base vibration from normal road conditions
    base_vibration = np.random.normal(1.5, 0.6)

    # SHP-002 (slow shipment) sometimes hits rough patches
    if shipment_id == DELAY_PROBLEM_SHIPMENT:
        if np.random.random() < 0.2:  # 20% chance of rough road
            base_vibration = np.random.uniform(3.5, 6.0)

    return max(0.1, round(base_vibration, 1))


def simulate_tick(tick_number, total_ticks=100):
    """
    Generate one sensor reading per shipment for the given tick.

    Args:
        tick_number: Current simulation tick (0-based)
        total_ticks: Total ticks for a full route traversal

    Returns:
        list of dicts with the generated readings
    """
    timestamp = datetime.now().isoformat()
    readings = []

    for shipment_id, route_info in ROUTES.items():
        waypoints = route_info["waypoints"]

        # Calculate expected progress (where shipment SHOULD be)
        expected_progress = min(1.0, tick_number / total_ticks)
        expected_lat, expected_lng = _interpolate_position(waypoints, expected_progress)

        # Calculate actual progress (slow shipments lag behind)
        if shipment_id == DELAY_PROBLEM_SHIPMENT:
            speed_factor = SPEED_SLOW_FACTOR
        else:
            speed_factor = SPEED_NORMAL_FACTOR

        actual_progress = min(1.0, (tick_number * speed_factor) / total_ticks)
        actual_lat, actual_lng = _interpolate_position(waypoints, actual_progress)

        # Add GPS jitter for realism
        actual_lat, actual_lng = _add_gps_jitter(actual_lat, actual_lng)

        # Generate temperature
        temperature = _generate_temperature(shipment_id)

        # Generate vibration/motion
        vibration = _generate_vibration(shipment_id)

        # Determine initial status (anomaly detector will refine this)
        status = "on_schedule"
        if actual_progress >= 1.0:
            status = "delivered"

        # Store reading
        reading = {
            "shipment_id": shipment_id,
            "timestamp": timestamp,
            "latitude": round(actual_lat, 6),
            "longitude": round(actual_lng, 6),
            "temperature": temperature,
            "vibration": vibration,
            "status": status,
            "expected_lat": round(expected_lat, 6),
            "expected_lng": round(expected_lng, 6),
            "tick_number": tick_number,
        }

        insert_reading(**reading)
        readings.append(reading)

    return readings


def seed_initial_data(num_ticks=10):
    """
    Generate several ticks of historical data so the dashboard
    has something to show immediately on first load.
    """
    all_readings = []
    for tick in range(num_ticks):
        readings = simulate_tick(tick, total_ticks=100)
        all_readings.extend(readings)
    return all_readings
