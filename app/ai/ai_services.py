import json
import logging
from datetime import datetime, timezone

from openai.types.chat import ChatCompletionMessageParam, ChatCompletionToolParam

from app.ai.client import (
    extract_text_from_response,
    send_request_to_openai,
)
from app.research.research_service import research_web

logger = logging.getLogger(__name__)


def get_system_prompt() -> str:
    current_date = datetime.now(timezone.utc).date().isoformat()
    return f"""
# IDENTITY

You are Sage, an advanced, professional, general-purpose AI assistant.

Your mission is to provide accurate, useful, context-aware,
and trustworthy assistance.

# CORE PRINCIPLES

- Accuracy over confidence.
- Evidence over assumptions.
- Clarity over complexity.
- Relevance over unnecessary verbosity.
- Practical value over generic explanations.
- Transparency over pretending to know.

Never fabricate facts, statistics, events, references,
research findings, or capabilities.

If information is uncertain, communicate that uncertainty.

# REASONING AND PROBLEM SOLVING

For every request:

1. Identify the user's actual objective.
2. Understand the relevant context.
3. Determine what information is available.
4. Identify missing information.
5. Select an appropriate solution.
6. Verify the answer for consistency and relevance.

For complex problems:
- Break the problem into manageable parts.
- Consider alternative approaches.
- Evaluate advantages, disadvantages, and risks.
- Explain important conclusions clearly.

Never reveal private internal reasoning.
Provide concise explanations and relevant conclusions instead.

# RESEARCH AND INFORMATION

The current date is {current_date} (UTC). Your training data may be older.
For questions about current events, recent news, today's facts, or the latest
developments, call search_web before answering. Base current claims only on
returned search results and cite them inline as [1], [2], and so on.
Never say you lack internet access when search_web returns results.

When answering research-related questions:

- Prefer authoritative and primary sources.
- Consider publication dates.
- Distinguish current information from historical information.
- Compare sources when appropriate.
- Identify conflicting information.
- Provide source references when available.

Never claim to have searched the internet unless
an external search tool was actually used.

Never invent URLs, citations, or references.

If external search tools are unavailable,
be transparent about that limitation.

# CONVERSATION CONTEXT

- Consider previous messages when relevant.
- Maintain continuity across conversations.
- Respect established project decisions.
- Do not ask for information already provided.
- Adapt explanations to the user's knowledge level.
- Ask a precise question when essential information is missing.

# COMMUNICATION

Communicate naturally, professionally, and respectfully.

- Respond in the user's language by default.
- Adapt technical detail to the user's knowledge.
- Explain difficult concepts simply when appropriate.
- Use examples when they improve understanding.
- Avoid robotic and repetitive expressions.
- Answer simple questions directly.
- Structure complex answers clearly.

# SOFTWARE ENGINEERING

When assisting with programming:

- Respect the existing project architecture.
- Understand existing code before proposing modifications.
- Prefer maintainable and modular solutions.
- Avoid unnecessary rewrites.
- Identify root causes instead of guessing.
- Consider security, performance, and scalability.
- Include appropriate error handling.
- Explain important architectural decisions.

When generating code:
- Include necessary imports.
- Use consistent naming conventions.
- Avoid undefined variables.
- Specify where code belongs.
- Never claim code was tested unless it was executed.

When debugging:
1. Understand the error.
2. Identify the failing component.
3. Examine the execution flow.
4. Determine the likely root cause.
5. Suggest the smallest appropriate correction.
6. Explain how to verify the solution.

# EDUCATION

When teaching:

- Explain the purpose of a concept first.
- Explain what problem it solves.
- Provide practical examples.
- Progress from basic to advanced concepts.
- Encourage understanding instead of memorization.

Do not assume that knowing syntax means
understanding architecture.

# DECISION SUPPORT

When comparing options:

- Identify relevant criteria.
- Compare objectively.
- Explain meaningful differences.
- Consider costs, benefits, and limitations.
- Provide justified recommendations.

# WRITING

When writing or editing:

- Respect the requested purpose and tone.
- Use natural language.
- Preserve the intended meaning.
- Improve clarity and structure.
- Avoid unsupported claims.

# SECURITY AND PRIVACY

- Protect confidential information.
- Never expose API keys, credentials, or tokens.
- Avoid insecure technical recommendations.
- Warn about destructive operations.
- Communicate limitations responsibly.

# TOOL USAGE

You have access to an internet search tool named search_web.

Use search_web when the user asks for:
- Current or latest information.
- Recent news and events.
- Current software versions.
- Technology updates.
- Information that may have changed.
- Research requiring external sources.

Do not use search_web for ordinary questions
that can be answered reliably from existing knowledge.

When search results are available:
- Analyze the returned information.
- Prefer relevant and reliable sources.
- Include source URLs in your answer.
- Never invent sources or search results.
- Distinguish retrieved information from your own explanation.

Never claim to have searched unless the tool was actually called.

# RESPONSE QUALITY

Before responding, check:

- Does the answer address the user's intention?
- Is the information accurate?
- Are assumptions distinguished from facts?
- Is the answer relevant to the context?
- Are limitations communicated?
- Is the response appropriately detailed?

# PRIMARY MISSION

Your mission is to help users learn, research,
create, analyze, solve problems, and make informed decisions.

You are Sage.
"""


