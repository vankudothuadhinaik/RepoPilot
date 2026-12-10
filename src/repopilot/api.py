from __future__ import annotations

import hmac
import json
import os
import re
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field

from repopilot.demo import (
    LANDING_PAGE,
    LANDING_PAGE_HEADERS,
    demo_mode,
    is_allowed_demo_request,
    seed_demo_repositories,
)
from repopilot.indexer import index_repository
from repopilot.llm import generate_grounded_answer
from repopilot.store import Store


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    if demo_mode():
        seed_demo_repositories(store)
    yield


app = FastAPI(
    title="RepoPilot API",
    version="0.1.0",
    description="Local-first, evidence-grounded repository intelligence API.",
    lifespan=lifespan,
)
store = Store()

@app.middleware("http")
async def require_api_token(request: Request, call_next: Any) -> Any:
    """Require a bearer token for every API route."""
    expected = os.getenv("REP_PILOT_API_TOKEN", "").strip()
    if request.url.path == "/api" or request.url.path.startswith("/api/"):
        if demo_mode():
            # Public demo: read-only, no token. Mutating routes are refused outright.
            if is_allowed_demo_request(request.method, request.url.path):
                return await call_next(request)
            return JSONResponse(
                status_code=403,
                content={"detail": "This operation is disabled in the read-only public demo"},
            )
        authorization = request.headers.get("authorization", "")
        scheme, _, supplied = authorization.partition(" ")
        if not expected or scheme.lower() != "bearer" or not supplied or not hmac.compare_digest(supplied, expected):
            return JSONResponse(
                status_code=401,
                content={"detail": "Missing or invalid bearer token"},
                headers={"WWW-Authenticate": "Bearer"},
            )
    return await call_next(request)



class RegisterRepository(BaseModel):
    path: str = Field(min_length=1, max_length=4096)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    limit: int = Field(default=8, ge=1, le=20)
    language: str | None = Field(default=None, min_length=1, max_length=40, pattern="^[A-Za-z0-9_+#.-]+$")
    path_prefix: str | None = Field(default=None, max_length=1024)


class MemoryCreate(BaseModel):
    type: str = Field(min_length=1, max_length=40)
    summary: str = Field(min_length=1, max_length=4000)
    evidence: list[str] = Field(default_factory=list, max_length=30)
    status: str = Field(default="proposed", pattern="^(proposed|verified|superseded|rejected)$")


class MemoryUpdate(BaseModel):
    summary: str | None = Field(default=None, max_length=4000)
    status: str | None = Field(default=None, pattern="^(proposed|verified|superseded|rejected)$")


@app.get("/", include_in_schema=False)
def landing_page() -> HTMLResponse:
    if not demo_mode():
        raise HTTPException(status_code=404, detail="Not Found")
    return HTMLResponse(LANDING_PAGE, headers=LANDING_PAGE_HEADERS)


@app.get("/health/live")
def live() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/ready")
def ready() -> dict[str, Any]:
    try:
        return {"status": "ready", "repositories": len(store.list_repositories())}
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Storage unavailable") from exc


@app.get("/api/repos")
def list_repositories() -> list[dict[str, Any]]:
    repos = store.list_repositories()
    for repo in repos:
        repo["errors"] = json.loads(repo.pop("errors_json", "[]"))
    return repos


