from typing import Literal, cast

from anthropic import Anthropic
from anthropic.types import MessageParam

from emush_rag.ports.llm_client import ChatMessage, LLMClient

Effort = Literal["low", "medium", "high", "xhigh", "max"]


class ClaudeLLMClient(LLMClient):
    # Includes the thinking of the model, not only its answer.
    MAX_TOKENS = 16_000

    def __init__(self, model: str, effort: Effort, api_key: str | None):
        self.client = Anthropic(api_key=api_key, open_telemetry={"traces": {"content_mode": "content"}})
        self.model = model
        self.effort = effort

    def complete(self, system_prompt: str, messages: list[ChatMessage]) -> str:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.MAX_TOKENS,
            output_config={"effort": self.effort},
            system=system_prompt,
            messages=[cast(MessageParam, {"role": message.role, "content": message.content}) for message in messages],
        )
        answer = "".join(block.text for block in response.content if block.type == "text")
        if response.stop_reason != "end_turn" or not answer:
            raise ValueError(f"No complete answer received from Claude (stop reason: {response.stop_reason})")

        return answer
