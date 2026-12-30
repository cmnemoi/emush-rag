import math
import zlib
from datetime import datetime, timedelta

from emush_rag.models.document import Document
from emush_rag.ports.clock import Clock
from emush_rag.ports.document_reader import DocumentReader
from emush_rag.ports.embedder import Embedder
from emush_rag.ports.llm_client import ChatMessage, LLMClient
from emush_rag.ports.vector_store import VectorStore


@VectorStore.test
class FakeVectorStore(VectorStore):
    """
    In-memory vector store. It finds the published documents sharing the most words with the query.
    """

    def __init__(self, fails_on_batch: int | None = None):
        self.published_documents: list[Document] = []
        self.new_version_documents: list[Document] = []
        self.fails_on_batch = fails_on_batch
        self.nb_calls = 0

    def get_all(self) -> list[Document]:
        return self.published_documents

    def start_new_version(self) -> None:
        self.new_version_documents = []

    def index_documents(self, documents: list[Document]) -> None:
        self.nb_calls += 1
        if self.nb_calls == self.fails_on_batch:
            raise ConnectionError("Vector store unreachable")
        self.new_version_documents.extend(documents)

    def publish_new_version(self) -> None:
        self.published_documents = self.new_version_documents

    def get_relevant_documents(self, query: str, max_relevant_documents: int) -> list[Document]:
        words = set(query.lower().split())
        scores = [(len(words & set(d.content.lower().split())), d) for d in self.published_documents]
        ranked = sorted((pair for pair in scores if pair[0]), key=lambda pair: pair[0], reverse=True)
        return [document for _, document in ranked[:max_relevant_documents]]

    def should_be_called_times(self, times: int):
        assert self.nb_calls == times


@Embedder.test
class FakeEmbedder(Embedder):
    """
    Fake embedder for testing purposes. Texts sharing words get close vectors, without calling any API.
    """

    dimension = 16

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]

    def _embed(self, text: str) -> list[float]:
        # The last component is constant, so that no vector is null: cosine similarity is undefined for those.
        vector = [0.0] * (self.dimension - 1) + [1.0]
        for word in text.lower().split():
            vector[zlib.crc32(word.encode()) % (self.dimension - 1)] += 1.0
        norm = math.sqrt(sum(component**2 for component in vector))
        return [component / norm for component in vector]


@LLMClient.test
class FakeLLMClient(LLMClient):
    """
    Fake LLM client for testing purposes. It returns predefined responses.
    """

    def __init__(
        self, expected_response: str = "This is a fake response", expected_messages: list[ChatMessage] | None = None
    ):
        self.expected_response = expected_response
        self.expected_messages = expected_messages

    def complete(self, system_prompt: str, messages: list[ChatMessage]) -> str:
        if self.expected_messages is not None:
            assert messages == self.expected_messages
        return self.expected_response


@DocumentReader.test
class InMemoryJsonDocumentReader(DocumentReader):
    """
    Fake document reader for testing purposes. It returns predefined documents.
    """

    def __init__(self) -> None:
        self.json_entries: list[Document] = []

    def read_documents(self) -> list[Document]:
        return self.json_entries

    def set_json_entries(self, json_entries: list[Document]) -> None:
        self.json_entries = json_entries


@Clock.test
class FakeClock(Clock):
    """Clock standing still until told to advance."""

    def __init__(self, initial_time: datetime = datetime(2024, 1, 1)):
        self.current_time = initial_time

    def now(self) -> datetime:
        return self.current_time

    def advance(self, seconds: int) -> None:
        self.current_time += timedelta(seconds=seconds)
