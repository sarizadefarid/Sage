
from app.research.search_client import search_web


async def research_web(query: str) -> dict:
    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    results = await search_web(query)

    return results
