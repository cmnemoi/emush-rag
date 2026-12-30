import os
from dataclasses import dataclass
from typing import Literal


@dataclass
class Config:
    chat_model: str = "claude-sonnet-5-6"
    chat_effort: Literal["low", "medium", "high"] = "medium"
    data_directory: str = "data"
    rate_limit_max_requests: int = 100
    rate_limit_window_seconds: int = 60
    indexation_batch_size: int = 100
    indexation_nb_characters_per_document: int = 1_000
    indexation_chunk_overlap: int = 100
    max_relevant_documents: int = 5
    hybrid_search_keyword_weight: float = 0.3
    # Named after the embedding model: an index only answers questions embedded by the model which built it.
    index_alias: str = "emush_rag_e5_small"
    anthropic_api_key: str | None = os.getenv("ANTHROPIC_API_KEY")
    vector_store_url: str = os.getenv("VECTOR_STORE_URL", default="vector_store")
    vector_store_port: int = int(os.getenv("VECTOR_STORE_PORT", default="9200"))
