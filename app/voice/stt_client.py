from pathlib import Path

from app.ai.client import client


async def transcribe_audio(audio_path: Path) -> str:
    with audio_path.open("rb") as audio_file:
        transcription = await client.audio.transcriptions.create(
            model="gpt-transcribe",
            file=audio_file,
            language="az",
            prompt=(
                "The audio contains natural spoken Azerbaijani. "
                "Transcribe the speech accurately and faithfully in standard written Azerbaijani. "
                "LANGUAGE AND ORTHOGRAPHY: "
                "Preserve Azerbaijani grammar, vocabulary, sentence structure, "
                "and correct Azerbaijani characters, including ə, ı, ö, ü, ğ, ş, and ç. "
                "Use standard Azerbaijani spelling and punctuation. "
                "TRANSCRIPTION ACCURACY: "
                "Capture every clearly audible word without omitting, replacing, "
                "or unnecessarily rewriting the speaker's words. "
                "Preserve the original meaning, wording, and sentence order. "
                "Do not summarize, paraphrase, translate, interpret, or improve the speech. "
                "NATURAL SPEECH: "
                "Handle conversational Azerbaijani, informal expressions, "
                "colloquial vocabulary, repetitions, and incomplete sentences naturally. "
                "Use appropriate punctuation and sentence boundaries. "
                "AMBIGUITY: "
                "Use the surrounding spoken context to distinguish similar-sounding words. "
                "Do not invent words or complete sentences that were not spoken. "
                "If a word is genuinely unclear, do not confidently replace it with an unsupported guess. "
                "NAMES AND TECHNICAL TERMS: "
                "Preserve personal names, company names, product names, "
                "programming terminology, English technical terms, and abbreviations "
                "as accurately as possible. "
                "OUTPUT FORMAT: "
                "Return only the transcribed text. "
                "Do not include explanations, introductions, labels, timestamps, "
                "language identification, or additional commentary."
            ),
        )

    return transcription.text.strip()
