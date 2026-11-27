import asyncio

from app.research.research_service import research_web


async def main():
    results = await research_web(
        "Latest OpenAI models in November 2026"
    )

    print("\nSEARCH RESULTS:\n")

    for result in results.get("results", []):
        print("TITLE:", result.get("title"))
        print("URL:", result.get("url"))
        print("CONTENT:", result.get("content"))
        print("-" * 50)


if __name__ == "__main__":
    asyncio.run(main())