from app.safety_engine import enforce_safety

def test_red_never_allows_walking():
    result = enforce_safety("red", {"waiting": True})
    assert result["action"] == "DO_NOT_WALK"

def test_green_with_approaching_vehicle_waits():
    result = enforce_safety("green", {"waiting": True, "vehicle_approaching": True})
    assert result["action"] == "WAIT_AND_CHECK_AGAIN"

def test_yellow_waits():
    result = enforce_safety("yellow", {"waiting": True})
    assert result["action"] == "WAIT_AND_BE_CAUTIOUS"

def test_invalid_signal_stops():
    result = enforce_safety("purple", {})
    assert result["action"] == "STOP_AND_REQUEST_VALID_INPUT"
