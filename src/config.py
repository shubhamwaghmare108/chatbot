import os
from dataclasses import dataclass

def _secret(name, default=""):
    value = os.getenv(name)
    if value is not None:
        return value
    # Streamlit Community Cloud secrets fallback.
    try:
        import streamlit as st
        return str(st.secrets.get(name, default))
    except Exception:
        return default

@dataclass(frozen=True)
class Settings:
    gemini_api_key: str = _secret("GEMINI_API_KEY")
    gemini_model: str = _secret("GEMINI_MODEL", "gemini-2.5-flash")
    database_url: str = _secret("DATABASE_URL", "sqlite:///./business_assistant.db")
    admin_password: str = _secret("ADMIN_PASSWORD")
    smtp_host: str = _secret("SMTP_HOST")
    smtp_port: int = int(_secret("SMTP_PORT", "587"))
    smtp_username: str = _secret("SMTP_USERNAME")
    smtp_password: str = _secret("SMTP_PASSWORD")
    notification_email: str = _secret("NOTIFICATION_EMAIL")
    sender_email: str = _secret("SENDER_EMAIL")

settings = Settings()
