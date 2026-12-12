from langchain_tavily import TavilySearch
from src.core.config.config import TAVILY_API_KEY

class SearchTool:

    @staticmethod
    def tavily_search_tool() -> TavilySearch:
        return TavilySearch(api_key=TAVILY_API_KEY , max_results=3)