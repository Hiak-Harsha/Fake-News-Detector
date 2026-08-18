"""
SQLAlchemy ORM models for VERIDIAN persistence.
"""

from datetime import datetime, timezone
import json
from sqlalchemy import Column, String, Text, Float, Integer, Boolean, DateTime, ForeignKey
from app.db.database import Base

def utc_now_str():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")

class InvestigationRecord(Base):
    __tablename__ = "investigations"

    id = Column(String(64), primary_key=True, index=True)
    input_type = Column(String(32), nullable=False, default="AUTO")
    depth_mode = Column(String(32), nullable=False, default="DEEP")
    raw_input = Column(Text, nullable=False)
    title = Column(String(256), nullable=True)
    status = Column(String(32), nullable=False, default="QUEUED")  # QUEUED, PROCESSING, COMPLETED, FAILED
    overall_verdict = Column(String(64), nullable=True)
    evidence_assessment = Column(Text, nullable=True)
    evidence_strength = Column(Float, default=0.0)
    source_independence_score = Column(Float, default=0.0)
    claims_count = Column(Integer, default=0)
    supported_claims_count = Column(Integer, default=0)
    contradicted_claims_count = Column(Integer, default=0)
    unresolved_claims_count = Column(Integer, default=0)
    full_report_json = Column(Text, nullable=True)  # Complete JSON snapshot
    error_message = Column(Text, nullable=True)
    created_at = Column(String(64), default=utc_now_str)
    updated_at = Column(String(64), default=utc_now_str, onupdate=utc_now_str)

class InvestigationEventRecord(Base):
    __tablename__ = "investigation_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    investigation_id = Column(String(64), ForeignKey("investigations.id"), index=True, nullable=False)
    event_type = Column(String(64), nullable=False)
    timestamp = Column(String(64), default=utc_now_str)
    payload_json = Column(Text, nullable=True)
