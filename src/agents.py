import os
from typing import Any, Callable, Dict

from langchain_google_genai import ChatGoogleGenerativeAI

from .schemas import StoryAnalysis, QAPlan


def _get_llm() -> ChatGoogleGenerativeAI:
    if not os.getenv("GOOGLE_API_KEY"):
        raise RuntimeError(
            "GOOGLE_API_KEY is not set. Set it as an environment variable before running."
        )

    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    return ChatGoogleGenerativeAI(model=model, temperature=0)


def story_understanding_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """Agent 1: use Gemini structured output to understand the story."""
    llm = _get_llm().with_structured_output(StoryAnalysis)

    prompt = f"""
You are a senior business analyst supporting a QA engineering team.
Analyze the user story below. Do not invent facts.
If the actor, goal, business value, or acceptance criteria are unclear,
record the missing information and state reasonable assumptions separately.
Set should_continue to false only when the story is too incomplete to analyze.

USER STORY:
{state.get("user_story", "")}
"""
    analysis = llm.invoke(prompt)
    result = analysis.model_dump()

    return {
        "story_analysis": result,
        "should_continue": result["should_continue"],
        "completed_agents": ["Story Understanding Agent"],
        "status": "story_understood",
    }


def impact_analysis_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """Agent 2: V1 deterministic impact-analysis baseline."""
    analysis = state.get("story_analysis", {})
    requirements = analysis.get("functional_requirements", [])

    impacted_areas = []
    if requirements:
        impacted_areas.append("Business functionality described by the requirements")
    if analysis.get("acceptance_criteria"):
        impacted_areas.append("Acceptance-criteria validation")
    if not impacted_areas:
        impacted_areas.append("Impact cannot be determined from the available story details")

    return {
        "impact_analysis": {
            "impacted_areas": impacted_areas,
            "potential_dependencies": [
                "Related application components and integrations should be identified during refinement"
            ],
            "impact_notes": "Initial V1 assessment based only on the supplied story; validate against the actual system design.",
        },
        "completed_agents": ["Change Impact Analysis Agent"],
    }


def coverage_analysis_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """Agent 3: V1 deterministic coverage-analysis baseline."""
    analysis = state.get("story_analysis", {})
    criteria = analysis.get("acceptance_criteria", [])

    coverage_areas = [
        "Positive / happy-path behavior",
        "Negative and validation behavior",
        "Boundary and edge cases",
        "Authorization / role access, where applicable",
        "Regression of related functionality",
    ]

    gaps = []
    if not criteria:
        gaps.append("Acceptance criteria are missing or were not identified.")
    if analysis.get("missing_information"):
        gaps.extend(analysis["missing_information"])

    return {
        "coverage_analysis": {
            "coverage_areas": coverage_areas,
            "identified_coverage_gaps": gaps,
            "acceptance_criteria_count": len(criteria),
            "coverage_notes": "V1 baseline checklist; refine based on product rules and system behavior.",
        },
        "completed_agents": ["Test Coverage Analysis Agent"],
    }


def qa_test_planner_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """Agent 4: combine story, impact, and coverage into a QA plan."""
    story = state.get("story_analysis", {})
    impact = state.get("impact_analysis", {})
    coverage = state.get("coverage_analysis", {})

    scenarios = []
    criteria = story.get("acceptance_criteria", [])

    for index, criterion in enumerate(criteria, start=1):
        scenarios.append({
            "scenario": f"Validate acceptance criterion {index}: {criterion}",
            "scenario_type": "Functional",
            "priority": "High",
            "expected_result": f"The application satisfies the criterion: {criterion}",
        })

    if not scenarios:
        scenarios.append({
            "scenario": "Validate the primary user journey once acceptance criteria are clarified",
            "scenario_type": "Functional",
            "priority": "High",
            "expected_result": "The intended business outcome is achieved and verified.",
        })

    for area in coverage.get("coverage_analysis", {}).get("coverage_areas", []):
        scenarios.append({
            "scenario": f"Assess {area.lower()} for the stated requirement",
            "scenario_type": "Additional coverage",
            "priority": "Medium",
            "expected_result": "Behavior is verified against agreed product rules.",
        })

    plan = QAPlan(
        test_scenarios=scenarios,
        risks=impact.get("impact_analysis", {}).get("potential_dependencies", []),
        coverage_gaps=coverage.get("coverage_analysis", {}).get("identified_coverage_gaps", []),
        assumptions=story.get("assumptions", []),
    )

    return {
        "qa_plan": plan.model_dump(),
        "final_report": _format_report(story, impact, coverage, plan.model_dump()),
        "completed_agents": ["QA Test Planner Agent"],
        "status": "completed",
    }


def _format_report(story, impact, coverage, plan) -> str:
    lines = [
        "# QA Analysis Report",
        "",
        "## Story Understanding",
        story.get("story_summary", "Not available"),
        "",
        "## Change Impact",
    ]
    lines.extend(f"- {item}" for item in impact.get("impact_analysis", {}).get("impacted_areas", []))
    lines += ["", "## Coverage Analysis"]
    lines.extend(f"- {item}" for item in coverage.get("coverage_analysis", {}).get("coverage_areas", []))
    lines += ["", "## Planned Test Scenarios"]
    for i, scenario in enumerate(plan.get("test_scenarios", []), start=1):
        lines.append(
            f"{i}. **{scenario['scenario']}** "
            f"({scenario['scenario_type']}, {scenario['priority']})"
        )
        lines.append(f"   Expected: {scenario['expected_result']}")
    lines += ["", "## Coverage Gaps"]
    lines.extend(f"- {item}" for item in plan.get("coverage_gaps", []))
    lines += ["", "## Assumptions"]
    lines.extend(f"- {item}" for item in plan.get("assumptions", []))
    return "\n".join(lines)


def safe_agent(agent_name: str, agent_fn: Callable) -> Callable:
    """Wrap an agent so an exception is captured in graph state."""
    def wrapped(state: Dict[str, Any]) -> Dict[str, Any]:
        try:
            return agent_fn(state)
        except Exception as exc:
            return {
                "errors": [f"{agent_name} failed: {type(exc).__name__}: {exc}"],
                "status": "failed",
                "completed_agents": [],
            }
    return wrapped
