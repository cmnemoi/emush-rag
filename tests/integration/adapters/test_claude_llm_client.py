import json
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

import pytest

from emush_rag.adapters.claude_llm_client import ClaudeLLMClient
from emush_rag.config import Config
from emush_rag.ports.llm_client import ChatMessage

config = Config()


class TestClaudeLLMClient:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        if not config.anthropic_api_key:
            pytest.skip("ANTHROPIC_API_KEY not set")
        self.client = ClaudeLLMClient(
            model=config.chat_model, effort=config.chat_effort, api_key=config.anthropic_api_key
        )

    def test_should_answer_from_the_system_prompt(self) -> None:
        answer = self.client.complete(
            system_prompt="Answer using only this context: the captain of the Daedalus is Jin Su.",
            messages=[ChatMessage(role="user", content="Who is the captain of the Daedalus?")],
        )

        assert "Jin Su" in answer


class TestClaudeLLMClientOnIncompleteResponses:
    """Claude cannot be asked to refuse or truncate on demand: a local server plays these responses."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
        self.server = StubClaudeServer()
        monkeypatch.setenv("ANTHROPIC_BASE_URL", self.server.url)
        self.client = ClaudeLLMClient(model=config.chat_model, effort=config.chat_effort, api_key="fake")
        yield
        self.server.stop()

    def test_should_return_the_text_following_the_thinking(self) -> None:
        self.server.will_respond(
            stop_reason="end_turn",
            content=[
                {"type": "thinking", "thinking": "", "signature": "signature"},
                {"type": "text", "text": "Jin Su"},
            ],
        )

        assert self._when_completing() == "Jin Su"

    @pytest.mark.parametrize("stop_reason", ["refusal", "max_tokens"])
    def test_should_fail_when_the_answer_is_incomplete(self, stop_reason: str) -> None:
        self.server.will_respond(stop_reason=stop_reason, content=[{"type": "text", "text": "The capt"}])

        with pytest.raises(ValueError, match=stop_reason):
            self._when_completing()

    def test_should_fail_when_the_answer_is_empty(self) -> None:
        self.server.will_respond(stop_reason="end_turn", content=[])

        with pytest.raises(ValueError, match="end_turn"):
            self._when_completing()

    def _when_completing(self) -> str:
        return self.client.complete("You are NERON.", [ChatMessage(role="user", content="Who is the captain?")])


class StubClaudeServer:
    def __init__(self) -> None:
        self.response: dict = {}
        self._server = HTTPServer(("127.0.0.1", 0), self._handler())
        Thread(target=self._server.serve_forever, daemon=True).start()

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self._server.server_port}"

    def will_respond(self, stop_reason: str, content: list[dict]) -> None:
        self.response = {
            "id": "msg_1",
            "type": "message",
            "role": "assistant",
            "model": config.chat_model,
            "content": content,
            "stop_reason": stop_reason,
            "stop_sequence": None,
            "usage": {"input_tokens": 1, "output_tokens": 1},
        }

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()

    def _handler(self) -> type[BaseHTTPRequestHandler]:
        stub = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:
                self.rfile.read(int(self.headers["Content-Length"]))
                body = json.dumps(stub.response).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:
                pass

        return Handler
