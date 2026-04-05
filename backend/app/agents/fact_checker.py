from langchain_core.messages import HumanMessage, SystemMessage

from app.agents.base import parse_json_response
from app.graph.state import AgentState
from app.tools.llm_factory import AgentRole, get_llm

_SYSTEM = """You are a rigorous fact-checker. Verify each provided fact \
against the available source material.

Classify each fact as:
- VERIFIED: Supported by at least one source clearly
- DISPUTED: Contradicted by sources, unverifiable, or overly speculative

Return ONLY a JSON object in this exact format:
{
  "verified_facts": ["Verified fact 1", "Verified fact 2", ...],
  "disputed_facts": ["Disputed claim (reason)", ...]
}
"""


def fact_checker_node(state: AgentState) -> dict:
    llm = get_llm(AgentRole.FACT_CHECKER)

    facts_text = "\n".join(
        f"- {f}" for f in state["key_facts"]
    )
    sources_text = "\n\n".join(
        f"[{r['source']}]: {r['content'][:600]}"
        for r in state["search_results"][:6]
    )

    messages = [
        SystemMessage(content=_SYSTEM),
        HumanMessage(
            content=(
                f"Facts to verify:\n{facts_text}\n\n"
                f"Available sources:\n{sources_text}"
            )
        ),
    ]

    response = llm.invoke(messages)

    try:
        data = parse_json_response(response.content)
        return {
            "verified_facts": data.get("verified_facts", []),
            "disputed_facts": data.get("disputed_facts", []),
            "current_agent": "fact_checker",
            "messages": [response],
        }
    except Exception:
        return {
            "verified_facts": state["key_facts"],
            "disputed_facts": [],
            "current_agent": "fact_checker",
            "messages": [response],
            "errors": ["Fact-checker JSON parse failed; accepting all facts"],
        }
