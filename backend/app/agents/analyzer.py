from langchain_core.messages import HumanMessage, SystemMessage

from app.agents.base import parse_json_response
from app.graph.state import AgentState
from app.tools.llm_factory import AgentRole, get_llm

_SYSTEM = """You are a research analyst. Synthesize multiple search results \
into a structured, coherent analysis.

Return ONLY a JSON object in this exact format:
{
  "analyzed_content": "Comprehensive multi-paragraph synthesis...",
  "key_facts": ["Specific verifiable fact 1", "fact 2", ...]
}

Guidelines:
- analyzed_content: thorough synthesis, identify themes, note conflicts
- key_facts: 5-10 specific, verifiable, distinct facts with context
"""


def analyzer_node(state: AgentState) -> dict:
    llm = get_llm(AgentRole.ANALYZER)

    results_text = "\n\n".join(
        f"[{r['source']}] Query: {r['query']}\n{r['content']}"
        for r in state["search_results"]
    )

    messages = [
        SystemMessage(content=_SYSTEM),
        HumanMessage(
            content=(
                f"Topic: {state['topic']}\n\n"
                f"Search Results:\n{results_text}"
            )
        ),
    ]

    response = llm.invoke(messages)

    try:
        data = parse_json_response(response.content)
        return {
            "analyzed_content": data.get("analyzed_content", ""),
            "key_facts": data.get("key_facts", []),
            "current_agent": "analyzer",
            "messages": [response],
        }
    except Exception:
        return {
            "analyzed_content": response.content,
            "key_facts": [],
            "current_agent": "analyzer",
            "messages": [response],
            "errors": ["Analyzer JSON parse failed"],
        }
