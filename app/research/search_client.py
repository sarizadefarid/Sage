
from tavily import AsyncTavilyClient

from app.core.config import settings

client = AsyncTavilyClient(
    api_key=settings.TAVILY_API_KEY
)


async def search_web(query: str) -> dict:
    response = await client.search(
        query=query,
        search_depth="basic",
        max_results=5,
        include_answer=True,
    )

    return response
