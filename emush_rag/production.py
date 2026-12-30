"""Production implementations of the services that need configuration."""

import emush_rag.adapters.system_clock  # noqa: F401 - registers the system clock
from emush_rag.adapters.in_memory_rate_limiter import InMemoryRateLimiter
from emush_rag.adapters.openai_embedder import OpenAIEmbedder
from emush_rag.adapters.openai_llm_client import OpenAILLMClient
from emush_rag.adapters.opensearch_vector_store import OpenSearchVectorStore
from emush_rag.config import Config
from emush_rag.ports.embedder import Embedder
from emush_rag.ports.llm_client import LLMClient
from emush_rag.ports.rate_limiter import RateLimiter
from emush_rag.ports.vector_store import VectorStore

config = Config()


@RateLimiter.default
@RateLimiter.test
def rate_limiter() -> InMemoryRateLimiter:
    """Runs in memory, so tests use the real one. Its clock is replaced."""
    return InMemoryRateLimiter(
        max_requests=config.rate_limit_max_requests, window_seconds=config.rate_limit_window_seconds
    )


@LLMClient.default
def llm_client() -> OpenAILLMClient:
    return OpenAILLMClient(
        model=config.chat_model, api_key=config.openrouter_api_key, base_url=config.llm_api_base_url
    )


@Embedder.default
def embedder() -> OpenAIEmbedder:
    return OpenAIEmbedder(
        model=config.embedding_model,
        dimension=config.embedding_dimension,
        api_key=config.openrouter_api_key,
        base_url=config.llm_api_base_url,
    )


@VectorStore.default
def vector_store() -> OpenSearchVectorStore:
    return OpenSearchVectorStore(host=config.vector_store_url, port=config.vector_store_port, alias=config.index_alias)
