
from app.core.config import settings


async def search_web(query: str) -> dict:
    if not settings.TAVILY_API_KEY:
        raise RuntimeError("Veb axtarış üçün Tavily API açarı konfiqurasiya edilməyib.")
    try:
        from tavily import AsyncTavilyClient
    except ImportError as exc:
        raise RuntimeError("Veb axtarış kitabxanası quraşdırılmayıb.") from exc

    client = AsyncTavilyClient(api_key=settings.TAVILY_API_KEY)
    response = await client.search(
        query=query,
        search_depth="basic",
        max_results=5,
        include_answer=True,
    )

    return response
