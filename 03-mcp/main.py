from fastmcp import FastMCP
import requests
from search import min_search

mcp = FastMCP("Demo 🚀")

@mcp.tool()  # ⚠️ Falta los paréntesis aquí también
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b

@mcp.tool()  # ✅ Agrega paréntesis
def fetch_page_as_markdown(url: str) -> str:
    """
    Fetch a web page and convert it to markdown using Jina.ai reader service.

    Args:
        url: The URL of the web page to fetch (e.g., 'https://datatalks.club')

    Returns:
        The markdown content of the page
    """
    # ✅ Usar Jina.ai reader service
    jina_url = f"https://r.jina.ai/{url}"
    response = requests.get(jina_url)
    response.raise_for_status()
    return response.text

@mcp.tool()
def search(query: str) -> str:
    """
    Search for a query in the documents.

    Args:
        query: The query to search for

    Returns:
        The search results
    """
    return min_search(query)

if __name__ == "__main__":
    mcp.run()