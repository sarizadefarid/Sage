# Sage

Sage is an Azerbaijani-language Telegram assistant deployed on Vercel. It uses
PostgreSQL for chat history, Redis for Telegram FSM state and webhook deduplication,
OpenAI for chat and voice, and Tavily for optional web search.

## Deployment configuration

Configure `DATABASE_URL`, `OPENAI_API_KEY`, `BOT_TOKEN`, and `REDIS_URL` in the
Vercel project environment. Set `ENVIRONMENT=production` and a strong
`WEBHOOK_SECRET` that matches Telegram's webhook configuration. `TAVILY_API_KEY`
is optional; Sage can run without web search. Do not commit `.env` files.

Vercel's Linux runtime downloads the pinned Deno release on first YouTube use
and checks its SHA-256 digest against the release checksum file. Temporary audio
and media are stored under `/tmp` and removed after processing.

## Local development

Use Python 3.11 or newer. Copy `.env.example` to `.env`, supply development
credentials, and set `TEST_DATABASE_URL` to a separate database named
`sage_test_db` before running database-backed tests. Start the ASGI application
with `uvicorn app.api.main:app`. The application requires Redis for FSM state.

The `/chat` and `/chat/history` HTTP endpoints are intentionally not mounted:
the project has no API identity mechanism to enforce per-user authorization.
Use the Telegram bot interface instead.

## Database schema

Alembic migrations are in `alembic/versions`. Review migrations and run them
through the deployment workflow; the application does not migrate production
automatically.
