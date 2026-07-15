from __future__ import annotations

from collections import Counter
from datetime import date

from .store import CRMStore

STAGES = ("Lead", "Qualified", "Proposal", "Won", "Lost")
STAGE_WEIGHTS = {"Lead": 0.1, "Qualified": 0.35, "Proposal": 0.65, "Won": 1.0, "Lost": 0.0}


class CRMService:
    def __init__(self, store: CRMStore) -> None:
        self.store = store

    def add_contact(self, name: str, company: str, email: str, value: float = 0) -> dict:
        name, company, email = name.strip(), company.strip(), email.strip().lower()
        if not name or not company or "@" not in email:
            raise ValueError("Name, company, and a valid email are required")
        if value < 0:
            raise ValueError("Deal value cannot be negative")
        with self.store.connect() as db:
            cursor = db.execute(
                "INSERT INTO contacts(name, company, email, value) VALUES (?, ?, ?, ?)",
                (name, company, email, value),
            )
            contact_id = cursor.lastrowid
        return self.get_contact(contact_id)

    def get_contact(self, contact_id: int) -> dict:
        with self.store.connect() as db:
            row = db.execute("SELECT * FROM contacts WHERE id = ?", (contact_id,)).fetchone()
        if row is None:
            raise LookupError("Contact not found")
        return dict(row)

    def list_contacts(self, query: str = "") -> list[dict]:
        with self.store.connect() as db:
            if query.strip():
                term = f"%{query.strip()}%"
                rows = db.execute(
                    "SELECT * FROM contacts WHERE name LIKE ? OR company LIKE ? "
                    "OR email LIKE ? ORDER BY id DESC",
                    (term, term, term),
                ).fetchall()
            else:
                rows = db.execute("SELECT * FROM contacts ORDER BY id DESC").fetchall()
        return [dict(row) for row in rows]

    def move_stage(self, contact_id: int, stage: str) -> dict:
        if stage not in STAGES:
            raise ValueError(f"Stage must be one of: {', '.join(STAGES)}")
        with self.store.connect() as db:
            cursor = db.execute("UPDATE contacts SET stage = ? WHERE id = ?", (stage, contact_id))
            if cursor.rowcount == 0:
                raise LookupError("Contact not found")
        return self.get_contact(contact_id)

    def log_interaction(self, contact_id: int, kind: str, note: str) -> dict:
        self.get_contact(contact_id)
        if not kind.strip() or not note.strip():
            raise ValueError("Interaction kind and note are required")
        with self.store.connect() as db:
            cursor = db.execute(
                "INSERT INTO interactions(contact_id, kind, note) VALUES (?, ?, ?)",
                (contact_id, kind.strip(), note.strip()),
            )
            row = db.execute("SELECT * FROM interactions WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return dict(row)

    def add_task(self, contact_id: int, title: str, due_date: str) -> dict:
        self.get_contact(contact_id)
        if not title.strip():
            raise ValueError("Task title is required")
        date.fromisoformat(due_date)
        with self.store.connect() as db:
            cursor = db.execute(
                "INSERT INTO tasks(contact_id, title, due_date) VALUES (?, ?, ?)",
                (contact_id, title.strip(), due_date),
            )
            row = db.execute("SELECT * FROM tasks WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return dict(row)

    def dashboard(self) -> dict:
        contacts = self.list_contacts()
        stages = Counter(contact["stage"] for contact in contacts)
        pipeline = sum(contact["value"] for contact in contacts if contact["stage"] not in {"Won", "Lost"})
        forecast = sum(contact["value"] * STAGE_WEIGHTS[contact["stage"]] for contact in contacts)
        with self.store.connect() as db:
            open_tasks = db.execute("SELECT COUNT(*) FROM tasks WHERE completed = 0").fetchone()[0]
        return {
            "contacts": len(contacts),
            "pipeline_value": round(pipeline, 2),
            "weighted_forecast": round(forecast, 2),
            "open_tasks": open_tasks,
            "stages": dict(stages),
        }

    def recommendations(self) -> list[str]:
        contacts = self.list_contacts()
        if not contacts:
            return ["Add your first lead to start building the pipeline."]
        suggestions = []
        with self.store.connect() as db:
            touched = {row[0] for row in db.execute("SELECT DISTINCT contact_id FROM interactions")}
            task_contacts = {
                row[0]
                for row in db.execute("SELECT DISTINCT contact_id FROM tasks WHERE completed = 0")
            }
        untouched = [contact for contact in contacts if contact["id"] not in touched]
        if untouched:
            suggestions.append(f"Follow up with {untouched[0]['name']}; no interaction is logged yet.")
        proposals = [contact for contact in contacts if contact["stage"] == "Proposal"]
        if proposals:
            suggestions.append(f"Review the proposal for {proposals[0]['company']} and agree on a next step.")
        without_task = [contact for contact in contacts if contact["id"] not in task_contacts]
        if without_task:
            suggestions.append(f"Schedule a next action for {without_task[0]['name']}.")
        return suggestions[:3] or ["Pipeline hygiene looks good. Focus on moving qualified leads forward."]
