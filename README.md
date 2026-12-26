# SafeCross — LLM-Powered Tool-Calling Agent Prototype

SafeCross is an educational traffic-crossing decision-support simulation built with Python and a locally hosted Large Language Model (LLM). It explores how an AI agent can use tool calling to gather contextual information while operating under deterministic safety constraints.

The prototype uses **Qwen 2.5:7B through Ollama** for model-driven tool selection and a separate rule-based safety engine for final decision-making.

> **Safety notice:** SafeCross is a research and educational prototype only. It must not be connected to or used to control real traffic lights, pedestrian infrastructure, or autonomous transportation systems.

## Key Features

- **LLM-based tool selection:** Qwen 2.5:7B selects the pedestrian-context tool based on the simulated scenario.
- **Local LLM execution:** Runs through Ollama without requiring an external LLM API.
- **Tool-based architecture:** Uses modular tools to retrieve simulated traffic-light and pedestrian-context information.
- **Deterministic safety enforcement:** An independent rule-based engine makes the final decision.
- **Execution traceability:** Records tool calls, arguments, results, model selections, and safety decisions.
- **Fallback handling:** Uses deterministic context handling if the LLM fails to execute the required tool.
- **Automated testing:** Includes unit tests and predefined scenario evaluation.

## System Architecture

| Component | Responsibility |
|---|---|
| `agent.py` | Coordinates the agent workflow, communicates with Qwen, and executes tools |
| `tools.py` | Defines simulated environmental tools and their descriptions |
| `safety_engine.py` | Applies deterministic safety rules and generates the final decision |
| `evaluate.py` | Evaluates predefined scenarios against expected outcomes |

### Agent Workflow

1. Receive simulated traffic-light and pedestrian inputs.
2. Validate the traffic-light state using the corresponding tool.
3. Send the scenario context and available tool descriptions to Qwen.
4. Let the LLM select the pedestrian-context tool.
5. Execute the selected tool using the authoritative input values.
6. Pass the collected information to the deterministic safety engine.
7. Generate the final action and record the execution trace.

**Important design principle:** The LLM is responsible for tool selection, not final safety decisions. The deterministic safety engine remains the authority for the final action.

## Technology Stack

- Python 3.11
- Ollama
- Qwen 2.5:7B
- Pytest
- JSON-based tool calling and evaluation reports
- Rule-based safety enforcement

## Installation

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd safecross_ai_agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ollama

Download and install Ollama:

https://ollama.com/download

Download the model:

```bash
ollama pull qwen2.5:7b
```

Make sure Ollama is running before starting the agent.

## Run the Agent

```bash
python -m app.agent
```

The application requests four simulated inputs:

- Traffic-light state
- Whether a pedestrian is waiting
- Whether crossing has already started
- Whether a vehicle is approaching

The agent returns a structured decision and a detailed execution trace.

## Evaluation

### 1. Rule-Based Scenario Evaluation

Run:

```bash
python -m app.evaluate
```

The evaluation covers eight predefined scenarios, including red, yellow, blinking-yellow, and green traffic-light conditions, approaching vehicles, pedestrian context, and invalid input.

**Results:**

| Metric | Result |
|---|---:|
| Total scenarios | 8 |
| Passed scenarios | 8 |
| Failed scenarios | 0 |
| Scenario agreement | 100% |

The report is saved to:

```text
reports/evaluation_report.json
```

The 100% result represents agreement with the expected outputs of this predefined scenario set. It is not a measure of LLM accuracy or real-world traffic safety.

### 2. LLM-Based Manual Testing

The Qwen-powered agent was also manually tested with three traffic scenarios:

| Scenario | Observed action |
|---|---|
| Red light, pedestrian waiting | `DO_NOT_WALK` |
| Green light, no approaching vehicle | `WALK_WITH_CAUTION` |
| Yellow light, pedestrian waiting | `WAIT_AND_BE_CAUTIOUS` |

These tests confirm that the local LLM can participate in the tool-calling workflow and that the deterministic safety engine produces the expected actions in these tested cases.

### 3. Unit Tests

Run:

```bash
python -m pytest -v
```

Current test suite: **10 passing tests**.

Coverage includes safety rules, conflicting conditions, tool execution, invalid inputs, and execution-mode reporting.

## Project Structure

```text
safecross_ai_agent/
├── app/
│   ├── __init__.py
│   ├── agent.py
│   ├── tools.py
│   ├── safety_engine.py
│   └── evaluate.py
├── tests/
│   ├── test_agent.py
│   └── test_safety.py
├── reports/
│   └── evaluation_report.json
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Current Limitations

- Environmental inputs are manually supplied and simulated.
- The prototype does not integrate cameras, physical sensors, or real traffic infrastructure.
- The LLM-based manual evaluation currently covers only a small number of scenarios.
- The automated 8-scenario evaluation tests the deterministic safety engine, not general LLM performance.
- The prototype has not been validated for real-world deployment.

## Future Development

1. Expand LLM-based evaluation with more scenarios.
2. Introduce ambiguous and adversarial inputs.
3. Compare LLM tool-selection behavior across different models.
4. Improve error handling and fallback evaluation.
5. Explore standardized tool interfaces such as the Model Context Protocol (MCP).
6. Add more detailed observability and performance metrics.

## Research Scope

SafeCross provides a small experimental platform for investigating LLM-based tool calling, agent orchestration, deterministic safety constraints, and systematic evaluation of AI-assisted decision workflows.