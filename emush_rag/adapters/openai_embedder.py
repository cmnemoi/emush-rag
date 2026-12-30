from openai import OpenAI

from emush_rag.config import Config
from emush_rag.ports.embedder import Embedder

config = Config()


class OpenAIEmbedder(Embedder):
    def __init__(
        self,
        model: str = config.embedding_model,
        dimension: int = config.embedding_dimension,
        api_key: str | None = config.openrouter_api_key,
        base_url: str = config.llm_api_base_url,
    ):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model
        self.dimension = dimension

    def embed(self, texts: list[str]) -> list[list[float]]:
        response = self.client.embeddings.create(model=self.model, input=texts, dimensions=self.dimension)
        return [embedding.embedding for embedding in sorted(response.data, key=lambda embedding: embedding.index)]
