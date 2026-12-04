from types import SimpleNamespace
from unittest.mock import AsyncMock

from app.ai import ai_services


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
