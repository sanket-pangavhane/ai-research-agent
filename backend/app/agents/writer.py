from langchain_core.messages import HumanMessage, SystemMessage

from app.graph.state import AgentState
from app.tools.llm_factory import AgentRole, get_llm

_SYSTEM = """You are an expert research writer. Produce a comprehensive, \
well-structured research report in Markdown format.

Required structure:
# {Topic}
## Executive Summary
## Key Findings
## Detailed Analysis
## Verified Facts
## Limitations & Disputed Claims
## Conclusion

Guidelines:
- Use professional, clear language
- Include specific data points from the analysis
- Note source types (web, Wikipedia, academic) where relevant
- If revising, directly address the provided feedback
- Output ONLY the Markdown report, no extra commentary
"""


def writer_node(state: AgentState) -> dict:
    llm = get_llm(AgentRole.WRITER)

    verified = "\n".join(
        f"- {f}" for f in state.get("verified_facts", [])
    )
    disputed = "\n".join(
        f"- {f}" for f in state.get("disputed_facts", [])
    )

    feedback_section = ""
    if state.get("evaluation_feedback") and state.get("revision_count", 0) > 0:
        feedback_section = (
            f"\n\n**Revision requested. Address this feedback:**\n"
            f"{state['evaluation_feedback']}"
        )

    messages = [
        SystemMessage(content=_SYSTEM),
        HumanMessage(
            content=(
                f"Topic: {state['topic']}\n"
                f"Research Plan: {state['research_plan']}\n\n"
                f"Analysis:\n{state['analyzed_content']}\n\n"
                f"Verified Facts:\n{verified}\n\n"
                f"Disputed Claims:\n{disputed}"
                f"{feedback_section}"
            )
        ),
    ]

    response = llm.invoke(messages)
    report = response.content

    return {
        "draft_report": report,
        "final_report": report,
        "current_agent": "writer",
        "messages": [response],
    }
