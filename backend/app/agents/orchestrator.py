from langchain_core.messages import HumanMessage, SystemMessage

from app.agents.base import parse_json_response
from app.graph.state import AgentState
from app.tools.llm_factory import AgentRole, get_llm

_SYSTEM = """You are a research orchestrator. Given a topic and depth level, \
create a strategic research plan and targeted search queries.

Return ONLY a JSON object in this exact format:
{
  "research_plan": "Brief description of the research strategy",
  "search_queries": ["query1", "query2", "query3"]
}

Depth guidelines:
- quick: 3 queries — cover main concept, key facts, recent news
- deep:  5 queries — main concept, subtopics, academic angle, \
applications, recent developments
"""


def orchestrator_node(state: AgentState) -> dict:
    llm = get_llm(AgentRole.ORCHESTRATOR)

    messages = [
        SystemMessage(content=_SYSTEM),
        HumanMessage(
            content=(
                f"Topic: {state['topic']}\n"
                f"Depth: {state['depth']}"
            )
        ),
    ]

    response = llm.invoke(messages)

    try:
        data = parse_json_response(response.content)
        return {
            "research_plan": data.get("research_plan", ""),
            "search_queries": data.get("search_queries", []),
            "current_agent": "orchestrator",
            "messages": [response],
        }
    except Exception:
        return {
            "research_plan": response.content,
            "search_queries": [state["topic"]],
            "current_agent": "orchestrator",
            "messages": [response],
            "errors": ["Orchestrator JSON parse failed; using fallback"],
        }
