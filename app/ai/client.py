from openai import AsyncOpenAI
from openai.types.chat import (
    ChatCompletion,
    ChatCompletionMessageParam,
    ChatCompletionToolParam,
)

from app.core.config import settings


client = AsyncOpenAI(
    api_key=settings.OPENAI_API_KEY,
    timeout=60.0,
    max_retries=2,
)


async def send_request_to_openai(
    messages: list[ChatCompletionMessageParam],
    tools: list[ChatCompletionToolParam] | None = None,
) -> ChatCompletion:

    if tools:
        response = await client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=messages,
            temperature=0.7,
            tools=tools,
            tool_choice="auto",
        )
    else:
        response = await client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=messages,
            temperature=0.7,
        )

    return response


def extract_text_from_response(response: ChatCompletion) -> str:
    content = response.choices[0].message.content

    if not content or not content.strip():
        raise ValueError("OpenAI returned an empty response.")

    return content.strip()


async def transcribe_audio(audio_path: str) -> str:
    with open(audio_path, "rb") as audio_file:
        transcription = await client.audio.transcriptions.create(
            model="gpt-4o-mini-transcribe",
            file=audio_file,
        )

    text = transcription.text.strip()

    if not text:
        raise ValueError("Audio transcription returned empty text.")

    return text
