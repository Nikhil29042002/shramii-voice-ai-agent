"""Optional SQLAlchemy schema, with a database-level unique technician/day/slot guard."""
from datetime import datetime, timezone
from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint, create_engine, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from app.config import settings

engine = create_engine(settings.database_url, connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase): pass


class Customer(Base):
    __tablename__ = "customers"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, index=True)
    phone: Mapped[str] = mapped_column(String, unique=True)
    do_not_call: Mapped[bool] = mapped_column(Boolean, default=False)


class Technician(Base):
    __tablename__ = "technicians"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String)
    skills: Mapped[str] = mapped_column(String)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class Visit(Base):
    __tablename__ = "visits"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), index=True)
    technician_id: Mapped[str] = mapped_column(ForeignKey("technicians.id"))
    visit_date: Mapped[str] = mapped_column(String, index=True)
    time_slot: Mapped[str] = mapped_column(String)
    appliance_type: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String, default="scheduled", index=True)
    __table_args__ = (Index("uq_active_technician_visit_slot", "technician_id", "visit_date", "time_slot", unique=True, sqlite_where=(status != "cancelled"), postgresql_where=(status != "cancelled")),)


class WaitingList(Base):
    __tablename__ = "waiting_list"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), index=True)
    appliance_type: Mapped[str] = mapped_column(String)
    preferred_time_slot: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String, default="waiting", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class CallResponse(Base):
    __tablename__ = "call_responses"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), index=True)
    visit_id: Mapped[str | None] = mapped_column(ForeignKey("visits.id"), nullable=True)
    outcome: Mapped[str] = mapped_column(String, index=True)
    response_text: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class TechnicianSchedule(Base):
    __tablename__ = "technician_schedules"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    technician_id: Mapped[str] = mapped_column(ForeignKey("technicians.id"), index=True)
    visit_date: Mapped[str] = mapped_column(String, index=True)
    time_slot: Mapped[str] = mapped_column(String)
    available: Mapped[bool] = mapped_column(Boolean, default=True)
    __table_args__ = (UniqueConstraint("technician_id", "visit_date", "time_slot", name="uq_technician_schedule_slot"),)


class HumanEscalation(Base):
    __tablename__ = "human_escalations"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), index=True)
    visit_id: Mapped[str | None] = mapped_column(ForeignKey("visits.id"), nullable=True, index=True)
    reason: Mapped[str] = mapped_column(Text)
    transcript: Mapped[str] = mapped_column(Text)
    priority: Mapped[str] = mapped_column(String, index=True)
    status: Mapped[str] = mapped_column(String, default="pending", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


def init_db(): Base.metadata.create_all(engine)
