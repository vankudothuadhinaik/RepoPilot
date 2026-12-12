# Evaluation

Run the deterministic smoke check and synthetic retrieval benchmark:

```bash
python evals/run_eval.py
```

The run combines:
- A three-case wiring smoke test.
- A 51-case synthetic retrieval benchmark spanning three fixture repositories and 17 hand-authored source files: 46 positive path-retrieval queries and five negative/abstention queries.

The benchmark reports Recall@5, Recall@10, MRR@10, and abstention accuracy, plus per-query expected path and rank. CI uploads the full JSON report as a commit-specific artifact named `repopilot-retrieval-benchmark-py<version>-<sha>` for each Python matrix version for 30 days.

**Interpretation boundary:** the fixture content and queries are intentionally curated to verify deterministic lexical retrieval behavior. This is not a representative real-world corpus, a semantic retrieval benchmark, an LLM answer-quality evaluation, or a security certification. Do not present these metrics as production accuracy.

## Reviewed ground-truth check

Run the API-level source-grounded check from the repository root:

```bash
python evals/run_ground_truth.py --root .
```

The question set is [`evals/datasets/ground_truth.json`](../evals/datasets/ground_truth.json). It contains 15 reviewed questions: 13 positive cases spanning API evidence selection, symbol/import indexing, SQLite retrieval and memory persistence, filesystem safety, and provider-response validation, plus two encoded negative queries. Each positive case specifies an expected file, Python symbol, and independently checked source range. Negative query text is encoded so the dataset cannot accidentally index the literal query as evidence.

The evaluator materializes a separate temporary corpus for every distinct per-question `source_revision` using `git archive`, and fails if any full revision is unavailable. It removes the dataset, audit report, external fixture corpora, and generated evaluation artifacts before registering each snapshot through the real API. CI fetches full Git history so these revisions are available. This prevents the evaluator from retrieving its own query/label file, audit narrative, or bundled fixtures as evidence. It reports Recall@5, Recall@1, MRR@5, exact symbol-range accuracy, citation line correctness, unsupported-query abstention, and per-category accuracy. It checks cited line contents against the copied source, not merely whether a citation-shaped string exists. The live provider remains mocked for this deterministic test; provider-backed answer quality is measured separately in the opt-in evaluation.

CI also runs `PYTHONPATH=src python evals/benchmark_repository.py .` against the checked-out RepoPilot repository. It records file count/bytes, scan and persistence durations, unchanged-tree incremental timings, fixed-query search median/p95, database size, and Python-tracked peak allocations. The JSON report is uploaded as `repopilot-repository-benchmark-py<version>-<sha>` for each Python matrix version for 30 days. This provides a reproducible baseline for this repository on the CI runner, not a multi-size or representative external-corpus benchmark. Run it on another repository with `PYTHONPATH=src python evals/benchmark_repository.py /path/to/repo --output report.json`.

Before a broader release claim, add a reviewed and independently authored question set from multiple real-but-permitted repositories and measure:
- Recall@k and MRR for evidence retrieval.
- Citation/path correctness and citation line validity.
- Unsupported claim and abstention rates for each configured LLM provider.
- Index duration, query latency, and memory use on small/medium/large repositories.
- Incremental re-index correctness, including parser-version invalidation.
- Secret exclusion and malicious repository instruction handling.
- Comparison of keyword retrieval against any later hybrid or embedding implementation.

Publish the raw results and methodology, including corpus provenance and limitations. Never invent or extrapolate a score from the synthetic benchmark.

## Multi-repository performance runs

To compare multiple local repositories with the same methodology, run:

```bash
PYTHONPATH=src python evals/benchmark_matrix.py /path/to/repo-small /path/to/repo-medium /path/to/repo-large --output benchmark-matrix.json
```

The matrix runner records each repository's file count/bytes, first scan and persistence time, unchanged incremental scan/persistence time, fixed-query median/p95 latency, database size, scan errors, and Python-tracked peak allocations. Choose repositories that you are authorized to inspect and record their provenance and machine/runtime details when publishing results. The tool does not assign size categories automatically; label categories only when the file counts/bytes and selection criteria are disclosed.

This expands the repeatable measurement workflow but does not itself supply an independently curated retrieval-question set, run an external corpus, or measure semantic citation correctness. Those require separate datasets and, for LLM metrics, controlled provider runs.


## Optional live provider evaluation

See [live provider evaluation](live-provider-evaluation.md) for the opt-in provider-backed run, report fields, secret handling, and interpretation limits. This evaluation is intentionally not required for ordinary CI because it requires a paid/external provider and repository source may be sent to that provider. Offline tests remain the deterministic baseline.

