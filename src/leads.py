from sqlalchemy import select
from src.database import SessionLocal, Lead, log_activity
from src.automation import notify_new_lead

def create_lead(name, email, phone="", organization="", interest="Other", message="", source="Website form"):
    with SessionLocal() as db:
        lead = Lead(name=name.strip(), email=email.strip().lower(), phone=phone.strip(),
                    organization=organization.strip(), interest=interest,
                    message=message.strip(), source=source)
        db.add(lead)
        db.commit()
        db.refresh(lead)
        lead_id = lead.id
        # Keep the object values for the notification after the session closes.
        snapshot = {"id":lead.id,"name":lead.name,"email":lead.email,"phone":lead.phone,
                    "organization":lead.organization,"interest":lead.interest,"message":lead.message}
    from types import SimpleNamespace
    notify_new_lead(SimpleNamespace(**snapshot))
    return lead_id

def update_lead_status(lead_id, status):
    allowed = {"new","contacted","qualified","converted","closed"}
    if status not in allowed:
        raise ValueError("Invalid lead status")
    with SessionLocal() as db:
        lead = db.get(Lead, lead_id)
        if not lead:
            raise ValueError("Lead not found")
        old = lead.status
        lead.status = status
        db.commit()
    log_activity("Lead status changed", f"Lead #{lead_id}: {old} → {status}")
