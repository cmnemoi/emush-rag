from emush_rag.models.document import Document
from emush_rag.ports.llm_client import ChatMessage, LLMClient
from emush_rag.ports.vector_store import VectorStore
from emush_rag.prompts import REFORMULATION_PROMPT, SYSTEM_PROMPT
from emush_rag.services import needs


class AnswerUserQuestion:
    llm_client = needs(LLMClient)
    vector_store = needs(VectorStore)

    def execute(
        self, question: str, chat_history: list[ChatMessage], max_relevant_documents: int
    ) -> tuple[str, list[Document]]:
        reformulated_question = self._reformulate_question(question, chat_history)

        relevant_documents = self.vector_store.get_relevant_documents(reformulated_question, max_relevant_documents)
        return self.llm_client.complete(
            SYSTEM_PROMPT.format(question=question, context=self._get_context(relevant_documents)),
            [
                ChatMessage(role="user", content=reformulated_question),
            ],
        ), relevant_documents

    def _reformulate_question(self, question: str, chat_history: list[ChatMessage]) -> str:
        if not chat_history:
            return question

        conversation = [f"{message.role}: {message.content}" for message in chat_history]
        if f"user: {question}" not in conversation:
            conversation.append(f"user: {question}")

        messages = [
            ChatMessage(
                role="user",
                content=f"Reformulate this conversation:\n{'\n'.join(conversation)}",
            ),
        ]

        return self.llm_client.complete(REFORMULATION_PROMPT.format(question=question), messages)

    def _get_context(self, relevant_documents: list[Document]) -> str:
        if not relevant_documents:
            return ""

        return "\n\n".join(
            [
                f"Source: {document.metadata.get('source', 'unknown source')}\n\nContent: {document.content}"
                for document in relevant_documents
            ]
        )
