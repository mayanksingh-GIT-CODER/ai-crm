from __future__ import annotations

import os

import streamlit as st

from .service import STAGES, CRMService
from .store import CRMStore


def service() -> CRMService:
    return CRMService(CRMStore(os.getenv("CRM_DB_PATH", "data/crm.db")))


def seed_demo(crm: CRMService) -> None:
    if crm.list_contacts():
        return
    maya = crm.add_contact("Maya Chen", "Northstar Labs", "maya@northstar.example", 24000)
    omar = crm.add_contact("Omar Khan", "Atlas Systems", "omar@atlas.example", 15000)
    crm.move_stage(maya["id"], "Proposal")
    crm.move_stage(omar["id"], "Qualified")
    crm.log_interaction(maya["id"], "Discovery", "Needs an automation pilot before Q4.")


def main() -> None:
    st.set_page_config(page_title="AI CRM", page_icon="◆", layout="wide")
    crm = service()
    seed_demo(crm)
    st.title("AI CRM")
    st.caption("A focused sales workspace with pipeline analytics and explainable next-action suggestions.")

    summary = crm.dashboard()
    columns = st.columns(4)
    columns[0].metric("Contacts", summary["contacts"])
    columns[1].metric("Open pipeline", f"${summary['pipeline_value']:,.0f}")
    columns[2].metric("Weighted forecast", f"${summary['weighted_forecast']:,.0f}")
    columns[3].metric("Open tasks", summary["open_tasks"])

    st.subheader("AI next actions")
    for suggestion in crm.recommendations():
        st.info(suggestion)

    pipeline, contacts = st.tabs(["Pipeline", "Contacts"])
    with pipeline:
        stage_columns = st.columns(len(STAGES))
        all_contacts = crm.list_contacts()
        for column, stage in zip(stage_columns, STAGES, strict=True):
            with column:
                st.markdown(f"#### {stage}")
                matches = [contact for contact in all_contacts if contact["stage"] == stage]
                if not matches:
                    st.caption("No records")
                for contact in matches:
                    with st.container(border=True):
                        st.markdown(f"**{contact['company']}**")
                        st.caption(contact["name"])
                        st.write(f"${contact['value']:,.0f}")
    with contacts:
        query = st.text_input("Search contacts", placeholder="Name, company, or email")
        st.dataframe(crm.list_contacts(query), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()

