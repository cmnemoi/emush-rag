from abc import abstractmethod

from emush_rag.services import Service


class Embedder(Service):
    """Embedder interface. It turns texts into vectors, so the vector store can compare them by meaning."""

    dimension: int

    @abstractmethod
    def embed(self, texts: list[str]) -> list[list[float]]:
        pass
