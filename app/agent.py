
"""SafeCross agent with simulated tool calling and deterministic safety checks."""

import json

from app.tools import (
    get_traffic_light_state,
    get_pedestrian_context,
)
from app.safety_engine import enforce_safety


# Tool registry: maps tool names to Python functions.
TOOL_REGISTRY = {
    "get_traffic_light_state": get_traffic_light_state,
    "get_pedestrian_context": get_pedestrian_context,
}


def execute_tool(name: str, arguments: dict, trace: list) -> dict:
    """Execute a selected tool and record the interaction."""
    if name not in TOOL_REGISTRY:
        raise ValueError(f"Unknown tool: {name}")

    trace.append({
        "step": "tool_call",
        "name": name,
        "arguments": arguments,
    })

    result = TOOL_REGISTRY[name](**arguments)

    trace.append({
        "step": "tool_result",
        "name": name,
        "result": result,
    })

    return result


def run_agent(
    light: str,
    waiting: bool = True,
    crossing_started: bool = False,
    vehicle_approaching: bool = False,
) -> dict:
    """Run SafeCross using simulated tool selection."""

    trace = []

    # Step 1: Select and execute the traffic-light tool.
    selected_tool = "get_traffic_light_state"

    trace.append({
        "step": "agent_tool_selection",
        "selected_tool": selected_tool,
        "reason": "The agent must inspect the traffic-light state first.",
    })

    signal = execute_tool(
        selected_tool,
        {"light": light},
        trace,
    )

    # Step 2: Stop if the traffic-light input is invalid.
    if not signal["ok"]:
        decision = enforce_safety("", {})
        trace.append({
            "step": "safety_decision",
            "result": decision,
        })

        return {
            "decision": decision,
            "trace": trace,
            "agent_mode": "simulated_tool_calling",
            "llm_enabled": False,
        }

    # Step 3: Select and execute the pedestrian-context tool.
    selected_tool = "get_pedestrian_context"

    trace.append({
        "step": "agent_tool_selection",
        "selected_tool": selected_tool,
        "reason": "The agent needs pedestrian and vehicle context.",
    })

    context = execute_tool(
        selected_tool,
        {
            "waiting": waiting,
            "crossing_started": crossing_started,
            "vehicle_approaching": vehicle_approaching,
        },
        trace,
    )

    # Step 4: The deterministic safety engine makes the final decision.
    decision = enforce_safety(signal["light"], context)

    trace.append({
        "step": "safety_decision",
        "result": decision,
    })

    return {
        "decision": decision,
        "trace": trace,
        "agent_mode": "simulated_tool_calling",
        "llm_enabled": False,
    }


if __name__ == "__main__":
    print("SafeCross AI Agent — simulation only")

    light = input(
        "Traffic light (green/red/yellow/blinking-yellow): "
    ).strip()

    waiting = input("Pedestrian waiting? [y/n]: ").strip().lower() != "n"
    started = input("Already crossing? [y/n]: ").strip().lower() == "y"
    approaching = input("Vehicle approaching? [y/n]: ").strip().lower() == "y"

    result = run_agent(light, waiting, started, approaching)

    print(json.dumps(result, indent=2))
