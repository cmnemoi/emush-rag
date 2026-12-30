from datetime import datetime
from functools import cache

from emush_rag.adapters.claude_llm_client import ClaudeLLMClient
from emush_rag.adapters.in_memory_rate_limiter import InMemoryRateLimiter
from emush_rag.adapters.local_embedder import LocalEmbedder
from emush_rag.adapters.opensearch_vector_store import OpenSearchVectorStore
from emush_rag.config import Config
from emush_rag.ports.rate_limiter import RateLimiter
from emush_rag.usecases.answer_user_question import AnswerUserQuestion

config = Config()


def answer_user_question() -> AnswerUserQuestion:
    return AnswerUserQuestion(llm_client=_llm_client(), vector_store=_vector_store())


def rate_limiter(datetime_provider: type[datetime] = datetime) -> RateLimiter:  # type: ignore[assignment]
    return InMemoryRateLimiter(
        max_requests=config.rate_limit_max_requests,
        window_seconds=config.rate_limit_window_seconds,
        datetime_provider=datetime_provider,
    )


def _llm_client() -> ClaudeLLMClient:
    return ClaudeLLMClient(model=config.chat_model, effort=config.chat_effort, api_key=config.anthropic_api_key)


def _vector_store() -> OpenSearchVectorStore:
    return OpenSearchVectorStore(
        host=config.vector_store_url,
        port=config.vector_store_port,
        alias=config.index_alias,
        embedder=_embedder(),
    )


@cache
def _embedder() -> LocalEmbedder:
    """Shared by all requests: each loaded model takes hundreds of megabytes."""
    return LocalEmbedder()
