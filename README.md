# RepoPilot

<p align="center">
  <strong>Local-first code search that shows its evidence.</strong><br/>
  Index a codebase, search it, trace symbols and imports, and get answers with file paths and line ranges, without letting an agent run commands or change your code.
</p>

<p align="center">
  <a href="https://github.com/vankudothuadhinaik/RepoPilot/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/vankudothuadhinaik/RepoPilot/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/vankudothuadhinaik/RepoPilot/actions/workflows/codeql.yml"><img alt="CodeQL" src="https://github.com/vankudothuadhinaik/RepoPilot/actions/workflows/codeql.yml/badge.svg?branch=main"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue.svg"></a>
  <img alt="Python 3.11–3.12" src="https://img.shields.io/badge/python-3.11%20%7C%203.12-3776AB.svg">
  <img alt="Local-first" src="https://img.shields.io/badge/storage-local--first-555.svg">
  <a href="https://repopilot-demo.onrender.com"><img alt="Live demo" src="https://img.shields.io/badge/live%20demo-try%20it-2ea44f.svg"></a>
</p>

RepoPilot helps developers explore unfamiliar codebases. It builds a local SQLite full-text index of a repository, extracts Python symbols, maps imports across several languages, and returns **line-addressable evidence** for every result. Optional extras add grounded LLM answers, an [MCP](docs/mcp-setup.md) server for AI assistants, and a web dashboard.

## Live demo

