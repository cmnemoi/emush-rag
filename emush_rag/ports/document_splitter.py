from abc import abstractmethod

from emush_rag.models.document import Document
from emush_rag.services import Service


class DocumentSplitter(Service):
    @abstractmethod
    def split(self, document: Document) -> list[Document]:
        pass
