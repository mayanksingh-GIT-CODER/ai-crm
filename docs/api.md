# API reference

- `GET /health` — service status
- `GET /contacts?q=` — list or search contacts
- `POST /contacts` — create a contact and opportunity
- `PATCH /contacts/{id}/stage` — move an opportunity
- `POST /contacts/{id}/interactions` — record a customer touch
- `GET /analytics` — pipeline totals and weighted forecast
- `GET /recommendations` — explainable next actions

FastAPI publishes the full OpenAPI schema at `/openapi.json` and interactive documentation at `/docs`.

