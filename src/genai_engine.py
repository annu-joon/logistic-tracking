"""
genai_engine.py — Gemini AI Integration for natural language shipment queries.

Wraps the Google Generative AI SDK to provide logistics-specific Q&A.
Operations managers can ask questions like "Which shipments are delayed?"
and get structured, contextual answers from the AI.
"""

import os
import google.generativeai as genai
from dotenv import load_dotenv
from utils.constants import ROUTES

# Load environment variables
load_dotenv(override=True)


def _configure_genai():
    """Configure the Gemini API with the user's API key."""
    api_key = os.environ.get("GEMINI_API_KEY", os.environ.get("GOOGLE_API_KEY"))
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found. Please set it in your .env file."
        )
    genai.configure(api_key=api_key)
    return api_key


def _build_context(readings_df, alerts):
    """
    Build a structured text context from current shipment data and alerts
    for the AI to reason over.
    """
    context_parts = []

    # Shipment positions and statuses
    context_parts.append("=== CURRENT SHIPMENT STATUS ===")
    if not readings_df.empty:
        for _, row in readings_df.iterrows():
            route = ROUTES.get(row["shipment_id"], {})
            context_parts.append(
                f"• {row['shipment_id']}: {route.get('name', 'Unknown')} | "
                f"Cargo: {route.get('cargo', 'Unknown')} | "
                f"Status: {row['status'].upper()} | "
                f"Temp: {row['temperature']}°C | "
                f"Vibration: {row.get('vibration', 0.0)}g | "
                f"Position: ({row['latitude']:.4f}, {row['longitude']:.4f}) | "
                f"Last Update: {row['timestamp']}"
            )
    else:
        context_parts.append("No shipment data available.")

    # Active alerts
    context_parts.append("\n=== ACTIVE ALERTS ===")
    if alerts:
        for alert in alerts:
            context_parts.append(
                f"• [{alert['severity']}] {alert['message']}"
            )
    else:
        context_parts.append("No active alerts.")

    # Route information
    context_parts.append("\n=== ROUTE DETAILS ===")
    for sid, route in ROUTES.items():
        context_parts.append(
            f"• {sid}: {route['origin']} → {route['destination']} | "
            f"Cargo: {route['cargo']} | Waypoints: {len(route['waypoints'])}"
        )

    return "\n".join(context_parts)


SYSTEM_PROMPT = """You are an AI Logistics Operations Analyst for a supply chain monitoring system.
You analyze real-time IoT sensor data from shipments including GPS positions, temperature readings,
and delivery schedules.

Your role:
- Provide clear, concise operational insights
- Flag risks and recommend actions
- Answer questions about specific shipments or overall fleet status
- Use data-driven language with specific numbers
- Be professional and action-oriented

Important thresholds:
- Temperature safe range: 2°C to 8°C (cold chain)
- Temperature WARNING: above 8°C
- Temperature CRITICAL: above 10°C
- Delay WARNING: 10+ km behind schedule
- Delay CRITICAL: 15+ km behind schedule

Always respond in a structured, easy-to-scan format using bullet points.
Keep responses concise (max 200 words) unless asked for detailed analysis."""


def query_shipments(user_question, readings_df, alerts):
    """
    Answer a natural language question about shipments using Gemini AI.

    Args:
        user_question: The user's question (e.g., "Which shipments are delayed?")
        readings_df: DataFrame of latest readings (one per shipment)
        alerts: List of active alert dicts

    Returns:
        str: The AI's response text

    Raises:
        ValueError: If API key is not configured
        Exception: If API call fails
    """
    _configure_genai()

    context = _build_context(readings_df, alerts)

    prompt = f"""{SYSTEM_PROMPT}

{context}

USER QUESTION: {user_question}

Provide a clear, actionable response based on the data above."""

    model = genai.GenerativeModel("gemini-3.1-flash-lite-preview")
    response = model.generate_content(prompt)

    return response.text


def summarize_risks(readings_df, alerts):
    """
    Generate an automated risk summary across all shipments.

    Args:
        readings_df: DataFrame of latest readings
        alerts: List of active alert dicts

    Returns:
        str: AI-generated risk summary
    """
    _configure_genai()

    context = _build_context(readings_df, alerts)

    prompt = f"""{SYSTEM_PROMPT}

{context}

Generate a comprehensive but concise operational risk summary covering:
1. Overall fleet health (how many shipments are on track vs at risk)
2. Top risks ranked by severity
3. Immediate recommended actions
4. Shipments that need priority attention

Format as a structured briefing for an Operations Manager."""

    model = genai.GenerativeModel("gemini-3.1-flash-lite-preview")
    response = model.generate_content(prompt)

    return response.text
