from abc import abstractmethod
from datetime import datetime

from emush_rag.services import Service


class Clock(Service):
    @abstractmethod
    def now(self) -> datetime:
        pass
