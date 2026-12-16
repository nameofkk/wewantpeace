<p align="center">
  <img src="docs/images/logo-mark.png" alt="WeWantPeace" width="80" />
</p>

<h1 align="center">WeWantPeace</h1>

<p align="center">
  <strong>Real-time conflict & crisis monitoring</strong><br/>
  See what changed in the world today, which countries are heating up, and how many independent sources back each story.
</p>

<p align="center">
  <a href="https://www.wewantpeace.live">Live Demo</a> &middot;
  <a href="./METHODOLOGY.md">Methodology</a> &middot;
  <a href="./DATA_DICTIONARY.md">Data Dictionary</a> &middot;
  <a href="./README.ko.md">한국어</a>
</p>

---

## Screenshots

> Screenshots show the previous design. The site is being moved to a new design, so some screens will look different.

### Desktop — Today's Issues

![Home](docs/images/01-home-desktop.png)

Real-time issue feed with **RISING NOW** cards, severity/speed/spread indicators, and live update status.

### Issue Detail — Event Timeline

![Issue Detail](docs/images/02-issue-detail.png)

Deep dive into each issue cluster: severity level, confidence, event count, source verification badges, and a chronological event timeline with links to the original sources.

### Tension Index — Country Ranking

![Tension Index](docs/images/03-tension-desktop.png)

Countries ranked by current tension, with what is driving it (Events, Acceleration, Spillover), the 30-day change, and the top causes behind it.

### Country Issues — Israel

![Country Issues](docs/images/04-country-issues.png)

Per-country view with tension trend chart (7-day history), severity-coded issue cards, and live event counts.

### Mobile Views

<p align="center">
  <img src="docs/images/05-mobile-home.png" alt="Mobile Home" width="280" />
  &nbsp;&nbsp;
  <img src="docs/images/06-mobile-tension.png" alt="Mobile Tension" width="280" />
</p>

Fully responsive PWA — works on any device, installable as a native app on Android and iOS.

---

## Key Features

- **Real-time Issue Tracking** — Collects from RSS feeds, Telegram channels, and public data APIs (USGS, GDELT, UCDP, ReliefWeb and more) every 5 minutes
- **AI Classification** — Automatic topic, severity, and country detection with LLMs (Groq → Gemini → OpenAI fallback chain)
- **Source Counts & Verification** — Each issue shows how many independent sources reported it and whether it is verified
- **Tension Index** — Countries ranked by tension, with daily trend tracking and acceleration detection
- **Real-time Alerts** — Rapidly escalating events trigger push alerts, with daily caps and digest grouping
- **Interactive Conflict Map** — MapLibre GL-based visualization with cluster markers and pulse animations
- **Push Notifications** — FCM-based alerts filtered by your countries, topics, and severity thresholds
- **Community** — Discussion board for analysis, questions, and debate
- **Bilingual** — Korean and English
- **Admin Dashboard** — Control panel for events, clusters, sources, users, and pipeline health

> Internal scores (KScore, the 0–100 tension score) are used to rank and filter, not shown as the headline number. The product leads with rankings, changes, and source counts.

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌──────────────┐
│  RSS Feeds  │     │  Telegram   │     │  USGS / APIs │
│             │     │  Channels   │     │              │
└──────┬──────┘     └──────┬──────┘     └──────┬───────┘
       │                   │                    │
       └───────────┬───────┘────────────────────┘
                   ▼
         ┌─────────────────┐
         │   Celery Worker  │  ← collect queue (5-min cycle)
         │                  │
         │  normalize →     │
         │  deduplicate →   │
         │  cluster →       │
         │  spike alerts →  │
         │  tension calc →  │
         │  trending →      │
         │  push alerts     │
         └────────┬─────────┘
                  │
         ┌────────▼─────────┐
         │   PostgreSQL      │  (Railway)
         │   + Redis         │
         └────────┬─────────┘
                  │
         ┌────────▼─────────┐     ┌──────────────────┐
         │  FastAPI Backend  │────▶│  Next.js Frontend │
         │  (REST API)       │     │  (PWA)            │
         └──────────────────┘     └──────────────────┘
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | Next.js 14, React 18, Tailwind CSS, MapLibre GL, Zustand, TanStack Query, Firebase Auth |
| **Backend** | FastAPI, SQLAlchemy 2.0 (async), Celery, Redis |
| **Database** | PostgreSQL (Railway; TimescaleDB image for local dev) |
| **Worker** | Celery Beat + Worker (separate collect/process queues) |
| **Collection** | RSS/feedparser, Telegram (Telethon), public data APIs (USGS, GDELT, UCDP, ReliefWeb …) |
| **AI** | Groq → Gemini → OpenAI fallback (classification, titles, translation) |
| **Mobile** | Expo React Native (Google Play), legacy Android TWA |
| **Deployment** | Railway.app, GitHub Actions CI/CD |