## Identifier-aware lexical ranking

The synthetic suite includes an identifier regression for `auth_token`: FTS tokenization splits identifier punctuation into searchable terms, and a bounded exact path-token boost ranks the matching implementation file above generic documentation with the same terms. The SQLite FTS path and the fallback search path use the same query-token and path-ranking policy. Punctuation-only queries return no results instead of matching every file.

This remains lexical ranking, not semantic retrieval. Review the per-query ranks in the benchmark artifact rather than treating a passing threshold as proof of broad real-world performance. The reviewed source-ground-truth set checks 13 positive questions across five implementation modules plus two unsupported queries; it is deliberately offline and does not spend provider credits. Its scope is still this repository, not an independently sampled external corpus. Provider behavior belongs to the opt-in live-provider evaluation.


## Sharing benchmark matrices safely

The matrix runner records a repository commit when available, making measurements easier to reproduce against a pinned revision. It also supports path redaction for reports that may be shared:

```bash
PYTHONPATH=src python evals/benchmark_matrix.py /path/to/repo-small /path/to/repo-medium /path/to/repo-large --redact-paths --output benchmark-matrix.json
```

Path redaction replaces absolute repository roots with `<redacted>`; it does not anonymize repository names or guarantee that every report field is safe to publish. Review output before sharing it, especially for private repository names, source-derived metadata, and scan errors. Commit identifiers and runtime measurements should be retained when reproducibility matters. A redacted report is not a substitute for permission to inspect the repositories.


## Multi-repository source-grounded evaluation

Run the pinned multi-repository evaluation locally:

```bash
PYTHONPATH=src python evals/run_multirepo_ground_truth.py --root . --output multirepo_ground_truth_results.json
```

The versioned dataset `evals/datasets/ground_truth_multirepo.json` contains 41 cases (31 positive expected-source-range cases and 10 unsupported queries) across RepoPilot and recorded source snapshots from DataPulse-Analytics, HealthStream-ETL, and low-latency-matching-engine. The snapshot commit IDs and upstream URLs are recorded in the dataset and copied into the report. By default, the evaluator materializes RepoPilot from the exact recorded Git revision using `git archive`; it fails if that revision is unavailable. Use `--use-checkout` only when explicitly evaluating proposed worktree changes. The evaluator registers each corpus separately, excludes the dataset, audit report, and fixture directory from the RepoPilot corpus, checks source-line snippets against the indexed snapshot, and reports Recall@1/5, MRR@5, citation-range validity, optional symbol-range accuracy, unsupported-query abstention, category breakdowns, and per-case outcomes. CI publishes the JSON report for 30 days.

**Review status:** this is a maintainer-authored evaluation set with source-range checks; the dataset explicitly records that independent second-person review is still pending. Do not call it independently reviewed until another reviewer verifies the questions and expected ranges. It also does not prove semantic entailment, represent all codebases, or replace a live-provider evaluation. The offline evaluator calls no external LLM provider and does not need API credentials.


## Pinned multi-repository performance matrix

CI also benchmarks the three external source snapshots with the same local indexing and fixed-query methodology:

```bash
PYTHONPATH=src python evals/benchmark_matrix.py \
  evals/corpora/datapulse evals/corpora/healthstream evals/corpora/matching-engine \
  --redact-paths \
  --source-revision datapulse=d2e80f7e737823bd349de76b421cdbf7d3a352d1 \
  --source-revision healthstream=c276139ca273be09c6f177b4a25b420766cade16 \
  --source-revision matching-engine=fdda1c07e75f7ab87b33a74a60a5eb04e99ac7b1 \
  --output multi_repository_benchmark_matrix.json
```

The report records the pinned upstream source revision for each snapshot, file count/bytes, first and unchanged incremental scan/persistence durations, fixed-query median/p95 latency, database size, scan errors, and Python-tracked peak allocations. CI publishes the path-redacted JSON artifact for 30 days. These are small, selected repository snapshots measured on the CI runner; timings are environment-dependent and do not establish performance across all repository sizes.

## Evidence and verification summary

This section separates automated checks from claims the project does **not** make.

