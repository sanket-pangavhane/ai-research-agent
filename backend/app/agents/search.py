from langchain_core.messages import HumanMessage, SystemMessage

from app.graph.state import AgentState
from app.tools.llm_factory import AgentRole, get_llm
from app.tools.search_tools import ToolRegistry

_SYSTEM = """You are a research search specialist. Use the available tools \
to find comprehensive information for the given research query.
Always prefer using multiple tools to gather diverse perspectives."""


def search_node(state: AgentState) -> dict:
    llm = get_llm(AgentRole.SEARCH)
    tools = ToolRegistry.get_all()
    llm_with_tools = llm.bind_tools(tools)

    results: list[dict] = []
    errors: list[str] = []

    for query in state["search_queries"]:
        try:
            messages = [
                SystemMessage(content=_SYSTEM),
                HumanMessage(
                    content=(
                        f"Research query: {query}\n"
                        f"Overall topic: {state['topic']}"
                    )
                ),
            ]
            response = llm_with_tools.invoke(messages)

            for tool_call in response.tool_calls:
                tool = ToolRegistry.get(tool_call["name"])
                if tool:
                    raw = tool.invoke(tool_call["args"])
                    results.append(
                        {
                            "query": query,
                            "source": tool_call["name"],
                            "content": str(raw)[:2000],
                        }
                    )
        except Exception as exc:
            errors.append(
                f"Search failed for '{query}': {exc}"
            )

    update: dict = {
        "search_results": results,
        "current_agent": "search",
        "messages": [],
    }
    if errors:
        update["errors"] = errors
    return update
