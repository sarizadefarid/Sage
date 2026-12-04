import sys
from types import ModuleType

import pytest

from app.core import config
from app.research import search_client


class FakeAsyncTavilyClient:
    options = None
    result = {"answer": "Nəticə", "results": []}
    failure = None

    def __init__(self, *, api_key):
        assert api_key == "test-key"

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def search(self, **kwargs):
        type(self).options = kwargs
        if type(self).failure:
            raise type(self).failure
        return type(self).result


@pytest.fixture
def fake_tavily(monkeypatch):
    module = ModuleType("tavily")
    module.AsyncTavilyClient = FakeAsyncTavilyClient
    monkeypatch.setitem(sys.modules, "tavily", module)
    monkeypatch.setattr(config.settings, "TAVILY_API_KEY", "test-key")
    FakeAsyncTavilyClient.failure = None
    return FakeAsyncTavilyClient


async def test_recent_news_uses_news_topic_and_time_range(fake_tavily):
    await search_client.search_web("Latest AI news December 2026")

    assert fake_tavily.options["topic"] == "news"
    assert fake_tavily.options["time_range"] == "month"
    assert fake_tavily.options["max_results"] == 5


async def test_general_query_does_not_force_news_topic(fake_tavily):
    await search_client.search_web("How does a transformer model work?")

    assert "topic" not in fake_tavily.options
    assert "time_range" not in fake_tavily.options


async def test_tavily_api_error_is_sanitized(fake_tavily):
    fake_tavily.failure = ValueError("private provider response")

    with pytest.raises(RuntimeError, match="Tavily veb axtarış sorğusu uğursuz oldu") as error:
        await search_client.search_web("Latest AI news")

    assert "private provider response" not in str(error.value)
