# WarmIntro
Sponsor research for student clubs: enter a company and event, get sourced talking points and a draft outreach email.

## Run
```bash
pip install -r requirements.txt
cp .env.example .env   # fill in PRODUCK_API_KEY, LLM_API_KEY, LLM_MODEL (and optional LLM_BASE_URL)
python test_offline.py
python probe.py
streamlit run app.py
```

## How it uses Produck
WarmIntro queries two sources over the Produck hosted MCP (`tavily` and `exa`). For each source, `search` finds the `/search` route and `execute` calls it, harvesting up to 4 `(url, text)` evidence items per source. A failing source is skipped rather than failing the whole brief, and every call attempt is recorded in the expandable **Execution trace**.

## Reliability
- Timeouts (40s) and transient errors are retried up to 3 times with exponential backoff; HTTP 401 stops with an auth error, and HTTP 403 skips the source without retrying.
- Claims are synthesized via an OpenAI-compatible LLM (`LLM_API_KEY`, `LLM_MODEL`, optional `LLM_BASE_URL`). If the LLM step fails, raw evidence snippets are shown instead.
- Each claim's quote is verified in code (at least 20 characters and an exact normalized substring of the cited evidence item). Unbacked claims are dropped, and the draft email is withheld whenever any claim is dropped.

## Limits
- Uses only `tavily` and `exa` (up to 4 items per source, truncated to 1200 characters each).
- A matching quote shows the text exists in the fetched snippet, not that it is true or that the claim follows from it. Review before sending.
