"""Read-only public demo support: startup seeding, request policy and a search page.

Demo mode is opt-in (``REP_PILOT_DEMO_MODE=true``). It exposes only read operations
over repositories the operator indexed at startup, so no bearer token is needed and
visitors cannot register paths, re-index, write memories or delete anything.
"""

from __future__ import annotations

import logging
import os
import re
from typing import Any

from repopilot.indexer import index_repository

logger = logging.getLogger("repopilot.demo")

DEMO_MODE_ENV = "REP_PILOT_DEMO_MODE"
DEMO_PATHS_ENV = "REP_PILOT_DEMO_PATHS"
_READ_ONLY_POST = re.compile(r"^/api/repos/[^/]+/(search|ask)$")

LANDING_PAGE_HEADERS = {
    "Content-Security-Policy": (
        "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
        "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
    ),
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
}


def demo_mode() -> bool:
    return os.getenv(DEMO_MODE_ENV, "").strip().lower() in {"1", "true", "yes", "on"}


def demo_paths() -> list[str]:
    return [part.strip() for part in os.getenv(DEMO_PATHS_ENV, "").split(",") if part.strip()]


def is_allowed_demo_request(method: str, path: str) -> bool:
    """Allow reads, plus the two read-only POST routes (search and ask)."""
    if method in {"GET", "HEAD"}:
        return True
    return method == "POST" and _READ_ONLY_POST.match(path) is not None


def seed_demo_repositories(store: Any) -> list[str]:
    """Index each configured demo path; a failing path is logged, not fatal."""
    indexed: list[str] = []
    for path in demo_paths():
        try:
            repo = store.index(
                index_repository(
                    path, store.file_hashes(path), store.parser_version_for_root(path)
                )
            )
            indexed.append(repo["name"])
            logger.info("indexed demo repository %s (%s files)", repo["name"], repo["file_count"])
        except (ValueError, OSError) as exc:
            logger.error("could not index demo path %s: %s", path, exc)
    return indexed


