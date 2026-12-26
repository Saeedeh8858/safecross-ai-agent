
import pytest

from app.agent import run_agent


def test_red_light_never_allows_walking():
    result = run_agent(
        light="red",
        waiting=True,
        crossing_started=False,
        vehicle_approaching=False,
    )

    assert result["decision"]["action"] == "DO_NOT_WALK"


def test_red_light_has_priority_over_crossing_state():
    result = run_agent(
        light="red",
        waiting=True,
        crossing_started=True,
        vehicle_approaching=False,
    )

    assert result["decision"]["action"] == "DO_NOT_WALK"


def test_approaching_vehicle_prevents_starting_crossing():
    result = run_agent(
        light="green",
        waiting=True,
        crossing_started=False,
        vehicle_approaching=True,
    )

    assert result["decision"]["action"] == "WAIT_AND_CHECK_AGAIN"


def test_agent_records_tool_calls():
    result = run_agent(
        light="green",
        waiting=True,
        crossing_started=False,
        vehicle_approaching=False,
    )

    tool_calls = [
        item for item in result["trace"]
        if item["step"] == "tool_call"
    ]

    assert len(tool_calls) == 2

    assert tool_calls[0]["name"] == "get_traffic_light_state"
    assert tool_calls[1]["name"] == "get_pedestrian_context"


def test_invalid_light_does_not_execute_pedestrian_tool():
    result = run_agent(
        light="purple",
        waiting=True,
    )

    assert result["decision"]["action"] == "STOP_AND_REQUEST_VALID_INPUT"

    executed_tools = [
        item["name"]
        for item in result["trace"]
        if item["step"] == "tool_call"
    ]

    assert executed_tools == ["get_traffic_light_state"]


def test_agent_does_not_claim_real_llm_execution():
    result = run_agent(
        light="green",
        waiting=True,
    )

    assert result["llm_enabled"] is False
    assert result["agent_mode"] == "simulated_tool_calling"
