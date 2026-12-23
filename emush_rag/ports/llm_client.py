from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class ChatMessage:
    role: str
    content: str


class LLMClient(ABC):
    @abstractmethod
    def complete(self, system_prompt: str, messages: list[ChatMessage]) -> str:
        pass
