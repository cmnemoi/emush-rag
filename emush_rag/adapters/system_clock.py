from datetime import datetime

from emush_rag.ports.clock import Clock


@Clock.default
class SystemClock(Clock):
    def now(self) -> datetime:
        return datetime.now()
