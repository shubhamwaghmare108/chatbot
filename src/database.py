from datetime import datetime, timezone
from sqlalchemy import create_engine, String, Integer, DateTime, Text, select, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from src.config import settings

connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

class Lead(Base):
    __tablename__ = "leads"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    phone: Mapped[str] = mapped_column(String(40), default="")
    organization: Mapped[str] = mapped_column(String(160), default="")
    interest: Mapped[str] = mapped_column(String(100), default="Other")
    message: Mapped[str] = mapped_column(Text, default="")
    source: Mapped[str] = mapped_column(String(80), default="Website form")
    status: Mapped[str] = mapped_column(String(30), default="new")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

class Activity(Base):
    __tablename__ = "activities"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event: Mapped[str] = mapped_column(String(120), nullable=False)
    details: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

def format_utc_timestamp(value):
    """Format database timestamps as UTC, including the timezone label.

    SQLite may return timezone-aware DateTime values as naive datetimes.
    The application writes UTC values, so naive values from this database
    are interpreted as UTC rather than converted from the server timezone.
    """
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    else:
        value = value.astimezone(timezone.utc)
    return value.strftime("%Y-%m-%d %H:%M:%S UTC")


def init_db():
    Base.metadata.create_all(engine)

def log_activity(event, details=""):
    with SessionLocal() as db:
        db.add(Activity(event=event, details=details))
        db.commit()

def list_leads():
    with SessionLocal() as db:
        rows = db.scalars(select(Lead).order_by(Lead.created_at.desc())).all()
        return [{"id":x.id,"name":x.name,"email":x.email,"phone":x.phone,
                 "organization":x.organization,"interest":x.interest,"message":x.message,
                 "source":x.source,"status":x.status,"created_at":format_utc_timestamp(x.created_at)}
                for x in rows]

def list_activities(limit=30):
    with SessionLocal() as db:
        rows = db.scalars(select(Activity).order_by(Activity.created_at.desc()).limit(limit)).all()
        return [{"event":x.event,"details":x.details,"created_at":format_utc_timestamp(x.created_at)}
                for x in rows]

def get_dashboard_stats():
    with SessionLocal() as db:
        total = db.scalar(select(func.count(Lead.id))) or 0
        counts = {status: db.scalar(select(func.count(Lead.id)).where(Lead.status == status)) or 0
                  for status in ["new","contacted","qualified","converted","closed"]}
        return {"total":total, **counts}
