from fastembed import TextEmbedding
from fastembed.common.model_description import ModelSource, PoolingType

from emush_rag.ports.embedder import Embedder

MODEL = "multilingual-e5-small-quantized"
DIMENSION = 384

TextEmbedding.add_custom_model(
    model=MODEL,
    pooling=PoolingType.MEAN,
    normalization=True,
    sources=ModelSource(hf="Xenova/multilingual-e5-small"),
    dim=DIMENSION,
    model_file="onnx/model_quantized.onnx",
)


class LocalEmbedder(Embedder):
    """
    Embedder running on the CPU, free of any API. The model is downloaded on first use, to `FASTEMBED_CACHE_PATH`.
    It was trained with a prefix telling questions and documents apart: results degrade without it.
    """

    dimension = DIMENSION

    def __init__(self) -> None:
        self.model = TextEmbedding(MODEL, lazy_load=True)

    def embed_documents(self, documents: list[str]) -> list[list[float]]:
        return self._embed([f"passage: {document}" for document in documents])

    def embed_question(self, question: str) -> list[float]:
        [embedding] = self._embed([f"query: {question}"])
        return embedding

    def _embed(self, texts: list[str]) -> list[list[float]]:
        return [embedding.tolist() for embedding in self.model.embed(texts, batch_size=16)]