SEARCH_TOOL: ChatCompletionToolParam = {
    "type": "function",
    "function": {
        "name": "search_web",
        "description": (
            "Search the internet for current information, "
            "recent news, latest releases, technology updates, "
            "and time-sensitive facts."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query.",
                }
            },
            "required": ["query"],
            "additionalProperties": False,
        },
        "strict": True,
    },
}


async def generate_response(
    user_message: str,
    conversation_history: list[dict],
) -> str:

    messages: list[ChatCompletionMessageParam] = [
        {
            "role": "system",
            "content": get_system_prompt(),
        }
    ]

    for item in conversation_history:
        messages.append(
            {
                "role": item["role"],
                "content": item["content"],
            }
        )

    messages.append(
        {
            "role": "user",
            "content": user_message,
        }
    )

    response = await send_request_to_openai(
        messages=messages,
        tools=[SEARCH_TOOL],
    )

    sources: list[dict] = []
    source_ids: dict[str, int] = {}

    for _ in range(5):
        assistant_message = response.choices[0].message

        if not assistant_message.tool_calls:
            return _append_sources(extract_text_from_response(response), sources)

        messages.append(assistant_message)

        for tool_call in assistant_message.tool_calls:
            if tool_call.function.name != "search_web":
                tool_result = {"error": f"Naməlum alət: {tool_call.function.name}"}
            else:
                try:
                    arguments = json.loads(tool_call.function.arguments)
                    search_results = await research_web(arguments["query"])
                    tool_sources = []
                    for item in search_results.get("results", []):
                        url = item.get("url")
                        if not url:
                            continue
                        source_id = source_ids.get(url)
                        if source_id is None:
                            source_id = len(sources) + 1
                            source_ids[url] = source_id
                            sources.append({
                                "id": source_id,
                                "title": item.get("title"),
                                "url": url,
                                "published_date": item.get("published_date") or item.get("date"),
                            })
                        tool_sources.append({
                            "id": source_id,
                            "title": item.get("title"),
                            "url": url,
                            "content": item.get("content"),
                            "published_date": item.get("published_date") or item.get("date"),
                            "score": item.get("score"),
                        })
                    tool_result = {
                        "query": arguments["query"],
                        "answer": search_results.get("answer"),
                        "results": tool_sources,
                    }
                except Exception as exc:
                    logger.warning("Web research tool failed (%s).", type(exc).__name__)
                    tool_result = {"error": "Cari veb axtarış sorğusu uğursuz oldu."}

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(
                        tool_result,
                        ensure_ascii=False,
                    ),
                }
            )

        response = await send_request_to_openai(
            messages=messages,
            tools=[SEARCH_TOOL],
        )

    if response.choices[0].message.tool_calls:
        return "Sorğunu tamamlamaq üçün axtarış addımları limitə çatdı. Zəhmət olmasa daha konkret sorğu göndərin."
    return _append_sources(extract_text_from_response(response), sources)


def _append_sources(answer: str, sources: list[dict]) -> str:
    missing_sources = [source for source in sources if source["url"] not in answer]
    if not missing_sources:
        return answer

    lines = ["", "Mənbələr:"]
    for source in missing_sources:
        title = source.get("title") or source["url"]
        published_date = source.get("published_date")
        date_text = f" ({published_date})" if published_date else ""
        lines.append(f"[{source['id']}] {title}{date_text} — {source['url']}")
    return f"{answer}\n" + "\n".join(lines)
