from pprint import pprint

from .graph import build_qa_graph


def main():
    # Synthetic example only. Replace with your own non-confidential sample story.
    sample_story = """
    As a service advisor, I want to view the service history for a vehicle
    so that I can understand its previous maintenance activity.

    Acceptance criteria:
    1. An authorized service advisor can view the vehicle's service history.
    2. The history displays service date, dealer, and service summary.
    3. A user without the required access cannot view the history.
    """

    app = build_qa_graph()
    initial_state = {
        "user_story": sample_story,
        "completed_agents": [],
        "errors": [],
        "status": "started",
    }

    result = app.invoke(initial_state)

    print("\n=== GRAPH STATUS ===")
    print(result.get("status", "unknown"))

    print("\n=== COMPLETED AGENTS ===")
    pprint(result.get("completed_agents", []))

    print("\n=== ERRORS ===")
    pprint(result.get("errors", []))

    print("\n=== STORY ANALYSIS ===")
    pprint(result.get("story_analysis", {}))

    print("\n=== IMPACT ANALYSIS ===")
    pprint(result.get("impact_analysis", {}))

    print("\n=== COVERAGE ANALYSIS ===")
    pprint(result.get("coverage_analysis", {}))

    print("\n=== FINAL QA REPORT ===")
    print(result.get("final_report", "No final report was generated."))


if __name__ == "__main__":
    main()
