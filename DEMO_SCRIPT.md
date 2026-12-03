# 5–7 Minute Product Demo Script

This script follows the features currently implemented in the repository. Use clearly identified test data; do not demonstrate with real customer information.

## Before the demo

- Deploy the latest `main` branch and open the live app: https://chatbot-gemini123.streamlit.app/
- Configure `GEMINI_API_KEY` if you want to demonstrate live Gemini answers. Without it, the app intentionally runs in demo mode.
- Configure a strong `ADMIN_PASSWORD`.
- Configure all SMTP settings if you want to demonstrate email notification. SMTP is optional.
- Submit a test lead in advance only if you need an existing record for dashboard search/status updates.
- Confirm the database is suitable for the demo environment. The default SQLite file on hosted Streamlit should not be treated as durable storage.
- Avoid showing API keys, passwords, or other secrets on screen.

## Walkthrough

### 0:00–0:40 — Introduce the application
"This is the Codenixia AI Business Automation Assistant. It combines a Gemini-powered business Q&A experience, a lead enquiry form, SQLAlchemy-backed lead storage, optional email notification, and an admin dashboard."

### 0:40–1:50 — AI Assistant
- Open **AI Assistant**.
- Ask: "What can your team help me learn about AI and automation?"
- If Gemini is configured, explain that Gemini generates the answer using the business-oriented instructions.
- Ask about a callback or consultation and show the **Get in Touch** link in the response. Click it to open the enquiry page.
- If Gemini is not configured, explain that the app displays a demo-mode response rather than a live model answer.

### 1:50–2:50 — Get in Touch
- Show the form fields: name, email, phone, organization, interest, and message.
- Demonstrate a validation message if time permits.
- Submit a clearly marked test enquiry.
- Point out the generated lead reference ID.

### 2:50–4:35 — Admin Dashboard
- Open **Admin Dashboard** and enter the configured admin password in the sidebar.
- Show the KPI cards: total leads, today's leads, new, contacted, and converted.
- Change the timestamp display timezone and explain that the current-day count follows that timezone.
- Show the date, interest, and status filters, plus table pagination.
- In **Update lead status**, search by lead ID, name, email, or phone; select the matching lead and change its status.
- Show the recent activity log.

### 4:35–5:30 — Lead notification automation
- Explain that lead creation is saved first, then the app records activity and attempts an SMTP email notification.
- If SMTP is configured, show the test notification in the configured inbox.
- If SMTP is not configured or delivery fails, explain that the lead remains stored and the activity log records that email was skipped or failed.

### 5:30–6:30 — Architecture and current scope
- Show [architecture.mmd](architecture.mmd).
- Explain the separation between Streamlit UI, chatbot, lead service, automation service, and SQLAlchemy persistence.
- Mention the current limitations: shared admin password, synchronous email, limited tests, and the need for persistent managed storage in production.

## Suggested closing

"The current application demonstrates the core assessment workflow end to end. The next engineering steps for production use would be proper user authentication and roles, persistent managed database hosting, email retries/queueing, privacy controls, and broader automated tests."
