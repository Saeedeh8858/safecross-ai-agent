
from types import SimpleNamespace

from app.agent import run_agent


def make_response(tool_calls=None, content=""):
    """Create a lightweight mock Ollama response."""
    message = SimpleNamespace(
        content=content,
        tool_calls=tool_calls or [],
    )
    return SimpleNamespace(message=message)


def make_tool_call(name, arguments):
    """Create a mock tool call."""
    function = SimpleNamespace(
        name=name,
        arguments=arguments,
    )
    return SimpleNamespace(function=function)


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


def test_agent_records_tool_calls(monkeypatch):
    """Test LLM tool calling without running a real language model."""

    first_response = make_response(
        tool_calls=[
            make_tool_call(
                "get_traffic_light_state",
                {"light": "green"},
            ),
            make_tool_call(
                "get_pedestrian_context",
                {
                    "waiting": True,
                    "crossing_started": False,
                    "vehicle_approaching": False,
                },
            ),
        ]
    )

    second_response = make_response(
        content="Both tools were executed successfully."
    )

    responses = iter([first_response, second_response])

    def fake_chat(**kwargs):
        return next(responses)

    monkeypatch.setattr("app.agent.chat", fake_chat)

    result = run_agent(
        light="green",
        waiting=True,
        crossing_started=False,
        vehicle_approaching=False,
        use_llm=True,
    )

    tool_calls = [
        item for item in result["trace"]
        if item["step"] == "tool_call"
    ]

    assert len(tool_calls) == 2

    executed_names = [item["name"] for item in tool_calls]

    assert executed_names == [
        "get_traffic_light_state",
        "get_pedestrian_context",
    ]

    assert result["llm_enabled"] is True
    assert result["agent_mode"] == "ollama_tool_calling"


def test_invalid_light_stops_without_executing_pedestrian_tool():
    result = run_agent(
        light="purple",
        waiting=True,
    )

    assert (
        result["decision"]["action"]
        == "STOP_AND_REQUEST_VALID_INPUT"
    )

    assert result["trace"] == []


def test_default_agent_does_not_claim_real_llm_execution():
    result = run_agent(
        light="green",
        waiting=True,
    )

    assert result["llm_enabled"] is False
    assert result["agent_mode"] == "deterministic_test"
