"""
VERIDIAN Investigation Repository & Event Broadcaster.
Stores active and historical investigations and provides real-time SSE queues for streaming progress.
"""

from typing import Dict, List, Optional, AsyncGenerator
import asyncio
import uuid
from datetime import datetime
from app.models.entities import FullInvestigationReport, AtomicClaim, EvidenceItem, SourceEntity

class InvestigationRepository:
    """In-memory store and async event pub/sub for investigations."""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(InvestigationRepository, cls).__new__(cls)
            cls._instance._investigations: Dict[str, FullInvestigationReport] = {}
            cls._instance._event_queues: Dict[str, List[asyncio.Queue]] = {}
        return cls._instance

    def save(self, report: FullInvestigationReport) -> None:
        self._investigations[report.investigation_id] = report

    def get(self, investigation_id: str) -> Optional[FullInvestigationReport]:
        return self._investigations.get(investigation_id)

    def list_all(self, limit: int = 20) -> List[FullInvestigationReport]:
        reports = list(self._investigations.values())
        reports.sort(key=lambda r: r.created_at, reverse=True)
        return reports[:limit]

    def subscribe(self, investigation_id: str) -> asyncio.Queue:
        queue = asyncio.Queue()
        if investigation_id not in self._event_queues:
            self._event_queues[investigation_id] = []
        self._event_queues[investigation_id].append(queue)
        return queue

    def unsubscribe(self, investigation_id: str, queue: asyncio.Queue) -> None:
        if investigation_id in self._event_queues:
            if queue in self._event_queues[investigation_id]:
                self._event_queues[investigation_id].remove(queue)

    async def publish_event(self, investigation_id: str, event_type: str, data: Dict = None) -> None:
        payload = {
            "investigation_id": investigation_id,
            "event": event_type,
            "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%SZ"),
            "data": data or {}
        }
        if investigation_id in self._event_queues:
            for q in self._event_queues[investigation_id]:
                await q.put(payload)
