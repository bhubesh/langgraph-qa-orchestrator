from typing import Any, Dict, List, Optional, TypedDict


class QAOrchestratorState(TypedDict, total=False):
    # Input
    user_story: str

    # Agent 1
    story_analysis: Dict[str, Any]
    should_continue: bool

    # Parallel Agent 2 and Agent 3
    impact_analysis: Dict[str, Any]
    coverage_analysis: Dict[str, Any]

    # Agent 4 and final output
    qa_plan: Dict[str, Any]
    final_report: str

    # Orchestration / observability
    completed_agents: List[str]
    errors: List[str]
    status: str
