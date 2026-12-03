# Codenixia AI Business Automation Assistant

A Streamlit web application demonstrating an AI business assistant, lead capture, SQLAlchemy-backed storage, optional email notification, and a password-gated lead dashboard.

**Live app:** https://chatbot-gemini123.streamlit.app/  
**Repository:** https://github.com/shubhamwaghmare108/chatbot

> This README describes the implementation currently in this repository. It is an assessment/demo application, not a production-ready CRM.

## Current features

### AI Assistant
- Uses Google's Gemini API through the `google-genai` SDK when `GEMINI_API_KEY` is configured.
- Uses `GEMINI_MODEL` from configuration; the default is `gemini-2.5-flash`.
- Provides a demo-mode response when no Gemini key is configured.
- Guides users with callback, demo, consultation, or enrollment intent to the **Get in Touch** page using an in-app link.
- Keeps a short recent conversation history in Streamlit session state. Conversation history is not persisted to the database.

### Get in Touch / lead capture
- Captures name, email, phone, organization, interest, and message.
- Performs required-name, email-pattern, and 10-digit phone validation in the UI.
- Saves leads with a default `new` status and a `Website form` source.
- A successful submission displays the generated lead reference ID.

### Storage and automation
- Uses SQLAlchemy models for `leads` and `activities`.
- Uses SQLite by default (`sqlite:///./business_assistant.db`); `DATABASE_URL` can point to another SQLAlchemy-supported database when its driver is installed.
- Stores lead creation timestamps in UTC.
- On lead creation, records workflow activity and attempts an SMTP email notification if all required SMTP settings are present.
- If SMTP is not configured or sending fails, the lead remains saved and the workflow outcome is recorded in the activity log.

### Admin Dashboard
- Uses a shared `ADMIN_PASSWORD` gate entered in the sidebar. This is basic access protection, not role-based authentication.
- Displays total, today's, new, contacted, and converted lead metrics. Today's count follows the selected display timezone.
- Converts timestamps for display using India (IST), US Eastern, Central, Mountain, Pacific, or UTC.
- Filters the lead table by creation date, interest, and status; supports page sizes of 10, 25, 50, and 100.
- Searches leads for status updates by lead ID, name, email, or phone.
- Supports status values: `new`, `contacted`, `qualified`, `converted`, and `closed`.
- Shows the 30 most recent activity records.

## Technology

- Python
- Streamlit
- Google Gen AI SDK (Gemini)
- SQLAlchemy
- SQLite by default
- pandas (dashboard date/time handling)
- python-dotenv
- SMTP via Python standard library
- pytest (limited current test coverage)

## Project structure

```text
.
├── app.py
├── src/
│   ├── __init__.py
│   ├── chatbot.py
│   ├── config.py
│   ├── database.py
│   ├── leads.py
│   └── automation.py
├── tests/
│   └── test_leads.py
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
├── .env.example
├── .gitignore
├── requirements.txt
├── architecture.mmd
├── DEMO_SCRIPT.md
└── README.md
```

## Run locally

Python 3.10+ is recommended.

### 1. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and edit the values. The local app loads `.env` through `python-dotenv`.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

macOS/Linux:

```bash
cp .env.example .env
```

At minimum, set a strong `ADMIN_PASSWORD`. Add `GEMINI_API_KEY` to enable live Gemini answers. SMTP settings are optional.

### 4. Start the app

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501).

## Configuration reference

| Variable | Required? | Purpose / default |
|---|---|---|
| `GEMINI_API_KEY` | Optional | Enables live Gemini responses; without it, demo mode is used |
| `GEMINI_MODEL` | Optional | Gemini model name; defaults to `gemini-2.5-flash` |
| `ADMIN_PASSWORD` | Strongly recommended | Shared password gate for Admin Dashboard |
| `DATABASE_URL` | Optional | Defaults to `sqlite:///./business_assistant.db` |
| `SMTP_HOST` | Optional | SMTP server host |
| `SMTP_PORT` | Optional | Defaults to `587` |
| `SMTP_USERNAME` | Optional | SMTP login username |
| `SMTP_PASSWORD` | Optional | SMTP password or provider app password |
| `SENDER_EMAIL` | Optional | Sender address used by SMTP |
| `NOTIFICATION_EMAIL` | Optional | Recipient for new-lead notifications |

For Gmail SMTP, use a Google App Password where applicable, not your normal Google account password.

## Deploy on Streamlit Community Cloud

1. Push the repository to GitHub.
2. Create a Streamlit Community Cloud app connected to this repository and select `app.py` as the entry point.
3. Open the app's **Settings → Secrets** and copy the TOML-style values from `.streamlit/secrets.toml.example`, replacing all placeholders with real values.
4. Deploy and verify the app using test data.

Do not commit `.env`, `.streamlit/secrets.toml`, API keys, SMTP credentials, or real passwords.

### Database persistence warning

The default SQLite database is a local file. A Streamlit Community Cloud local filesystem should not be assumed to provide durable storage across restarts, rebuilds, or redeployments. For persistent hosted data, configure a managed database and a compatible SQLAlchemy driver. For PostgreSQL with psycopg 3, install `psycopg[binary]` and set a URL such as `postgresql+psycopg://USER:PASSWORD@HOST:5432/DBNAME`. The current `requirements.txt` intentionally does not install a PostgreSQL driver by default.

## Lead workflow

```text
Visitor submits Get in Touch form
        |
        v
UI validates the required fields
        |
        v
SQLAlchemy inserts the lead (default status: new)
        |
        v
Automation records activity and attempts SMTP notification
        |
        v
Admin reviews lead, searches it, and updates its status
```

Email delivery is optional and best-effort. A notification failure does not roll back the lead record.

## Tests

Run the currently included test suite with:

```bash
pytest -q
```

The repository currently contains a focused lead creation/status-update test. It does not yet provide comprehensive tests for Streamlit UI behavior, Gemini integration, SMTP delivery, dashboard filters, or deployment.

## Demo walkthrough

See [DEMO_SCRIPT.md](DEMO_SCRIPT.md) for a 5–7 minute walkthrough. The architecture source is [architecture.mmd](architecture.mmd).

## Known limitations and next steps

- Admin access is a single shared password; there are no user accounts, roles, or per-user permissions.
- There is no pagination/search API at the database layer; dashboard filtering and lead search operate on the lead records loaded by the app.
- SQLite is the default and is not suitable as assumed persistent storage on ephemeral hosting.
- Email sending is synchronous; there is no background queue, retry policy, or delivery-status integration.
- Chat history is held in session state only and is not stored as a customer conversation.
- There is no consent management, data export/deletion workflow, audit-grade security model, or formal retention policy.
- Current automated test coverage is small.

Before using this with real customer data, add robust authentication and authorization, privacy/consent notices, retention and deletion controls, database migrations, persistent managed storage, email queue/retries, input hardening, and broader automated tests.
