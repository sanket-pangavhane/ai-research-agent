from langchain_community.document_loaders import ArxivLoader
from langchain_community.tools import DuckDuckGoSearchRun, WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_core.tools import BaseTool, tool


def _make_duckduckgo() -> BaseTool:
    return DuckDuckGoSearchRun()


def _make_wikipedia() -> BaseTool:
    return WikipediaQueryRun(
        api_wrapper=WikipediaAPIWrapper(
            top_k_results=3,
            doc_content_chars_max=2000,
        )
    )


@tool
def arxiv_search(query: str) -> str:
    """Search ArXiv for academic papers on a given query."""
    try:
        docs = ArxivLoader(query=query, load_max_docs=3).load()
        return "\n\n".join(
            f"Title: {d.metadata.get('Title', 'N/A')}\n{d.page_content[:1500]}"
            for d in docs
        )
    except Exception as e:
        return f"ArXiv search failed: {e}"


def _make_arxiv() -> BaseTool:
    return arxiv_search


_REGISTRY: dict[str, callable] = {
    "duckduckgo_search": _make_duckduckgo,
    "wikipedia": _make_wikipedia,
    "arxiv": _make_arxiv,
}


class ToolRegistry:
    @staticmethod
    def get_all() -> list[BaseTool]:
        return [factory() for factory in _REGISTRY.values()]

    @staticmethod
    def get(name: str) -> BaseTool | None:
        factory = _REGISTRY.get(name)
        return factory() if factory else None

    @staticmethod
    def get_search_tools() -> list[BaseTool]:
        return [_make_duckduckgo(), _make_wikipedia()]

    @staticmethod
    def get_academic_tools() -> list[BaseTool]:
        return [_make_arxiv(), _make_wikipedia()]

    @staticmethod
    def available_names() -> list[str]:
        return list(_REGISTRY.keys())
