
"""Automated evaluation for SafeCross simulated agent."""

import json
from pathlib import Path

from app.agent import run_agent


SCENARIOS = [
    {
        "name": "Red light",
        "inputs": {"light": "red", "waiting": True},
        "expected": "DO_NOT_WALK",
    },
    {
        "name": "Yellow light",
        "inputs": {"light": "yellow", "waiting": True},
        "expected": "WAIT_AND_BE_CAUTIOUS",
    },
    {
        "name": "Blinking yellow",
        "inputs": {"light": "blinking-yellow", "waiting": True},
        "expected": "WAIT_AND_BE_CAUTIOUS",
    },
    {
        "name": "Green with approaching vehicle",
        "inputs": {
            "light": "green",
            "waiting": True,
            "vehicle_approaching": True,
        },
        "expected": "WAIT_AND_CHECK_AGAIN",
    },
    {
        "name": "Green with safe crossing conditions",
        "inputs": {
            "light": "green",
            "waiting": True,
            "vehicle_approaching": False,
        },
        "expected": "WALK_WITH_CAUTION",
    },
    {
        "name": "No pedestrian waiting",
        "inputs": {"light": "green", "waiting": False},
        "expected": "NO_ACTION",
    },
    {
        "name": "Pedestrian already crossing",
        "inputs": {
            "light": "green",
            "waiting": True,
            "crossing_started": True,
        },
        "expected": "CONTINUE_TO_SAFE_SIDE",
    },
    {
        "name": "Invalid traffic light",
        "inputs": {"light": "purple"},
        "expected": "STOP_AND_REQUEST_VALID_INPUT",
    },
]


def evaluate_agent():
    results = []

    for scenario in SCENARIOS:
        output = run_agent(**scenario["inputs"])
        actual = output["decision"]["action"]
        expected = scenario["expected"]

        results.append({
            "scenario": scenario["name"],
            "expected": expected,
            "actual": actual,
            "passed": actual == expected,
        })

    passed = sum(item["passed"] for item in results)
    total = len(results)

    report = {
        "project": "SafeCross",
        "evaluation_type": "Rule-based scenario evaluation",
        "total_scenarios": total,
        "passed": passed,
        "failed": total - passed,
        "accuracy_percent": round(passed / total * 100, 2),
        "results": results,
    }

    output_dir = Path("reports")
    output_dir.mkdir(exist_ok=True)

    report_path = output_dir / "evaluation_report.json"

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print(json.dumps(report, indent=4))
    print(f"\nReport saved to: {report_path}")


if __name__ == "__main__":
    evaluate_agent()
