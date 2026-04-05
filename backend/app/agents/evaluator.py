from langchain_core.messages import HumanMessage, SystemMessage

from app.agents.base import parse_json_response
from app.graph.state import AgentState
from app.tools.llm_factory import AgentRole, get_llm

_SYSTEM = """You are a research quality evaluator. Assess the provided \
research report against the original topic.

Score each dimension 0-10:
1. Completeness  — does it fully cover the topic?
2. Accuracy      — are claims supported by evidence?
3. Structure     — is it well-organised and readable?
4. Depth         — is the analysis sufficiently detailed?
5. Clarity       — is the writing clear and professional?

Return ONLY a JSON object in this exact format:
{
  "quality_score": 7.5,
  "needs_revision": false,
  "evaluation_feedback": "Specific, actionable feedback for improvement."
}

Set needs_revision to true if quality_score < 7.0.
"""


def evaluator_node(state: AgentState) -> dict:
    llm = get_llm(AgentRole.EVALUATOR)

    messages = [
        SystemMessage(content=_SYSTEM),
        HumanMessage(
            content=(
                f"Original topic: {state['topic']}\n\n"
                f"Report to evaluate:\n{state['final_report']}"
            )
        ),
    ]

    response = llm.invoke(messages)
    revision_count = state.get("revision_count", 0) + 1

    try:
        data = parse_json_response(response.content)
        quality_score = float(data.get("quality_score", 7.0))
        needs_revision = bool(
            data.get("needs_revision", quality_score < 7.0)
        )
        return {
            "quality_score": quality_score,
            "needs_revision": needs_revision,
            "evaluation_feedback": data.get(
                "evaluation_feedback", ""
            ),
            "revision_count": revision_count,
            "current_agent": "evaluator",
            "messages": [response],
        }
    except Exception:
        return {
            "quality_score": 7.0,
            "needs_revision": False,
            "evaluation_feedback": response.content,
            "revision_count": revision_count,
            "current_agent": "evaluator",
            "messages": [response],
            "errors": [
                "Evaluator JSON parse failed; accepting report as-is"
            ],
        }