**[Try RepoPilot in your browser](https://repopilot-demo.onrender.com)**: search RepoPilot's own source and docs with no install. Click **Try sample: greet** for a working search against a tiny example codebase; the result shows the file and matching source lines. The demo is read-only, needs no account and never calls an AI provider. It runs on a free tier, so the first request after idle time can take about a minute. How it is locked down: [docs/public-demo.md](docs/public-demo.md).

![Live RepoPilot demo showing a search for “greet” and its source result](docs/demo-search.jpg)

## Why RepoPilot

- **Evidence, not summaries.** Results carry repository paths and line ranges you can verify.
- **Local-first.** The CLI and search need no cloud account, API key or Docker.
- **Read-only by design.** It never executes repository commands or applies patches; repository content is treated as untrusted input. See the [threat model](docs/threat-model.md).
- **Fast re-indexing.** Content hashes mean only changed files are re-processed.
- **Conservative filtering.** Common secret paths, generated directories, binaries, symlinks and files over 1 MB are skipped.

## Quick start

Requires Python 3.11 or 3.12 with SQLite FTS5 and Git.

```bash
git clone https://github.com/vankudothuadhinaik/RepoPilot.git
cd RepoPilot
python -m pip install .

repopilot index examples/sample_repo      # prints the repository ID
repopilot search <REPOSITORY_ID> "greet"
```

Example result (`repopilot search` prints JSON; shortened here):

```json
[
  {
    "path": "example.py",
    "language": "python",
    "snippet": "def [greet](self, name: str) -> str:\n    return f\"hello {normalize_name(name)}\"",
    "rank": -8.5e-07
  }
]
```

Run `repopilot repos` to list indexed repositories. To index your own code, replace `examples/sample_repo` with its path. The database lives in `.repopilot/repopilot.sqlite3`; set `REP_PILOT_DATA_DIR` to change the location.

## Features

| Capability | Details |
| --- | --- |
| Incremental indexing | Content-hash based; reports added, updated, removed and unchanged files |
| Full-text search | SQLite FTS5 with language and path filters |
| Symbol extraction | Python AST: qualified names, signatures, source ranges |
| Import/include maps | Python, JavaScript/TypeScript, Java/Kotlin, Go, C/C++, Rust, C# (conservative) |
| HTTP API | FastAPI with bearer-token auth; see [Docker and API usage](docs/deployment.md) |
| MCP tools | Optional server for AI assistants; see [MCP setup](docs/mcp-setup.md) |
| Grounded answers | Optional, OpenAI-compatible providers; see [LLM providers](docs/llm-providers.md) |
| Dashboard | React/Vite development frontend |
| Hardened container | Non-root, dropped capabilities, read-only filesystem, runtime-injected token |

## Architecture

![RepoPilot architecture: safe local indexing, SQLite FTS5, optional interfaces, and line-addressable source evidence](docs/architecture.svg)

Details: [architecture](docs/architecture.md) and the [threat model](docs/threat-model.md).

## Running the API and dashboard

The supported way to run the HTTP API is Docker Compose with a token injected at runtime. Setup, authentication and request examples are in [docs/deployment.md](docs/deployment.md). Every `/api/*` route requires `Authorization: Bearer <token>`; this is a single shared local token, not a multi-user identity system.

The dashboard is a development frontend; Compose does not serve it. From `apps/web`:

```bash
npm ci
npm run dev
```

Open the URL Vite prints. Enter the token in the **Local API token** password field; it is provided at runtime and is not hard-coded in the frontend.

## Development

Install the development extras (use a virtual environment):

```bash
python -m pip install -e ".[dev]"
```

Run these from the repository root:

```bash
python -m pytest
python -m ruff check .
python -m mypy src/repopilot
python -m compileall -q src
PYTHONPATH=src python evals/run_eval.py
python evals/run_ground_truth.py --root .
```

Frontend checks:

```bash
cd apps/web
npm ci
npm audit --audit-level=moderate
npm run build
```

The CI workflow runs the configured checks on Python 3.11 and 3.12, builds the frontend and Docker image, and verifies that the optional MCP server imports. Check the live workflow for the exact run result rather than relying on a README statement.

The ground-truth evaluator is a separate, small source-level check for Recall@5, MRR@5, symbol-range accuracy, citation line correctness, and unsupported-query abstention. See [docs/evaluation.md](docs/evaluation.md) and [docs/validation_report.md](docs/validation_report.md) for definitions, commands, and the latest recorded run.

## Project status

RepoPilot is an **MVP** for local development and evaluation. Retrieval quality is checked by offline regression suites (a 51-query lexical benchmark and a 41-case multi-repository evidence benchmark). These are regression checks, not proof of production accuracy, and the cases still need independent review. Methodology, results and caveats: [evaluation](docs/evaluation.md), [evaluation audit](docs/evaluation_audit.md) and [issue #33](https://github.com/vankudothuadhinaik/RepoPilot/issues/33).

### Current limitations

RepoPilot is intentionally scoped as an MVP. The following are **not implemented**:

- Semantic embeddings or reranking.
- Complete compiler-level call graphs or language-server-grade parsing.
- Background jobs and distributed indexing.
- Cloud repository import or patch application.
- Repository command execution.
- Multi-user tenancy, production identity/authorization, and role-based access.
- Built-in rate limiting or a hosted production security posture.

Repository content must be treated as untrusted input. Secret-path exclusions reduce exposure but cannot detect every credential. The API is intended for loopback use; bearer authentication does not replace TLS, rate limiting, identity, roles, or an environment-specific security review for hosted use.

## Documentation

| Document | Purpose |
| --- | --- |
| [Architecture](docs/architecture.md) | Components, data flow, and design boundaries |
| [Docker, auth and API usage](docs/deployment.md) | Compose workflow, bearer token, request examples |
| [API reference](docs/api.md) | Routes, request/response schemas, authentication |
| [Threat model](docs/threat-model.md) | Assets, trust boundaries, threats, and residual risk |
| [Security policy](SECURITY.md) | Vulnerability reporting and security expectations |
| [Evaluation methodology](docs/evaluation.md) | Benchmark scope, metrics, evidence table, and next steps |
| [MCP setup](docs/mcp-setup.md) | Optional MCP server configuration |
| [LLM providers](docs/llm-providers.md) | Optional grounded-answer provider configuration |
| [Quality tooling](docs/quality-tools.md) | Development quality and CI tools |
| [Troubleshooting](docs/troubleshooting.md) | Common local runtime issues |
| [Contributing](CONTRIBUTING.md) | Contribution workflow |

## License

MIT. See [LICENSE](LICENSE).
