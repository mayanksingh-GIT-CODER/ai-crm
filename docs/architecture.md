# Architecture

The Streamlit dashboard and FastAPI service are thin delivery layers over `CRMService`. The service owns validation, stage transitions, forecasting, and explainable recommendation rules. `CRMStore` owns SQLite connections, foreign keys, and schema creation.

Recommendations remain deterministic and auditable: each suggestion maps to an observed condition such as a contact without an interaction, a proposal awaiting review, or a contact without an open task. This avoids presenting invented AI output as customer data.

SQLite keeps local setup simple. The service boundary allows a PostgreSQL store to replace it without changing the UI or API contracts.

