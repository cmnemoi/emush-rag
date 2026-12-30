from emush_rag.models.document import Document
from emush_rag.ports.llm_client import LLMClient
from emush_rag.ports.vector_store import VectorStore
from emush_rag.services import get, provide
from emush_rag.usecases.answer_user_question import AnswerUserQuestion
from tests.test_doubles import FakeLLMClient


def test_should_return_llm_response_for_question() -> None:
    with provide({LLMClient: FakeLLMClient(expected_response="eMush is the greatest space opera.")}):
        response = AnswerUserQuestion().execute("What is eMush?", chat_history=[], max_relevant_documents=1)

    assert response == ("eMush is the greatest space opera.", [])


def test_should_answer_from_the_published_documents() -> None:
    spore = Document("the spore alarm rings", {"title": "Alarm", "link": "link", "source": "wiki"})
    kitchen = Document("cook in the kitchen", {"title": "Kitchen", "link": "link", "source": "wiki"})
    vector_store = get(VectorStore)
    vector_store.start_new_version()
    vector_store.index_documents([kitchen, spore])
    vector_store.publish_new_version()

    _, documents = AnswerUserQuestion().execute("which alarm for a spore", chat_history=[], max_relevant_documents=1)

    assert documents == [spore]
