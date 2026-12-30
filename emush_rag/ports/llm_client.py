from abc import abstractmethod
from dataclasses import dataclass

from emush_rag.services import Service


@dataclass
class ChatMessage:
    role: str
    content: str


class LLMClient(Service):
    @abstractmethod
    def complete(self, system_prompt: str, messages: list[ChatMessage]) -> str:
        pass
