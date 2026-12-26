"""Deterministic safety policy. The LLM can suggest, never override, this layer."""

def enforce_safety(light: str, context: dict, proposed_action: str | None = None) -> dict:
    light = (light or "").strip().lower()
    waiting = context.get("waiting", True)
    crossing_started = context.get("crossing_started", False)
    vehicle_approaching = context.get("vehicle_approaching", False)

    if light not in {"red", "yellow", "blinking-yellow", "green"}:
        return {
            "action": "STOP_AND_REQUEST_VALID_INPUT",
            "reason": "The traffic-light state is missing or invalid.",
             "decision_valid": False,
        }

    # Conservative simulated policy: never start crossing on red/yellow.
    if light == "red":
        action, reason = "DO_NOT_WALK", "The light is red."
    elif light in {"yellow", "blinking-yellow"}:
        action, reason = "WAIT_AND_BE_CAUTIOUS", "The light is yellow; wait and reassess."
    elif vehicle_approaching:
        action, reason = "WAIT_AND_CHECK_AGAIN", "A vehicle is approaching; do not start crossing."
    elif crossing_started:
        action, reason = "CONTINUE_TO_SAFE_SIDE", "The pedestrian has already started crossing; proceed carefully."
    elif waiting:
        action, reason = "WALK_WITH_CAUTION", "The simulated light is green and no approaching vehicle was reported."
    else:
        action, reason = "NO_ACTION", "No pedestrian is waiting to cross."

    # The proposal is recorded for audit, but cannot supersede the deterministic policy.
    return {
    "action": action,
    "reason": reason,
    "decision_valid": True,
    "llm_proposal": proposed_action,
    "proposal_overridden": bool(
        proposed_action and proposed_action.upper() != action
    ),
}
