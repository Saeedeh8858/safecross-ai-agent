"""Deterministic tools used by the SafeCross agent."""

VALID_LIGHTS = {"red", "yellow", "blinking-yellow", "green"}

def get_traffic_light_state(light: str) -> dict:
    """Return a normalized traffic-light state."""
    value = light.strip().lower()
    if value not in VALID_LIGHTS:
        return {"ok": False, "error": f"Unknown light state: {light}"}
    return {"ok": True, "light": value}

def get_pedestrian_context(waiting: bool = True,
                           crossing_started: bool = False,
                           vehicle_approaching: bool = False) -> dict:
    """Return the simulated pedestrian and traffic context."""
    return {
        "waiting": bool(waiting),
        "crossing_started": bool(crossing_started),
        "vehicle_approaching": bool(vehicle_approaching),
    }

def available_tools():
    """Tool descriptions in OpenAI Chat Completions function-calling format."""
    return [
        {
            "type": "function",
            "function": {
                "name": "get_traffic_light_state",
                "description": "Validate and retrieve the simulated traffic-light color.",
                "parameters": {
                    "type": "object",
                    "properties": {"light": {"type": "string", "enum": sorted(VALID_LIGHTS)}},
                    "required": ["light"],
                    "additionalProperties": False,
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "get_pedestrian_context",
                "description": "Retrieve the simulated pedestrian and approaching-vehicle context.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "waiting": {"type": "boolean"},
                        "crossing_started": {"type": "boolean"},
                        "vehicle_approaching": {"type": "boolean"},
                    },
                    "additionalProperties": False,
                },
            },
        },
    ]
