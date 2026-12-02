# exa-search-service

A small FastAPI service that sits in front of the Exa Search API. It validates incoming
search requests, calls Exa, and returns a clean, predictable response: tidy titles
(whitespace collapsed), snippets built from search highlights and capped at 2,000
characters on a word boundary, no duplicate URLs in the result list, and `null` for
any result with no known publish date.

## Status

**Done:** health check, request validation, response contract, and result cleanup
logic (title tidying, snippet capping, de-duplication, null dates) — all tested
against fake Exa data.

**In progress:** wiring up the real Exa API call (currently returns a fixed fake
response for development).

**Planned:** retries and rate limiting, a 10-minute response cache, a batch search
endpoint, a proper test suite, and a Dockerfile.

## Running it

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env and set EXA_API_KEY to your key
uvicorn app.main:app --reload
```

Then open `http://127.0.0.1:8000/docs` for the interactive API docs.

## Examples

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Search:

```bash
curl -X POST http://127.0.0.1:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "latest news on language models", "numResults": 5, "domains": []}'
```

## Design decisions

- **Snippets are built from Exa's `highlights`**, joined together, not the raw page
  text. Keeps responses small and relevant.
- **2,000-character cap, cut on a word boundary** instead of a hard character cutoff,
  so snippets don't end mid-word. A `...` suffix marks a truncated snippet.
- **De-duplication by URL.** Exa can return the same URL more than once (e.g. from
  different highlight groups); only the first occurrence is kept.
- **`publishedDate` is `null` when Exa doesn't provide one**, rather than guessing or
  omitting the field, so clients always get a consistent shape back.
- **Fake data during development.** `exa_client.py` currently returns a fixed sample
  response so the validation and cleanup logic can be built and tested without
  spending real API calls, before the live Exa call is wired in.
