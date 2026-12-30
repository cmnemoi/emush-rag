import pytest

from emush_rag.adapters.local_embedder import LocalEmbedder


class TestLocalEmbedder:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.embedder = LocalEmbedder()

    def test_should_embed_each_document_in_a_vector_of_the_embedder_dimension(self) -> None:
        embeddings = self.embedder.embed_documents(["Myco-alarm", "NERON"])

        assert [len(embedding) for embedding in embeddings] == [self.embedder.dimension] * 2

    def test_should_embed_a_question_closer_to_its_answer_in_another_language(self) -> None:
        question = self.embedder.embed_question("Qui peut réparer le réacteur du vaisseau ?")

        answer, unrelated = self.embedder.embed_documents(
            ["Technicians can repair the ship's engine.", "Bananas restore one action point when eaten."]
        )

        assert self._similarity(question, answer) > self._similarity(question, unrelated)

    def _similarity(self, left: list[float], right: list[float]) -> float:
        return sum(a * b for a, b in zip(left, right, strict=True))
