
from langchain_community.tools.tavily_search import TavilySearchResults
from utils.config import TAVILY_API_KEY , MAX_SEARCH_RESULTS
import os
os.environ["TAVILY_API_KEY"] = TAVILY_API_KEY

def get_search_tool():
    """
        Returns a configured Tavily search tool.

        TavilySearchResults is a pre-built LangChain tool that:
        1. Takes a search query string
        2. Hits the Tavily API
        3. Returns a list of {url, content} results

        max_results controls how many web pages it returns per search.
    """

    search_tool = TavilySearchResults(
        max_results = MAX_SEARCH_RESULTS,
        include_answer = True,
        include_raw_content = False
    )
    return search_tool