from collections.abc import Iterator
from dataclasses import dataclass

import pytest
from opensearchpy import OpenSearch
from testcontainers.community.opensearch import OpenSearchContainer

import emush_rag.production  # noqa: F401 - registers the in-memory rate limiter
import tests.test_doubles  # noqa: F401 - registers the fakes
from emush_rag.adapters.system_clock import SystemClock
from emush_rag.ports.clock import Clock
from emush_rag.services import provide, test_scope

OPENSEARCH_IMAGE = "opensearchproject/opensearch:3.10.1"


@pytest.fixture(autouse=True)
def fake_services() -> Iterator[None]:
    with test_scope():
        yield


@pytest.fixture(scope="session")
def opensearch_container() -> Iterator[OpenSearchContainer]:
    with OpenSearchContainer(OPENSEARCH_IMAGE).with_env("OPENSEARCH_JAVA_OPTS", "-Xms512m -Xmx512m") as container:
        yield container


@dataclass(frozen=True)
class OpenSearchAddress:
    host: str
    port: int


@pytest.fixture
def opensearch_address(opensearch_container: OpenSearchContainer) -> OpenSearchAddress:
    config = opensearch_container.get_config()
    return OpenSearchAddress(host=config["host"], port=int(config["port"]))


@pytest.fixture
def opensearch_client(opensearch_container: OpenSearchContainer) -> Iterator[OpenSearch]:
    client = opensearch_container.get_client()
    yield client
    client.indices.delete(index="*")


@pytest.fixture
def real_clock() -> Iterator[None]:
    """Versions of the vector store are named after the time: they need a clock that moves."""
    with provide({Clock: SystemClock()}):
        yield
