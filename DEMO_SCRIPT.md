# 5–7 Minute Demo Script

**0:00–0:45 — Introduction**
"This is the Codenixia AI Business Automation Assistant. It combines an AI chatbot, lead capture, persistent storage, workflow automation and an admin dashboard."

**0:45–2:00 — AI assistant**
Open AI Assistant. Ask: "What is the difference between AI and automation?" Explain that Gemini generates answers when an API key is configured. Mention that the system prompt keeps answers relevant to business and learning enquiries.

**2:00–3:00 — Lead capture**
Open Get in Touch. Submit a clearly marked test lead with your own test details. Show validation for missing name or invalid email.

**3:00–4:30 — Admin dashboard**
Open Admin Dashboard, authenticate, show the new lead, KPI counts and activity log. Change the lead status to contacted.

**4:30–5:30 — Automation**
Explain the event flow: form submit → database insert → activity record → SMTP notification attempt → success/failure activity. If SMTP is configured, show the test notification in the recipient inbox.

**5:30–6:30 — Architecture and deployment**
Show architecture.mmd and README. Explain why SQLAlchemy separates database access from the UI and how environment variables keep secrets out of source code.

**Before recording:** configure Gemini, admin password and SMTP; restart the app; submit one test lead; verify the database and notification; remove personal test data if needed.
