import typer

import emush_rag.production  # noqa: F401 - registers the production implementations
from emush_rag.adapters.file_system_json_document_reader import FileSystemJsonDocumentReader
from emush_rag.adapters.langchain_recursive_character_document_splitter import (
    LangchainRecursiveCharacterDocumentSplitter,
)
from emush_rag.adapters.opensearch_vector_store import OpenSearchVectorStore
from emush_rag.config import Config
from emush_rag.ports.document_reader import DocumentReader
from emush_rag.ports.document_splitter import DocumentSplitter
from emush_rag.ports.vector_store import VectorStore
from emush_rag.services import provide
from emush_rag.usecases.index_documents import IndexDocuments

config = Config()


def create_app() -> typer.Typer:
    app = typer.Typer()

    @app.command()
    def main(
        batch_size: int = typer.Option(config.indexation_batch_size, help="Number of documents to index at once"),
        nb_characters_per_document: int = typer.Option(
            config.indexation_nb_characters_per_document, help="Number of characters per document"
        ),
        data_dir: str = typer.Option(config.data_directory, help="Path to directory containing documents to index"),
        vector_store_url: str = typer.Option(config.vector_store_url, help="OpenSearch host"),
        vector_store_port: int = typer.Option(config.vector_store_port, help="OpenSearch port"),
        index_alias: str = typer.Option(config.index_alias, help="Alias under which the API reads the documents"),
    ) -> None:
        """Index JSON documents from data directory into OpenSearch"""
        vector_store = OpenSearchVectorStore(
            host=vector_store_url,
            port=vector_store_port,
            alias=index_alias,
        )
        document_splitter = LangchainRecursiveCharacterDocumentSplitter(
            chunk_size=nb_characters_per_document,
            chunk_overlap=config.indexation_chunk_overlap,
        )
        with provide(
            {
                DocumentReader: FileSystemJsonDocumentReader(data_directory=data_dir),
                DocumentSplitter: document_splitter,
                VectorStore: vector_store,
            }
        ):
            IndexDocuments(batch_size=batch_size).execute()

        indexed_documents = vector_store.get_all_documents()
        typer.echo(f"{len(indexed_documents)} documents indexed successfully!")

    return app


def app() -> None:
    create_app()()


if __name__ == "__main__":
    app()
