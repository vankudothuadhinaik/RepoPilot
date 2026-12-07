# RepoPilot release readiness

## Current repository status

- Current default-branch snapshot: [`4ba8db3e5bd1fe405341a0eadc6660f81b10b816`](https://github.com/vankudothuadhinaik/RepoPilot/commit/4ba8db3e5bd1fe405341a0eadc6660f81b10b816), including the prompt-boundary hardening in [PR #62](https://github.com/vankudothuadhinaik/RepoPilot/pull/62).
- The latest default-branch [CI run #47398584553](https://github.com/vankudothuadhinaik/RepoPilot/actions/runs/47398584553) and [CodeQL run #47398584489](https://github.com/vankudothuadhinaik/RepoPilot/actions/runs/47398584489) both completed successfully on this snapshot. CI published retrieval, multi-repository ground-truth, and repository-performance artifacts for Python 3.11 and 3.12.
- Free-provider CI support is merged in [PR #48](https://github.com/vankudothuadhinaik/RepoPilot/pull/48). Related merged work: [PR #45](https://github.com/vankudothuadhinaik/RepoPilot/pull/45), [PR #46](https://github.com/vankudothuadhinaik/RepoPilot/pull/46), and [PR #47](https://github.com/vankudothuadhinaik/RepoPilot/pull/47).

## Verified automated evaluation

- Reproduced locally on 2026-12-07 with Python 3.12.16 using the versioned datasets and recorded source revisions: single-repository 15/15 cases and multirepository 41/41 cases.
- Recorded single-repository metrics: Recall@1 12/13, Recall@5 13/13, MRR@5 0.9423, symbol/citation checks 13/13, unsupported abstention 2/2.
- Recorded multirepository metrics: Recall@1 29/31, Recall@5 31/31, MRR@5 0.9543, citation validity 31/31, symbol accuracy 13/13, unsupported abstention 10/10.
- The reports are deterministic regression evidence for these authored cases, not independent benchmark results. The multirepository report records dataset version 1 and SHA-256 `54f8365ec7fb1ebbf4c2483b42d80ba9177298d483e57fc0b8dae1ae80ac2cc0`.

## Live-provider evaluation

- Manual workflow run [#40947962027](https://github.com/vankudothuadhinaik/RepoPilot/actions/runs/40947962027) completed successfully and published the artifact `repopilot-live-provider-evaluation-841ff7a50511600f382d1f27ccebea13b8dd5f43-py3.11`.
- The workflow is configured to continue after a provider-evaluation command error, so a green workflow and artifact existence alone do **not** prove the evaluation passed. Inspect the artifact/report summary and record `status: completed` with `passed: true` before claiming a live-provider pass.
- The workflow supports an eligible free-tier Gemini API key through the `GEMINI_API_KEY` repository secret and remains compatible with OpenAI-compatible providers. Follow [the provider evaluation guide](live-provider-evaluation.md). Provider quotas and model availability are provider-controlled; do not enable paid billing.

## Remaining independent checks and limitations

- Independent second-person review of all 56 curated cases (15 single-repository and 41 multirepository) remains outstanding unless separately completed and recorded.
- Follow [the independent review guide](evaluation-review-guide.md) to create a blind review packet, record case-level judgments, and recalculate results after adjudication. The guide is a process, not proof that review has happened.
- These maintainer-authored checks and lexical/source-range metrics do not prove semantic entailment or production retrieval quality.
- No external penetration test or independent production security assessment is claimed.
