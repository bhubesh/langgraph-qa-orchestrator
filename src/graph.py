from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

from .state import QAOrchestratorState
from .agents import (
    story_understanding_agent,
    impact_analysis_agent,
    coverage_analysis_agent,
    qa_test_planner_agent,
    safe_agent,
)


def fan_out_analysis(state: QAOrchestratorState):
    """Route to both independent analysis agents after story understanding."""
    if state.get("errors") or not state.get("should_continue", False):
        return END

    # Both agents receive the same read-only snapshot and write to distinct keys.
    return [
        Send("impact_analysis", state),
        Send("coverage_analysis", state),
    ]


def build_qa_graph():
    graph = StateGraph(QAOrchestratorState)

    graph.add_node(
        "story_understanding",
        safe_agent("Story Understanding Agent", story_understanding_agent),
    )
    graph.add_node(
        "impact_analysis",
        safe_agent("Change Impact Analysis Agent", impact_analysis_agent),
    )
    graph.add_node(
        "coverage_analysis",
        safe_agent("Test Coverage Analysis Agent", coverage_analysis_agent),
    )
    graph.add_node(
        "qa_test_planner",
        safe_agent("QA Test Planner Agent", qa_test_planner_agent),
    )

    graph.add_edge(START, "story_understanding")
    graph.add_conditional_edges("story_understanding", fan_out_analysis)

    # The planner is triggered after both parallel branches complete.
    graph.add_edge(["impact_analysis", "coverage_analysis"], "qa_test_planner")
    graph.add_edge("qa_test_planner", END)

    return graph.compile()
