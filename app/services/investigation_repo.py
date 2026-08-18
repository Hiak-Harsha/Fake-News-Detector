"""
VERIDIAN Investigation Repository.
Provides database persistence (SQLAlchemy / SQLite / PostgreSQL) and async Pub/Sub event queues for live SSE telemetry.
"""

import asyncio
from datetime import datetime, timezone
import json
from typing import Dict, List, Optional
from app.models.entities import FullInvestigationReport, VerificationStatus
from app.db.database import SessionLocal, init_db
from app.db.models import InvestigationRecord, InvestigationEventRecord

# Ensure tables are created
init_db()

class InvestigationRepository:
    def __init__(self):
        # In-memory cache for ultra-fast reads & active SSE event queues
        self._cache: Dict[str, FullInvestigationReport] = {}
        self._event_queues: Dict[str, List[asyncio.Queue]] = {}
        self._status_cache: Dict[str, str] = {}

    def _get_utc_now(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")

    def create_pending_investigation(
        self,
        investigation_id: str,
        input_text: str,
        input_type: str = "AUTO",
        depth_mode: str = "DEEP",
        title: Optional[str] = None,
    ) -> str:
        """Creates a pending investigation record in the database immediately."""
        self._status_cache[investigation_id] = "QUEUED"
        
        db = SessionLocal()
        try:
            record = InvestigationRecord(
                id=investigation_id,
                input_type=input_type,
                depth_mode=depth_mode,
                raw_input=input_text,
                title=title or (input_text[:80] + ("..." if len(input_text) > 80 else "")),
                status="QUEUED",
                created_at=self._get_utc_now(),
                updated_at=self._get_utc_now()
            )
            db.merge(record)
            db.commit()
        except Exception as e:
            db.rollback()
        finally:
            db.close()
            
        return investigation_id

    def update_status(self, investigation_id: str, status: str, error_message: Optional[str] = None):
        """Updates the status of an ongoing investigation."""
        self._status_cache[investigation_id] = status
        db = SessionLocal()
        try:
            record = db.query(InvestigationRecord).filter_by(id=investigation_id).first()
            if record:
                record.status = status
                record.updated_at = self._get_utc_now()
                if error_message:
                    record.error_message = error_message
                db.commit()
        except Exception:
            db.rollback()
        finally:
            db.close()

    def save_investigation(self, report: FullInvestigationReport) -> None:
        """Persists a complete investigation report to SQLite/PostgreSQL and local cache."""
        self._cache[report.investigation_id] = report
        self._status_cache[report.investigation_id] = "COMPLETED"

        db = SessionLocal()
        try:
            record = db.query(InvestigationRecord).filter_by(id=report.investigation_id).first()
            report_json = report.model_dump_json()

            if not record:
                record = InvestigationRecord(
                    id=report.investigation_id,
                    input_type=report.input_type,
                    raw_input=report.raw_input,
                    title=report.title,
                    status="COMPLETED",
                    overall_verdict=report.overall_status.value if hasattr(report.overall_status, "value") else str(report.overall_status),
                    evidence_assessment=report.evidence_assessment,
                    evidence_strength=report.evidence_strength,
                    source_independence_score=report.source_independence_score,
                    claims_count=report.claims_count,
                    supported_claims_count=report.supported_claims_count,
                    contradicted_claims_count=report.contradicted_claims_count,
                    unresolved_claims_count=report.unresolved_claims_count,
                    full_report_json=report_json,
                    created_at=report.created_at,
                    updated_at=self._get_utc_now()
                )
                db.add(record)
            else:
                record.status = "COMPLETED"
                record.overall_verdict = report.overall_status.value if hasattr(report.overall_status, "value") else str(report.overall_status)
                record.evidence_assessment = report.evidence_assessment
                record.evidence_strength = report.evidence_strength
                record.source_independence_score = report.source_independence_score
                record.claims_count = report.claims_count
                record.supported_claims_count = report.supported_claims_count
                record.contradicted_claims_count = report.contradicted_claims_count
                record.unresolved_claims_count = report.unresolved_claims_count
                record.full_report_json = report_json
                record.updated_at = self._get_utc_now()

            db.commit()
        except Exception:
            db.rollback()
        finally:
            db.close()

    def get_investigation(self, investigation_id: str) -> Optional[FullInvestigationReport]:
        """Retrieves an investigation report from memory or database."""
        if investigation_id in self._cache:
            return self._cache[investigation_id]

        db = SessionLocal()
        try:
            record = db.query(InvestigationRecord).filter_by(id=investigation_id).first()
            if record and record.full_report_json:
                data = json.loads(record.full_report_json)
                report = FullInvestigationReport.model_validate(data)
                self._cache[investigation_id] = report
                return report
        except Exception:
            return None
        finally:
            db.close()

        return None

    def get_investigation_status(self, investigation_id: str) -> str:
        """Gets current investigation state (QUEUED, PROCESSING, COMPLETED, FAILED)."""
        if investigation_id in self._status_cache:
            return self._status_cache[investigation_id]

        db = SessionLocal()
        try:
            record = db.query(InvestigationRecord).filter_by(id=investigation_id).first()
            if record:
                self._status_cache[investigation_id] = record.status
                return record.status
        finally:
            db.close()

        return "NOT_FOUND"

    def list_investigations(self, limit: int = 30) -> List[FullInvestigationReport]:
        """Returns the most recent investigation records."""
        reports = []
        db = SessionLocal()
        try:
            records = (
                db.query(InvestigationRecord)
                .filter(InvestigationRecord.full_report_json.isnot(None))
                .order_by(InvestigationRecord.created_at.desc())
                .limit(limit)
                .all()
            )
            for r in records:
                try:
                    data = json.loads(r.full_report_json)
                    reports.append(FullInvestigationReport.model_validate(data))
                except Exception:
                    continue
        finally:
            db.close()

        return reports

    async def publish_event(self, investigation_id: str, event_name: str, payload: dict) -> None:
        """Publishes an SSE event to all connected subscriber queues and records to DB."""
        event_dict = {
            "investigation_id": investigation_id,
            "event": event_name,
            "timestamp": self._get_utc_now(),
            "data": payload,
        }

        # Persist event record
        db = SessionLocal()
        try:
            evt_rec = InvestigationEventRecord(
                investigation_id=investigation_id,
                event_type=event_name,
                timestamp=event_dict["timestamp"],
                payload_json=json.dumps(payload),
            )
            db.add(evt_rec)
            db.commit()
        except Exception:
            db.rollback()
        finally:
            db.close()

        # Broadcast to active SSE listeners
        if investigation_id in self._event_queues:
            for q in self._event_queues[investigation_id]:
                await q.put(event_dict)

    def subscribe_events(self, investigation_id: str) -> asyncio.Queue:
        """Registers a new SSE listener queue for an investigation."""
        q = asyncio.Queue()
        if investigation_id not in self._event_queues:
            self._event_queues[investigation_id] = []
        self._event_queues[investigation_id].append(q)
        return q

    def unsubscribe_events(self, investigation_id: str, q: asyncio.Queue) -> None:
        """Removes an SSE listener queue."""
        if investigation_id in self._event_queues:
            if q in self._event_queues[investigation_id]:
                self._event_queues[investigation_id].remove(q)
            if not self._event_queues[investigation_id]:
                del self._event_queues[investigation_id]

investigation_repo = InvestigationRepository()
