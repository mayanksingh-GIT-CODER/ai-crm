from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .service import CRMService
from .store import CRMStore


class ContactIn(BaseModel):
    name: str
    company: str
    email: str
    value: float = Field(default=0, ge=0)


class StageIn(BaseModel):
    stage: str


class InteractionIn(BaseModel):
    kind: str
    note: str


def create_app(service: CRMService | None = None) -> FastAPI:
    crm = service or CRMService(CRMStore(os.getenv("CRM_DB_PATH", "data/crm.db")))
    app = FastAPI(title="AI CRM API", version="1.0.0")

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.get("/contacts")
    def contacts(q: str = "") -> list[dict]:
        return crm.list_contacts(q)

    @app.post("/contacts", status_code=201)
    def create_contact(payload: ContactIn) -> dict:
        try:
            return crm.add_contact(payload.name, payload.company, payload.email, payload.value)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error

    @app.patch("/contacts/{contact_id}/stage")
    def move_contact(contact_id: int, payload: StageIn) -> dict:
        try:
            return crm.move_stage(contact_id, payload.stage)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        except LookupError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error

    @app.post("/contacts/{contact_id}/interactions", status_code=201)
    def create_interaction(contact_id: int, payload: InteractionIn) -> dict:
        try:
            return crm.log_interaction(contact_id, payload.kind, payload.note)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        except LookupError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error

    @app.get("/analytics")
    def analytics() -> dict:
        return crm.dashboard()

    @app.get("/recommendations")
    def recommendations() -> dict:
        return {"recommendations": crm.recommendations()}

    return app


app = create_app()

