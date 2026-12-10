# Public demo

RepoPilot has an opt-in, **read-only demo mode** for hosting a public search page. It is how the live demo on Render runs, and you can run it yourself.

## What visitors can do

- Open `/` for a small search page, or `/docs` for the API.
- Search the indexed repositories and ask for **evidence** (cited passages with file paths and line ranges).

## What is disabled

| Operation | In demo mode |
| --- | --- |
| `GET` routes and `POST .../search`, `POST .../ask` | Allowed, no token needed |
| Register a path (`POST /api/repos`), re-index, create/update/delete memories, delete a repository | Refused with `403`, even with a valid token |
| LLM answers | Never called, so no provider credits can be spent; `ask` returns the retrieved evidence only |

Only repositories the operator lists in `REP_PILOT_DEMO_PATHS` are indexed, once, at startup. Visitors cannot make the server read any other path.

## Configuration

| Variable | Meaning |
| --- | --- |
| `REP_PILOT_DEMO_MODE` | `true` enables demo mode. Leave unset for normal, token-protected operation. |
| `REP_PILOT_DEMO_PATHS` | Comma-separated directories to index at startup. Each needs a project marker such as `.git`, `pyproject.toml` or `README.md`. |

Run it locally:

```bash
REP_PILOT_DEMO_MODE=true REP_PILOT_DEMO_PATHS=examples/sample_repo,. \
  repopilot serve --host 127.0.0.1 --port 8000
```

## Deploying to Render (free)

1. In the Render dashboard choose **New > Blueprint** and select this repository. `render.yaml` defines one free Docker web service and needs no secrets or database.
2. The image bundles RepoPilot's own source, docs and the sample project under `/demo` and indexes them at startup.
3. Open `https://<service>.onrender.com/`.

The free plan sleeps after 15 minutes without traffic, so the first request afterwards can take about a minute. The index lives on an ephemeral disk and is rebuilt on every start, which takes a few seconds for this small corpus.

## Limits of the demo

Demo mode has no rate limiting. It relies on small result limits (at most 20 results, 4,000-character questions) and on being read-only. Put a reverse proxy or the platform's rate limiting in front of anything with real traffic. See the [threat model](threat-model.md).
