
"""SafeCross agent with Ollama tool calling and deterministic safety checks."""

import json

from ollama import chat

from app.tools import (
    get_traffic_light_state,
    get_pedestrian_context,
    available_tools,
)
from app.safety_engine import enforce_safety


MODEL = "qwen2.5:7b"
MAX_TOOL_ROUNDS = 3

TOOL_REGISTRY = {
    "get_traffic_light_state": get_traffic_light_state,
    "get_pedestrian_context": get_pedestrian_context,
}


def execute_tool(name: str, arguments: dict, trace: list) -> dict:
    """Execute an allowlisted tool and record its result."""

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


def run_llm_agent(
    light: str,
    waiting: bool = True,
    crossing_started: bool = False,
    vehicle_approaching: bool = False,
) -> dict:
    """Use Qwen for tool selection and a deterministic engine for safety."""

    trace = []
    tool_results = {}
    executed_tools = set()

    # Validate the traffic light before asking the LLM to do anything.
    signal = execute_tool(
        "get_traffic_light_state",
        {"light": light},
        trace,
    )
    tool_results["get_traffic_light_state"] = signal
    executed_tools.add("get_traffic_light_state")

    # Invalid input must stop the process immediately.
    if not signal["ok"]:
        decision = enforce_safety("", {})

        trace.append({
            "step": "safety_decision",
            "result": decision,
        })

        return {
            "decision": decision,
            "trace": trace,
            "agent_mode": "ollama_tool_calling",
            "llm_enabled": False,
            "model": MODEL,
        }

    # These are the authoritative input values.
    # The LLM is not allowed to replace them with invented values.
    authoritative_arguments = {
        "get_pedestrian_context": {
            "waiting": waiting,
            "crossing_started": crossing_started,
            "vehicle_approaching": vehicle_approaching,
        }
    }

    messages = [
        {
            "role": "system",
            "content": (
                "You are the SafeCross tool-selection agent. "
                "Call get_pedestrian_context exactly once to inspect "
                "the pedestrian and vehicle situation. "
                "Do not make the final safety decision. "
                "The deterministic safety engine makes that decision."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Traffic light: {light}. "
                f"Pedestrian waiting: {waiting}. "
                f"Crossing already started: {crossing_started}. "
                f"Vehicle approaching: {vehicle_approaching}. "
                "Use the available tool to inspect the context."
            ),
        },
    ]

    llm_enabled = True

    for iteration in range(MAX_TOOL_ROUNDS):
        try:
            response = chat(
                model=MODEL,
                messages=messages,
                tools=available_tools(),
            )
        except Exception as error:
            llm_enabled = False
            trace.append({
                "step": "llm_error",
                "error": str(error),
            })
            break

        messages.append(response.message)
        tool_calls = response.message.tool_calls or []

        if not tool_calls:
            trace.append({
                "step": "agent_final_response",
                "content": response.message.content,
            })
            break

        requested_tools = set()

        for tool_call in tool_calls:
            name = tool_call.function.name

            trace.append({
                "step": "agent_tool_selection",
                "selected_tool": name,
                "reason": "Selected by the Qwen language model.",
            })

            if name not in TOOL_REGISTRY:
                trace.append({
                    "step": "tool_rejected",
                    "name": name,
                    "reason": "Tool is not allowlisted.",
                })
                continue

            requested_tools.add(name)

        # Execute tools in a fixed order, using trusted input values.
        for name in (
            "get_traffic_light_state",
            "get_pedestrian_context",
        ):
            if name not in requested_tools or name in executed_tools:
                continue

            arguments = authoritative_arguments.get(name, {})

            result = execute_tool(name, arguments, trace)

            tool_results[name] = result
            executed_tools.add(name)

            messages.append({
                "role": "tool",
                "tool_name": name,
                "content": json.dumps(result),
            })

        # The traffic-light tool has already been executed.
        # We only need the pedestrian context now.
        if "get_pedestrian_context" in executed_tools:
            break

    # Fallback: never rely on the LLM to supply missing safety data.
    if "get_pedestrian_context" not in executed_tools:
        trace.append({
            "step": "deterministic_fallback",
            "reason": "The LLM did not successfully execute the required tool.",
        })

        context = execute_tool(
            "get_pedestrian_context",
            authoritative_arguments["get_pedestrian_context"],
            trace,
        )
        tool_results["get_pedestrian_context"] = context

    signal = tool_results.get("get_traffic_light_state")
    context = tool_results.get("get_pedestrian_context")

    if not signal or not signal.get("ok") or context is None:
        decision = enforce_safety("", {})
    else:
        decision = enforce_safety(signal["light"], context)

    trace.append({
        "step": "safety_decision",
        "result": decision,
    })

    return {
        "decision": decision,
        "trace": trace,
        "agent_mode": "ollama_tool_calling",
        "llm_enabled": llm_enabled,
        "model": MODEL,
    }


def run_agent(
    light: str,
    waiting: bool = True,
    crossing_started: bool = False,
    vehicle_approaching: bool = False,
    use_llm: bool = False,
) -> dict:
    """Run either deterministic mode or the Ollama agent."""

    if use_llm:
        return run_llm_agent(
            light,
            waiting,
            crossing_started,
            vehicle_approaching,
        )

    signal = get_traffic_light_state(light)

    if not signal["ok"]:
        decision = enforce_safety("", {})
        return {
            "decision": decision,
            "trace": [],
            "agent_mode": "deterministic_test",
            "llm_enabled": False,
        }

    context = get_pedestrian_context(
        waiting,
        crossing_started,
        vehicle_approaching,
    )

    decision = enforce_safety(signal["light"], context)

    return {
        "decision": decision,
        "trace": [],
        "agent_mode": "deterministic_test",
        "llm_enabled": False,
    }


if __name__ == "__main__":
    print("SafeCross AI Agent — Qwen tool-calling mode")

    light = input(
        "Traffic light (green/red/yellow/blinking-yellow): "
    ).strip()

    waiting = input("Pedestrian waiting? [y/n]: ").strip().lower() != "n"
    started = input("Already crossing? [y/n]: ").strip().lower() == "y"
    approaching = input("Vehicle approaching? [y/n]: ").strip().lower() == "y"

    result = run_agent(
        light,
        waiting,
        started,
        approaching,
        use_llm=True,
    )

    print(json.dumps(result, indent=2))
