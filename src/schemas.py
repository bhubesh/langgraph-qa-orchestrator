from typing import List
from pydantic import BaseModel, Field


class StoryAnalysis(BaseModel):
    """Structured output produced by the Story Understanding Agent."""

    story_summary: str = Field(description="Short summary of the user story.")
    actor: str = Field(description="Primary user or actor. Use 'Unspecified' if missing.")
    goal: str = Field(description="What the actor wants to achieve.")
    business_value: str = Field(description="Why the capability is useful.")
    functional_requirements: List[str] = Field(default_factory=list)
    acceptance_criteria: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    missing_information: List[str] = Field(default_factory=list)
    should_continue: bool = Field(
        description="False when essential information is too incomplete to proceed."
    )


class TestScenario(BaseModel):
    scenario: str
    scenario_type: str
    priority: str
    expected_result: str


class QAPlan(BaseModel):
    test_scenarios: List[TestScenario] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)
    coverage_gaps: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