| Evidence source | What it establishes | What it does not establish |
| --- | --- | --- |
| GitHub Actions CI | The configured lint, type-check, test, compile, synthetic evaluation, repository benchmark, frontend build, Docker/Compose validation and container API smoke test, and optional MCP import jobs pass for the tested commit when the workflow is green. | External security certification or production readiness. |
| Synthetic retrieval evaluations | Two distinct offline suites are configured: a lexical benchmark with 51 queries (46 positive, five negative) across three fixture repositories and 17 synthetic source files, and a multi-repository evidence benchmark with 41 cases (31 positive, 10 unsupported) across four pinned source snapshots. | Performance on representative repositories, semantic retrieval quality, or answer quality from an LLM. The maintainer-authored cases still need independent review. |
| Docker smoke test | The built image starts in CI, readiness responds, unauthenticated API access returns 401, and token-authenticated repository listing returns 200; Compose configuration is parsed. | A clean Doppler-driven Windows deployment, persistence/restart verification, or external penetration testing. |
| Authentication checks | API routes under `/api/*` use a shared bearer token; health endpoints are public. | Multi-user identity, roles, per-user authorization, rate limiting, or transport security outside loopback. |

**Latest repository CI:** the current default-branch commit passed [CI run 48364891693](https://github.com/vankudothuadhinaik/RepoPilot/actions/runs/48364891693). The [workflow page](https://github.com/vankudothuadhinaik/RepoPilot/actions/workflows/ci.yml) shows the exact commit, matrix jobs, benchmark artifacts, and reports.

CI publishes the synthetic retrieval report as `repopilot-retrieval-benchmark-py<version>-<commit-sha>` and a checked-out-repository performance baseline as `repopilot-repository-benchmark-py<version>-<commit-sha>`, separately for Python 3.11 and 3.12, both for 30 days. The report includes Recall@5, Recall@10, MRR@10, abstention accuracy, and per-query expected paths/ranks. Run the same evaluation locally with:

```bash
PYTHONPATH=src python evals/run_eval.py
```

Run a local repository performance baseline with `PYTHONPATH=src python evals/benchmark_repository.py /path/to/repo --output report.json`, or compare multiple authorized local repositories with `PYTHONPATH=src python evals/benchmark_matrix.py /path/to/repo-small /path/to/repo-medium /path/to/repo-large --output benchmark-matrix.json`. See [docs/evaluation.md](docs/evaluation.md) for methodology and limitations. For the optional live-provider evaluation and its strict limitations, see [docs/live-provider-evaluation.md](docs/live-provider-evaluation.md). No benchmark score is claimed here because scores should be read from the report generated for a specific commit.

## Multi-repository evaluation status

The offline multi-repository evaluation uses 41 maintainer-authored cases (31 positive, 10 unsupported) across RepoPilot plus three recorded external source snapshots. Its dataset records provenance and commit IDs; the evaluator materializes the recorded RepoPilot Git revision by default and fails if it is unavailable. Pass `--use-checkout` only to explicitly evaluate proposed worktree changes. CI publishes per-case results as an artifact. Expected source ranges are checked automatically, but independent second-person review remains pending. Automated retrieval and citation checks do not establish semantic claim entailment; live provider evaluation remains opt-in and depends on available provider credits. See [the evaluation audit](docs/evaluation_audit.md) for the case-by-case review and provenance limits.


## Adversarial regression coverage

Run the focused offline regressions (all provider requests are mocked):

```bash
python -m pytest tests/test_llm.py tests/test_provider_eval.py tests/test_multirepo_ground_truth.py
```

| Risk / case | Regression coverage | Limit |
| --- | --- | --- |
| Repository prompt injection | `test_llm_skips_provider_for_explicit_instruction_like_repository_text` checks instruction override and secret-exfiltration phrases before any outbound request; additional high-signal exfiltration verbs and a benign security-text control are included. | This is a narrow phrase heuristic. Novel, encoded, or obfuscated instructions may evade it; it is not a general injection detector. |
| Unsupported or ambiguous query | Pinned ground-truth negatives require no evidence and an explicit abstention. The provider scorer accepts only the API's canonical abstention message, with no evidence or citations. | The curated negatives are small and cannot establish general abstention behavior. |
| Malformed provider response | Tests cover invalid JSON, malformed shapes/content types, oversized bodies, and timeouts using mocked responses. | No live provider was contacted by these tests. |
| Invalid or unsupported citation | Tests reject unknown/malformed citation tokens, source-line mismatches, traversal and symlink escapes, citations to evidence omitted from the prompt, and unquoted/uncited claims. | Structural checks cannot prove semantic entailment of arbitrary natural-language claims. |

The scorer fix prevents a response containing an arbitrary unsupported guess from
passing merely because it sets `abstained=true` and omits citations. The API now
uses one shared fixed abstention message, and the evaluator requires that exact
message alongside an empty evidence list. This improves the integrity of the
curated offline score; it does not create a semantic correctness guarantee.
