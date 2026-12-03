import os
import time
from datetime import datetime
from typing import Any, Optional
import json


class Tracer:
    def __init__(self, path: str = "data/trace.jsonl"):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self._session: Optional[str] =None

    def set_session(self, session_id: str):
        self._session = session_id

    def record(self, event: str, **payload: Any):
        entry = {
            "ts": datetime.now().isoformat(),
            "event": event,
            "session_id": self._session,
            **payload,

        }

        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def timed(self, event: str, **payload: Any):
        return _TimedSection(self, event, payload)



class _TimedSection:
    def __init__(self, tracer: Tracer, event: str, payload: dict):
        self.tracer = tracer
        self.event = event
        self.payload = payload

    def __enter__(self):
        self.start = time.perf_counter()
        return self

    def __exit__(self, *exc):
        elapsed = (time.perf_counter() - self.start)*1000
        self.tracer.record(
            self.event,
            elapsed_ms=round(elapsed, 2),
            **self.payload,
        )
        return False

tracer = Tracer()