LANDING_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RepoPilot live demo</title>
<style>
  :root { color-scheme: light dark; --fg:#1f2328; --muted:#59636e; --bg:#fff; --card:#f6f8fa;
          --line:#d1d9e0; --accent:#0969da; --mark:#fff8c5; }
  @media (prefers-color-scheme: dark) {
    :root { --fg:#e6edf3; --muted:#9198a1; --bg:#0d1117; --card:#151b23; --line:#3d444d;
            --accent:#4493f8; --mark:#4d4100; } }
  * { box-sizing: border-box; }
  body { margin:0; font:16px/1.5 system-ui,sans-serif; color:var(--fg); background:var(--bg); }
  main { max-width: 860px; margin: 0 auto; padding: 32px 20px 64px; }
  h1 { margin:0 0 4px; font-size: 28px; }
  p.lead { margin:0 0 20px; color:var(--muted); }
  form { display:flex; gap:8px; flex-wrap:wrap; margin-bottom:12px; }
  input[type=text] { flex:1 1 260px; padding:10px 12px; font:inherit; color:inherit;
          background:var(--card); border:1px solid var(--line); border-radius:6px; }
  select, button { padding:10px 14px; font:inherit; border-radius:6px; border:1px solid var(--line);
          background:var(--card); color:inherit; }
  button.primary { background:var(--accent); border-color:var(--accent); color:#fff; cursor:pointer; }
  .chips { display:flex; gap:8px; flex-wrap:wrap; margin-bottom:20px; font-size:14px; }
  .chips button { padding:4px 10px; cursor:pointer; border-radius:999px; }
  .chips button:disabled { cursor:not-allowed; opacity:.6; }
  .card { border:1px solid var(--line); background:var(--card); border-radius:8px; margin:12px 0; overflow:hidden; }
  .card header { padding:8px 12px; border-bottom:1px solid var(--line); font:600 14px ui-monospace,monospace; }
  .card header span { color:var(--muted); font-weight:400; }
  pre { margin:0; padding:12px; overflow:auto; font:13px/1.5 ui-monospace,monospace; white-space:pre-wrap; }
  mark { background:var(--mark); color:inherit; padding:0 2px; }
  .note { color:var(--muted); font-size:14px; }
  footer { margin-top:32px; color:var(--muted); font-size:14px; }
  a { color:var(--accent); }
</style>
</head>
<body>
<main>
  <h1>RepoPilot live demo</h1>
  <p class="lead">Search a real codebase and get results with file paths and line ranges. This demo is read-only: it searches RepoPilot's own source and a small sample project.</p>
  <form id="f">
    <input id="q" type="text" placeholder="Try: index_repository" autocomplete="off" required maxlength="200" aria-label="Search query">
    <select id="repo" aria-label="Repository"></select>
    <select id="mode" aria-label="Mode">
      <option value="search">Search files</option>
      <option value="ask">Show evidence</option>
    </select>
    <button class="primary" type="submit">Search</button>
  </form>
  <div class="chips" id="chips"></div>
  <p class="note" id="status" role="status"></p>
  <div id="out"></div>
  <footer>
    <a href="/docs">API docs</a> &middot;
    <a href="https://github.com/vankudothuadhinaik/RepoPilot">Source on GitHub</a> &middot;
    Free hosting: the first visit after a quiet period can take about a minute.
  </footer>
</main>
<script>
const $ = (id) => document.getElementById(id);
const out = $("out"), statusEl = $("status"), repoSel = $("repo");
const EXAMPLES = ["index_repository", "bearer token", "FTS5", "symbol extraction"];

function el(tag, text, cls) {
  const n = document.createElement(tag);
  if (text !== undefined) n.textContent = text;
  if (cls) n.className = cls;
  return n;
}
function highlighted(snippet) {
  // The API marks matches as [term]; render them as <mark> elements built with DOM calls only.
  const pre = el("pre");
  const parts = String(snippet).split(/(\\[[^\\]\\n]{1,80}\\])/g);
  for (const part of parts) {
    if (/^\\[[^\\]\\n]{1,80}\\]$/.test(part)) pre.appendChild(el("mark", part.slice(1, -1)));
    else pre.appendChild(document.createTextNode(part));
  }
  return pre;
}
function card(title, meta, body) {
  const c = el("div", undefined, "card");
  const h = el("header", title + " ");
  h.appendChild(el("span", meta));
  c.appendChild(h);
  c.appendChild(body);
  return c;
}
async function api(path, options) {
  const r = await fetch(path, options);
  if (!r.ok) throw new Error("Request failed (" + r.status + ")");
  return r.json();
}
async function run(query) {
  const repo = repoSel.value, mode = $("mode").value;
  out.replaceChildren();
  statusEl.textContent = "Searching\\u2026";
  try {
    const data = await api("/api/repos/" + encodeURIComponent(repo) + "/" + mode, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ question: query, limit: mode === "ask" ? 5 : 10 }),
    });
    if (mode === "search") {
      statusEl.textContent = data.result_count + " result(s) for \\u201c" + data.query + "\\u201d";
      for (const item of data.results) out.appendChild(card(item.path, item.language || "", highlighted(item.snippet)));
    } else {
      statusEl.textContent = data.abstained
        ? "No query-matched evidence found, so nothing is claimed."
        : data.evidence.length + " cited passage(s). AI answers are disabled in this demo.";
      for (const ev of data.evidence)
        out.appendChild(card(ev.path + ":" + ev.start_line + "\\u2013" + ev.end_line, "sha256 " + ev.sha256.slice(0, 12), el("pre", ev.snippet)));
    }
  } catch (err) {
    statusEl.textContent = err.message;
  }
}
$("f").addEventListener("submit", (e) => { e.preventDefault(); run($("q").value.trim()); });
for (const ex of EXAMPLES) {
  const b = el("button", ex);
  b.type = "button";
  b.addEventListener("click", () => { $("q").value = ex; run(ex); });
  $("chips").appendChild(b);
}
const sampleButton = el("button", "Try sample: greet");
sampleButton.type = "button";
sampleButton.disabled = true;
sampleButton.addEventListener("click", () => {
  const sample = Array.from(repoSel.options).find((option) =>
    option.textContent.startsWith("sample_repo ")
  );
  if (sample) repoSel.value = sample.value;
  $("q").value = "greet";
  run("greet");
});
$("chips").appendChild(sampleButton);
(async () => {
  try {
    const repos = await api("/api/repos");
    for (const r of repos) {
      const o = el("option", r.name + " (" + r.file_count + " files)");
      o.value = r.id;
      repoSel.appendChild(o);
    }
    sampleButton.disabled = !Array.from(repoSel.options).some((option) =>
      option.textContent.startsWith("sample_repo ")
    );
    statusEl.textContent = repos.length ? "" : "No repositories are indexed yet.";
  } catch (err) {
    statusEl.textContent = err.message;
  }
})();
</script>
</body>
</html>
"""
