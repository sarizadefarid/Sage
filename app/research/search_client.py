import re

from app.core.config import settings

_NEWS_QUERY = re.compile(r"\b(news|xəbər\w*)\b", re.IGNORECASE)
_RECENT_QUERY = re.compile(
    r"\b(latest|recent|current|today|this week|this month|son|aktual|bu gün)\b",
    re.IGNORECASE,
)


async def search_web(query: str) -> dict:
    if not settings.TAVILY_API_KEY:
        raise RuntimeError("Veb axtarış üçün Tavily API açarı konfiqurasiya edilməyib.")
    try:
        from tavily import AsyncTavilyClient
    except ImportError as exc:
        raise RuntimeError("Veb axtarış kitabxanası quraşdırılmayıb.") from exc

    search_options = {
        "search_depth": "basic",
        "max_results": 5,
        "include_answer": True,
    }
    if _NEWS_QUERY.search(query):
        search_options["topic"] = "news"
        if _RECENT_QUERY.search(query):
            search_options["time_range"] = "month"

    try:
        async with AsyncTavilyClient(api_key=settings.TAVILY_API_KEY) as client:
            return await client.search(query=query, **search_options)
    except Exception as exc:
        raise RuntimeError("Tavily veb axtarış sorğusu uğursuz oldu.") from exc
