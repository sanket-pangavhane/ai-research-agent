from enum import Enum

from langchain_openai import ChatOpenAI

from app.config import settings


class AgentRole(str, Enum):
    ORCHESTRATOR = "orchestrator"
    SEARCH = "search"
    ANALYZER = "analyzer"
    FACT_CHECKER = "fact_checker"
    WRITER = "writer"
    EVALUATOR = "evaluator"


_ROLE_CONFIG: dict[str, dict] = {
    AgentRole.ORCHESTRATOR: {
        "model": None,
        "temperature": 0.1,
    },
    AgentRole.SEARCH: {
        "model": "subagent",
        "temperature": 0.0,
    },
    AgentRole.ANALYZER: {
        "model": "subagent",
        "temperature": 0.2,
    },
    AgentRole.FACT_CHECKER: {
        "model": "subagent",
        "temperature": 0.0,
    },
    AgentRole.WRITER: {
        "model": None,
        "temperature": 0.7,
    },
    AgentRole.EVALUATOR: {
        "model": "subagent",
        "temperature": 0.1,
    },
}


def get_llm(role: AgentRole) -> ChatOpenAI:
    config = _ROLE_CONFIG[role]
    use_subagent = config["model"] == "subagent"
    model_name = (
        settings.SUBAGENT_MODEL if use_subagent
        else settings.ORCHESTRATOR_MODEL
    )
    return ChatOpenAI(
        model=model_name,
        temperature=config["temperature"],
        api_key=settings.OPENAI_API_KEY,
    )
