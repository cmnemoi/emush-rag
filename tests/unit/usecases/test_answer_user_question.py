from emush_rag.ports.llm_client import ChatMessage
from emush_rag.usecases.answer_user_question import AnswerUserQuestion
from tests.test_doubles.test_doubles import FakeLLMClient


class TestAnswerUserQuestion:
    def test_should_return_llm_response_for_question(
        self, answer_user_question: AnswerUserQuestion, llm_client: FakeLLMClient
    ) -> None:
        # Given
        llm_client.expected_response = "eMush is the greatest space opera."
        question = "What is eMush?"
        chat_history: list[ChatMessage] = []

        # When
        response = answer_user_question.execute(question=question, chat_history=chat_history, max_relevant_documents=1)

        # Then
        assert response == ("eMush is the greatest space opera.", [])
