# LangGraph QA Orchestrator — Version 1

A first-version, stateful QA workflow built with LangGraph and Python.

## V1 workflow

1. **Story Understanding Agent** — uses Gemini structured output to extract the requirement.
2. **Change Impact Analysis Agent** — produces an initial impact assessment (deterministic baseline).
3. **Test Coverage Analysis Agent** — identifies coverage areas and gaps (deterministic baseline).
4. **QA Test Planner Agent** — combines the analysis into a consolidated test plan.

The impact and coverage nodes run as parallel branches after story understanding. LangGraph joins their updates before the planner runs.

## Important implementation note

This is a portfolio-safe V1 baseline reconstructed from the implementation details: Gemini-backed story understanding, Pydantic structured output, parallel impact/coverage branches, conditional continuation, and safe agent wrappers. The impact, coverage, and planner agents are deliberately simple deterministic implementations in this V1; they are not represented as LLM-powered agents.

## Setup

Python 3.10+ recommended.

```bash
pip install -r requirements.txt
```

Set your Gemini API key:

**Windows CMD**
```cmd
set GOOGLE_API_KEY=your_api_key_here
```

**PowerShell**
```powershell
$env:GOOGLE_API_KEY="your_api_key_here"
```

Run:

```bash
python -m src.main
```

## Try another story

Edit the `sample_story` variable in `src/main.py`, or import `build_qa_graph` and invoke the compiled graph with your own story.

## Project structure

```text
langgraph-qa-orchestrator-v1/
├── src/
│   ├── __init__.py
│   ├── state.py
│   ├── schemas.py
│   ├── agents.py
│   ├── graph.py
│   └── main.py
├── requirements.txt
├── .gitignore
└── .env.example
```

## V1 boundaries

- No Jira connector or company Jira data is included.
- The sample story is synthetic.
- No credentials are committed.
- This is a V1 learning/portfolio implementation, not a claim of production readiness.
