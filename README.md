# AI CRM

[![CI](https://github.com/mayanksingh-GIT-CODER/ai-crm/actions/workflows/ci.yml/badge.svg)](https://github.com/mayanksingh-GIT-CODER/ai-crm/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)

A focused customer-relationship workspace that combines contacts, deal stages, interactions, follow-up tasks, weighted forecasting, and explainable next-action suggestions.

![AI CRM dashboard](assets/dashboard.png)

## Features

- Searchable contact and company directory
- Five-stage opportunity pipeline
- Interaction history and dated follow-up tasks
- Pipeline value and probability-weighted forecast
- Explainable recommendations based on missing touches, proposals, and next actions
- FastAPI REST endpoints and Streamlit dashboard
- SQLite persistence, tests, Docker, architecture docs, and CI

## Architecture

![Architecture](assets/architecture.svg)

See [docs/architecture.md](docs/architecture.md) and [docs/api.md](docs/api.md).

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Run the API separately:

```bash
uvicorn api:app --reload
```

## Project structure

```text
src/ai_crm/      Core services, storage, API, and dashboard
tests/           Service and API tests
docs/            Architecture and API reference
assets/          Architecture and dashboard visuals
data/            Local database location (ignored)
```

## API

The REST API supports contacts, stage changes, interactions, analytics, and recommendations. Open `/docs` while the API is running for interactive OpenAPI documentation.

## Roadmap

- Authentication and multi-tenant workspaces
- Calendar synchronization
- Email ingestion and sentiment signals
- PostgreSQL production adapter

## License

MIT © Mayank Singh