## Data Pipeline

```
RSS/Telegram Collection → Normalization (topic/severity/geo) → Deduplication → Clustering
    → Spike Alerts → Trending Calculation → Tension Index → Push Notifications
```

| Item | Value |
|------|-------|
| Refresh Interval | Every 5 minutes (collection) |
| Sources | Managed in the `sources` table (admin dashboard shows the live count) |

## Project Structure

```
wewantpeace/
├── backend/
│   ├── app/
│   │   ├── routers/        # API endpoints (issues, tension, trending, community, auth, admin)
│   │   ├── models/         # SQLAlchemy models
│   │   ├── services/       # Payments (Google Play / Apple StoreKit / DodoPayments) and more
│   │   └── core/           # config, database, auth, redis, firebase
│   ├── alembic/            # DB migrations
│   └── tests/              # pytest tests
├── worker/
│   ├── collector/          # RSS, Telegram & public-data collectors
│   ├── processor/          # normalizer, clusterer, deduplicator, alert engine, tension calculator
│   └── push/               # FCM push notification service
├── frontend/
│   ├── app/(main)/         # User pages (home, map, tension, community, settings)
│   ├── app/admin/          # Admin dashboard
│   ├── components/         # Shared UI components
│   └── lib/                # api, auth, i18n, store, fcm
├── scripts/                # Maintenance scripts (reprocess, seed, retitle)
├── infra/                  # Docker configs (backend, frontend, worker)
└── .github/workflows/      # CI tests + Railway deployment
```

## Quick Start

```bash
# 1. Environment variables
cp .env.example .env
# Set DATABASE_URL, REDIS_URL, TELEGRAM_BOT_TOKEN, SECRET_KEY, etc.

# 2. Start infrastructure with Docker
cd infra && docker-compose up -d

# 3. Run DB migrations
DATABASE_URL=postgresql+asyncpg://wwp:wwplocal@localhost/wewantpeace \
  python -m alembic -c backend/alembic.ini upgrade head

# 4. Start frontend
cd frontend && npm install && npm run dev

# 5. Start worker (separate terminal)
celery -A worker.celery_app worker --beat --loglevel=info -Q collect,process -c 2
```

## API

- **Swagger UI**: http://localhost:8000/docs (when `DEBUG=true`)
- **Health check**: `GET /health` (readiness, checks DB) · `GET /livez` (liveness only)
- **Public API**: `GET /api/v1/issues`, `GET /api/v1/tension` — [API Docs](https://www.wewantpeace.live/api-docs)

## Testing

```bash
bash scripts/run_tests.sh           # Full suite
bash scripts/run_tests.sh -u        # Unit tests only
bash scripts/run_tests.sh -c        # With coverage report
```

## Deployment

- **Railway.app**: backend, worker, frontend, plus Postgres and Redis in the same project
- **CI/CD**: Push to `main` → GitHub Actions (`deploy.yml`) → Railway API deployment
- **Database**: Railway PostgreSQL (private network only)
- **Domains**: `www.wewantpeace.live` (frontend) · backend at `backend-production-3af7.up.railway.app`

## Methodology

Our algorithms are fully documented in [METHODOLOGY.md](./METHODOLOGY.md), covering:
- KScore calculation (Speed, Severity, Spread composite), used internally for ranking and filtering
- Tension Index formula (Events, Acceleration, Spillover), used to rank countries
- Alert thresholds and alerting logic
- Data quality scoring and source grading

## Contributing

We welcome contributions! Please see our data dictionary and methodology docs for context on how the system works.

## License

Proprietary — All rights reserved. No use, copying, modification, or distribution without prior written permission. See [LICENSE](./LICENSE).

Copyright (c) 2026 WeWantPeace
