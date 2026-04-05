from langgraph.graph import END, START, StateGraph
from app.graph.state import AgentState

MAX_REVISIONS = 2


def _revision_router(state: AgentState) -> str:
    if (
        state.get("needs_revision", False)
        and state.get("revision_count", 0) < MAX_REVISIONS
    ):
        return "writer"
    return END


def build_graph() -> StateGraph:
    from app.agents.orchestrator import orchestrator_node
    from app.agents.search import search_node
    from app.agents.analyzer import analyzer_node
    from app.agents.fact_checker import fact_checker_node
    from app.agents.writer import writer_node
    from app.agents.evaluator import evaluator_node

    graph = StateGraph(AgentState)

    graph.add_node("orchestrator", orchestrator_node)
    graph.add_node("search", search_node)
    graph.add_node("analyzer", analyzer_node)
    graph.add_node("fact_checker", fact_checker_node)
    graph.add_node("writer", writer_node)
    graph.add_node("evaluator", evaluator_node)

    graph.add_edge(START, "orchestrator")
    graph.add_edge("orchestrator", "search")
    graph.add_edge("search", "analyzer")
    graph.add_edge("analyzer", "fact_checker")
    graph.add_edge("fact_checker", "writer")
    graph.add_edge("writer", "evaluator")

    graph.add_conditional_edges(
        "evaluator",
        _revision_router,
        {"writer": "writer", END: END},
    )

    return graph.compile()
