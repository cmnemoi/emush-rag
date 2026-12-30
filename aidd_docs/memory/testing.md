# Testing

## Strategy

- `tests/unit`: use cases against handwritten fakes of the ports.
- `tests/integration`: each adapter against the real thing: OpenSearch in a testcontainer, Claude over the network, the embedding model downloaded from Hugging Face.
- `tests/e2e`: the FastAPI app through `TestClient` and the Typer CLI, with dependency overrides.

## Tools

- pytest, pytest-asyncio, pytest-cov; coverage uploaded to Codecov by CI.
- testcontainers for OpenSearch, with a session-scoped container (`tests/conftest.py`).

## Conventions

- Handwritten in-memory fakes over mocks, in `tests/test_doubles/`.
- Time is injected (`datetime_provider`) and faked with `FakeDateTime`.
- Given-When-Then structure; test names state the expected behaviour with "should".
- One integration test calls Claude for real: it needs `ANTHROPIC_API_KEY` and is skipped without it.

## Run

- `make test`: everything, with coverage.
- `make test-fast`: unit and integration only.
