# Integration

## External services

- Claude API: chat completion (`adapters/claude_llm_client.py`), paid by the monthly API credits of the Claude subscription; requests fail once they run out, until the next billing cycle.
- Embeddings run locally on CPU with a quantized `multilingual-e5-small` (`adapters/local_embedder.py`, fastembed). The model comes from Hugging Face: baked in the app image, downloaded by the indexation and tests.
- Changing the embedding model requires a full reindexation under a new alias (see `database.md`).
- eMush wikis: scraped by `mush-wikis-scraper`, only during indexation (see `cli.md`).

## Calling conventions

- Auth: `ANTHROPIC_API_KEY`, from `.env` locally (decrypted from `secrets.env`), from GitHub secrets in CI and production.
- No retry or timeout of our own: SDK defaults; a failed call surfaces as a 500.
- Claude calls are traced by the Anthropic SDK itself, prompts and answers included.
