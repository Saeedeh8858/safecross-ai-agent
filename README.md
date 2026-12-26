# SafeCross — Tool-Based AI Agent Prototype

SafeCross is an educational traffic-crossing decision-support simulation developed in Python. It extends a rule-based traffic-light expert system into a modular, tool-based agent architecture with explicit decision tracing, deterministic safety enforcement, and automated scenario evaluation.

The project explores how an agent can gather contextual information through tools, process simulated environmental conditions, and produce decisions under predefined safety constraints.

> **Safety notice:** SafeCross is a research and educational prototype only. It must not be connected to or used to control real traffic lights, pedestrian infrastructure, or autonomous transportation systems.

## Key Features

- **Tool-based architecture:** Modular Python tools retrieve simulated traffic-light and pedestrian-context information.
- **Tool selection and execution:** The agent selects and executes tools through a structured workflow.
- **Deterministic safety layer:** An independent rule-based engine makes the final decision.
- **Decision traceability:** Tool selections, arguments, results, and final decisions are recorded.
- **Automated evaluation:** Eight predefined scenarios are evaluated against expected outcomes.
- **Unit testing:** Automated tests cover safety rules, tool execution, invalid inputs, and conflicting conditions.
- **No API cost:** The current implementation runs without an external LLM API.

## System Architecture

The system consists of four main components:

| Component | Responsibility |
|---|---|
| `agent.py` | Coordinates the agent workflow and tool execution |
| `tools.py` | Provides simulated traffic-light and pedestrian-context tools |
| `safety_engine.py` | Applies deterministic rules and generates the final decision |
| `evaluate.py` | Runs predefined scenarios and generates an evaluation report |

### Agent Workflow

1. Receive simulated traffic and pedestrian inputs.
2. Select the traffic-light inspection tool.
3. Execute the tool and validate its result.
4. Select and execute the pedestrian-context tool.
5. Pass the collected context to the deterministic safety engine.
6. Generate the final action and record the execution trace.

The safety engine remains independent of the agent's tool-selection workflow and is responsible for the final decision.

## Technology Stack

- Python 3.11
- Pytest
- Modular Python functions
- Rule-based decision logic
- JSON-based evaluation reports

## Installation

Clone the repository:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd safecross_ai_agent
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Agent

```bash
python -m app.agent
```

The application requests four simulated inputs:

- Traffic-light state
- Whether a pedestrian is waiting
- Whether crossing has already started
- Whether a vehicle is approaching

The agent returns a decision and a detailed execution trace.

## Automated Evaluation

Run the scenario evaluation:

```bash
python -m app.evaluate
```

The evaluation covers eight predefined scenarios, including:

- Red and yellow traffic lights
- Blinking yellow
- Green light with an approaching vehicle
- Green light under simulated safe conditions
- No waiting pedestrian
- Pedestrian already crossing
- Invalid traffic-light input

The evaluation report is automatically saved to:

```text
reports/evaluation_report.json
```

### Current Evaluation Results

| Metric | Result |
|---|---:|
| Total scenarios | 8 |
| Passed scenarios | 8 |
| Failed scenarios | 0 |
| Scenario agreement | 100% |

The reported percentage represents agreement with the expected outputs of this predefined scenario set. It is not a measure of real-world traffic safety or general model accuracy.

## Run Unit Tests

```bash
python -m pytest -v
```

The current test suite contains 10 passing tests covering:

- Red-light safety behavior
- Conflicting traffic and pedestrian conditions
- Approaching-vehicle handling
- Tool-call execution and trace recording
- Invalid input handling
- Agent execution-mode reporting

## Project Structure

```text
safecross_ai_agent/
│
├── app/
│   ├── __init__.py
│   ├── agent.py
│   ├── tools.py
│   ├── safety_engine.py
│   └── evaluate.py
│
├── tests/
│   ├── test_agent.py
│   └── test_safety.py
│
├── reports/
│   └── evaluation_report.json
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Current Limitations

- Tool selection is currently simulated through a predefined Python workflow; it is not performed by an autonomous LLM.
- All environmental inputs are manually supplied and simulated.
- No camera, sensor, or real traffic-system integration is implemented.
- The evaluation dataset is small and manually defined.
- The project does not implement long-horizon autonomous planning.
- The current system has not been validated for real-world deployment.

## Future Development

Planned extensions include:

1. Integrating a locally hosted language model for model-driven tool selection.
2. Comparing rule-based and LLM-based agent behavior.
3. Expanding the scenario dataset with ambiguous and adversarial cases.
4. Improving evaluation with per-action metrics and failure analysis.
5. Exploring standardized tool interfaces, including the Model Context Protocol (MCP).
6. Improving observability and structured decision logging.

## Research Scope

SafeCross is intended as a small experimental platform for exploring tool-based agent workflows, constrained decision-making, safety enforcement, and systematic evaluation.
