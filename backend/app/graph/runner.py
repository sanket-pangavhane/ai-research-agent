from app.graph.state import AgentState
from app.graph.workflow import build_graph


def run_research(
    report_id: str,
    user_id: str,
    topic: str,
    depth: str,
) -> AgentState:
    graph = build_graph()

    initial_state: AgentState = {
        "topic": topic,
        "depth": depth,
        "report_id": report_id,
        "user_id": user_id,
        "search_queries": [],
        "research_plan": "",
        "search_results": [],
        "analyzed_content": "",
        "key_facts": [],
        "verified_facts": [],
        "disputed_facts": [],
        "draft_report": "",
        "final_report": "",
        "quality_score": 0.0,
        "evaluation_feedback": "",
        "needs_revision": False,
        "revision_count": 0,
        "current_agent": "orchestrator",
        "messages": [],
        "errors": [],
    }

    return graph.invoke(initial_state)
