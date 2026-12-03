# Codenixia AI Business Automation Assistant

A modular Streamlit application built for the Codenixia Round-1 AI / LLM / Automation assessment.

## Features

1. **AI assistant** — Gemini-powered question answering with a business-oriented system prompt. A clearly labeled demo response is used when no API key is configured.
2. **Lead capture** — validated form for name, email, phone, organization, interest and message.
3. **Data storage** — SQLAlchemy models backed by SQLite by default.
4. **Automation** — on lead creation, the app records an activity and sends an SMTP email notification when SMTP credentials are configured. Failures are logged.
5. **Admin dashboard** — password-protected lead table, status updates, KPI counts and recent activity.
6. **Deployment** — Streamlit Community Cloud compatible entry point.

## Architecture

```mermaid
flowchart TD
    U[Website visitor] --> UI[Streamlit UI]
    UI --> CHAT[AI Assistant]
    UI --> FORM[Lead Capture Form]
    CHAT --> LLM[Gemini API]
    FORM --> SERVICE[Lead Service]
    SERVICE --> DB[(SQLite / SQLAlchemy)]
    SERVICE --> AUTO[Automation Service]
    AUTO --> SMTP[SMTP Email Notification]
    AUTO --> ACT[(Activity Log)]
    ADMIN[Admin Dashboard] --> DB
    ADMIN --> ACT
```

## Run locally

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux
```

Edit `.env` and set:
- `GEMINI_API_KEY` to enable live Gemini responses.
- `ADMIN_PASSWORD` to protect the dashboard.
- SMTP values to enable email notifications. For Gmail, use an App Password, not your normal account password.

Start the app:

```bash
streamlit run app.py
```

Open the local URL shown in the terminal (usually `http://localhost:8501`).

## Deployment on Streamlit Community Cloud

1. Push this project to a GitHub repository.
2. Create a new app in Streamlit Community Cloud and select `app.py`.
3. In the app's **Secrets** settings, add the environment values from `.env.example` using TOML format, for example:

```toml
GEMINI_API_KEY = "your-key"
GEMINI_MODEL = "gemini-2.5-flash"
ADMIN_PASSWORD = "a-long-random-password"
DATABASE_URL = "sqlite:///./business_assistant.db"
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = "587"
SMTP_USERNAME = "sender@gmail.com"
SMTP_PASSWORD = "gmail-app-password"
SENDER_EMAIL = "sender@gmail.com"
NOTIFICATION_EMAIL = "team@example.com"
```

4. Deploy and test the public URL.

**Persistence note:** Streamlit Community Cloud's local filesystem should not be treated as durable storage across app restarts/redeployments. For a production deployment, use a managed database such as PostgreSQL and set `DATABASE_URL` accordingly. The app uses SQLAlchemy, so a PostgreSQL SQLAlchemy URL can be supplied with the appropriate driver installed.

## Admin dashboard

Set `ADMIN_PASSWORD` before deployment. Open **Admin Dashboard** and enter that password in the sidebar. Never commit `.env` or secrets to GitHub.

## Automation workflow

`Get in Touch` form submission → validate fields → create lead row → record activity → attempt SMTP notification → record success/failure. If SMTP is not configured, the lead is still saved and the workflow execution is recorded.

## Tests

```bash
pytest -q
```

## Suggested 5–7 minute demo

1. (0:00–0:45) Introduce the problem and the app.
2. (0:45–2:00) Ask the AI assistant a question about AI or automation.
3. (2:00–3:00) Submit a sample lead using the Get in Touch form.
4. (3:00–4:30) Open Admin Dashboard and show the lead and activity log.
5. (4:30–5:30) Change lead status and explain the automation/email configuration.
6. (5:30–6:30) Explain architecture, database and deployment.

## Project structure

```text
codenixia_ai_business_assistant/
├── app.py
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── database.py
│   ├── leads.py
│   ├── automation.py
│   └── chatbot.py
├── tests/
│   └── test_leads.py
├── .env.example
├── .gitignore
├── requirements.txt
├── architecture.mmd
└── README.md
```

## Scope and production hardening

This is an assessment-ready starter implementation, not a hardened production CRM. Before handling real customer data, add role-based authentication, CSRF/rate limiting where relevant, consent and privacy notices, retention policies, robust email retry/queueing, database migrations, and managed persistent storage. Do not expose the admin password or API keys in client-side code.
