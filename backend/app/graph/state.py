import operator
from typing import Annotated, TypedDict


class AgentState(TypedDict):

    topic: str
    depth: str
    report_id: str
    user_id: str

    search_queries: list[str]
    research_plan: str

    search_results: Annotated[list[dict], operator.add]

    analyzed_content: str
    key_facts: list[str]

    verified_facts: list[str]
    disputed_facts: list[str]

    draft_report: str
    final_report: str

    quality_score: float
    evaluation_feedback: str
    needs_revision: bool
    revision_count: int

    current_agent: str
    messages: Annotated[list, operator.add]
    errors: Annotated[list[str], operator.add]