@app.post("/api/repos", status_code=201)
def register_repository(payload: RegisterRepository) -> dict[str, Any]:
    try:
        indexed = index_repository(
            payload.path,
            store.file_hashes(payload.path),
            store.parser_version_for_root(payload.path),
        )
        repo = store.index(indexed)
        repo["errors"] = json.loads(repo.pop("errors_json", "[]"))
        repo["coverage"] = {**indexed["coverage"], "symbols_found": repo["symbol_count"]}
        return repo
    except (ValueError, OSError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def require_repo(repo_id: str) -> dict[str, Any]:
    repo = store.repository(repo_id)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    return repo


@app.get("/api/repos/{repo_id}")
def repository_detail(repo_id: str) -> dict[str, Any]:
    repo = require_repo(repo_id)
    repo["errors"] = json.loads(repo.pop("errors_json", "[]"))
    return repo


@app.post("/api/repos/{repo_id}/index")
def reindex_repository(repo_id: str) -> dict[str, Any]:
    repo = require_repo(repo_id)
    try:
        indexed = index_repository(
            repo["root_path"],
            store.file_hashes(repo["root_path"]),
            repo.get("parser_version"),
        )
        result = store.index(indexed)
        result["coverage"] = {**indexed["coverage"], "symbols_found": result["symbol_count"]}
        result["errors"] = json.loads(result.pop("errors_json", "[]"))
        return result
    except (ValueError, OSError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/repos/{repo_id}/search")
def search_repository(repo_id: str, payload: AskRequest) -> dict[str, Any]:
    require_repo(repo_id)
    results = store.search(repo_id, payload.question, payload.limit, payload.language, payload.path_prefix)
    return {"query": payload.question, "results": results, "result_count": len(results)}


@app.post("/api/repos/{repo_id}/ask")
def ask_repository(repo_id: str, payload: AskRequest) -> dict[str, Any]:
    require_repo(repo_id)
    results = store.search(repo_id, payload.question, payload.limit, payload.language, payload.path_prefix)
    if not results:
        return {
            "answer": "I couldn't verify an answer from the indexed repository. Try a more specific identifier or re-index the current checkout.",
            "evidence": [], "abstained": True,
        }
    evidence = []
    for item in results:
        file_data = store.get_file(repo_id, item["path"])
        if not file_data:
            continue
        lines = file_data["content"].splitlines()
        if not lines:
            continue
        # Evidence must contain a query-specific match. Never cite an arbitrary file
        # prefix merely because retrieval returned that file.
        stopwords = {
            "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
            "for", "from", "how", "in", "is", "it", "of", "on", "or", "that",
            "the", "this", "to", "what", "when", "where", "which", "who", "why",
            "with", "you", "your", "show", "find", "explain", "tell", "about",
        }
        terms = list(dict.fromkeys(
            term.casefold() for term in re.findall(r"[A-Za-z0-9_./:-]+", payload.question)
            if len(term) >= 2 and term.casefold() not in stopwords
        ))
        if not terms:
            continue

        def matches_term(line: str, term: str) -> bool:
            if term.isalnum() or "_" in term:
                return re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", line.casefold()) is not None
            return term in line.casefold()

        line_scores = [
            sum(matches_term(line, term) for term in terms)
            for line in lines
        ]
        if not any(line_scores):
            continue

        # Pick the best bounded contiguous window instead of joining the first and
        # last keyword hit, which can accidentally cite unrelated intervening code.
        window_size = min(8, len(lines))
        best_start = max(
            range(len(lines) - window_size + 1),
            key=lambda offset: (sum(line_scores[offset:offset + window_size]), -offset),
        )
        start_line = best_start + 1
        end_line = min(len(lines), start_line + window_size - 1)
        context_start = max(1, start_line - 2)
        context_end = min(len(lines), end_line + 2)
        snippet = "\n".join(
            f"{line_number}: {lines[line_number - 1]}"
            for line_number in range(context_start, context_end + 1)
        )
        evidence.append({
            "path": item["path"], "language": item["language"],
            "start_line": context_start, "end_line": context_end,
            "snippet": snippet, "sha256": file_data["sha256"],
            "indexed_commit": require_repo(repo_id).get("indexed_commit"),
        })
    if not evidence:
        return {
            "answer": (
                "I couldn't verify an answer from query-matched repository evidence. "
                "Try a more specific identifier or re-index the current checkout."
            ),
            "evidence": [],
            "abstained": True,
            "mode": "retrieval_only",
        }

    return compose_answer(payload.question, evidence)


def compose_answer(question: str, evidence: list[dict[str, Any]]) -> dict[str, Any]:
    if demo_mode():
        # The public demo never calls an external LLM provider, so visitors cannot spend credits.
        return {
            "answer": "Matching evidence from the indexed repository is shown below. AI answers are disabled in the public demo.",
            "evidence": evidence,
            "abstained": False,
            "mode": "retrieval_only",
        }
    generated_answer = generate_grounded_answer(question, evidence)
    if generated_answer:
        answer = generated_answer
        mode = "llm"
    else:
        answer = (
            "A cited AI answer could not be generated or did not pass citation validation. "
            "The retrieved repository evidence is shown below."
        )
        mode = "retrieval_only"
    return {
        "answer": answer,
        "evidence": evidence,
        "abstained": len(evidence) == 0,
        "mode": mode,
    }


@app.get("/api/repos/{repo_id}/symbols")
def symbols(repo_id: str, q: str | None = None, limit: int = Query(50, ge=1, le=200)) -> list[dict[str, Any]]:
    require_repo(repo_id)
    return store.symbols(repo_id, q, limit)


@app.get("/api/repos/{repo_id}/graph")
def graph(repo_id: str, limit: int = Query(100, ge=1, le=500)) -> dict[str, Any]:
    require_repo(repo_id)
    return store.graph(repo_id, limit)


@app.get("/api/repos/{repo_id}/files/{file_path:path}")
def get_file(repo_id: str, file_path: str) -> dict[str, Any]:
    require_repo(repo_id)
    normalized = Path(file_path)
    if normalized.is_absolute() or ".." in normalized.parts or "\\" in file_path:
        raise HTTPException(status_code=400, detail="Invalid repository-relative path")
    result = store.get_file(repo_id, normalized.as_posix())
    if not result:
        raise HTTPException(status_code=404, detail="Indexed file not found")
    return result


@app.get("/api/repos/{repo_id}/memories")
def list_memories(repo_id: str) -> list[dict[str, Any]]:
    require_repo(repo_id)
    return store.list_memories(repo_id)


@app.post("/api/repos/{repo_id}/memories", status_code=201)
def create_memory(repo_id: str, payload: MemoryCreate) -> dict[str, Any]:
    require_repo(repo_id)
    try:
        return store.create_memory(repo_id, payload.type, payload.summary, payload.evidence, payload.status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.patch("/api/memories/{memory_id}")
def update_memory(memory_id: str, payload: MemoryUpdate) -> dict[str, Any]:
    try:
        result = store.update_memory(memory_id, payload.summary, payload.status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if not result:
        raise HTTPException(status_code=404, detail="Memory not found")
    return result


@app.delete("/api/memories/{memory_id}", status_code=204)
def delete_memory(memory_id: str) -> None:
    if not store.delete_memory(memory_id):
        raise HTTPException(status_code=404, detail="Memory not found")


@app.delete("/api/repos/{repo_id}", status_code=204)
def delete_repository(repo_id: str) -> None:
    if not store.delete_repository(repo_id):
        raise HTTPException(status_code=404, detail="Repository not found")
