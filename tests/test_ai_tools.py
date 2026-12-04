from types import SimpleNamespace
from unittest.mock import AsyncMock
import builtins

from app.ai import ai_services
from app.research import search_client


async def test_unknown_tool_returns_tool_error_and_continues(monkeypatch):
    unknown_call = SimpleNamespace(
        id="call-1",
        function=SimpleNamespace(name="missing_tool", arguments="{}"),
    )
    tool_response = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(tool_calls=[unknown_call]))]
    )
    final_response = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(tool_calls=None, content="Hazırdır"))]
    )
    request = AsyncMock(side_effect=[tool_response, final_response])
    monkeypatch.setattr(ai_services, "send_request_to_openai", request)
    monkeypatch.setattr(ai_services, "extract_text_from_response", lambda response: "Hazırdır")

    result = await ai_services.generate_response("Salam", [])

    assert result == "Hazırdır"
    second_messages = request.await_args_list[1].kwargs["messages"]
    assert "Naməlum alət" in second_messages[-1]["content"]


async def test_search_library_missing_does_not_break_application_import(monkeypatch):
    monkeypatch.setattr(search_client.settings, "TAVILY_API_KEY", "test-key")
    original_import = builtins.__import__

    def import_without_tavily(name, *args, **kwargs):
        if name == "tavily":
            raise ModuleNotFoundError("No module named 'tavily'")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", import_without_tavily)
    try:
        await search_client.search_web("test")
    except RuntimeError as error:
        assert "kitabxanası quraşdırılmayıb" in str(error)
    else:
        raise AssertionError("Missing Tavily dependency should be reported as a search error")


async def test_research_tool_returns_and_appends_source_metadata(monkeypatch):
    tool_call = SimpleNamespace(
        id="call-search",
        function=SimpleNamespace(
            name="search_web",
            arguments='{"query":"Latest AI news December 2026"}',
        ),
    )
    tool_response = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(tool_calls=[tool_call]))]
    )
    final_response = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(tool_calls=None, content="Son AI xəbərləri."))]
    )
    request = AsyncMock(side_effect=[tool_response, final_response])
    research = AsyncMock(return_value={
        "answer": "Tavily xülasəsi",
        "results": [{
            "title": "AI xəbərləri",
            "url": "https://example.com/ai-news",
            "content": "Yeni model elan edildi.",
            "published_date": "2026-12-03",
            "score": 0.95,
        }],
    })
    monkeypatch.setattr(ai_services, "send_request_to_openai", request)
    monkeypatch.setattr(ai_services, "research_web", research)
    monkeypatch.setattr(ai_services, "extract_text_from_response", lambda response: "Son AI xəbərləri.")

    answer = await ai_services.generate_response("Latest AI news December 2026", [])

    assert research.await_count == 1
    tool_message = request.await_args_list[1].kwargs["messages"][-1]
    assert '"published_date": "2026-12-03"' in tool_message["content"]
    assert "https://example.com/ai-news" in answer
    assert "2026-12-03" in answer
