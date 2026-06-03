# Baron's Verdict 2.0

Telegram bot and FastAPI backend for football value betting analytics.

## Project structure

```text
app/
├── api/            # FastAPI admin API
├── analytics/      # Poisson model, team form and value-betting logic
├── bot/            # Aiogram Telegram bot
├── config/         # .env-driven settings
├── database/       # SQLAlchemy engine/session/base
├── models/         # SQLAlchemy ORM models
├── repositories/   # Data-access layer
├── scheduler/      # APScheduler jobs
├── services/       # Integrations and orchestration services
└── tests/          # Core service tests
```

## Quick start

1. Copy `.env.example` to `.env` and fill credentials.
2. Install dependencies: `pip install -e .[dev]`.
3. Run migrations: `alembic upgrade head`.
4. Start API: `uvicorn app.api.main:create_app --factory --reload`.
5. Start bot: `python -m app.bot.main`.
