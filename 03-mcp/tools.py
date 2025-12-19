import requests

def fetch_page_as_markdown(url: str) -> str:
    """
    Fetch a web page and convert it to markdown using Jina.ai reader service.

    Args:
        url: The URL of the web page to fetch (e.g., 'https://datatalks.club')

    Returns:
        The markdown content of the page
    """
    jina_url = f"https://r.jina.ai/{url}"

    try:
        response = requests.get(jina_url, timeout=30)
        response.raise_for_status()
        return response.text
    except requests.exceptions.RequestException as e:
        return f"Error fetching page: {str(e)}"