# Independent evaluation review guide

**Status: review not completed.** This guide defines a handoff process; it does not count as an independent review or validate the existing labels.

RepoPilot currently has two maintainer-authored source-grounded datasets:

- `evals/datasets/ground_truth.json`: 15 cases, including 13 positive cases and 2 unsupported queries.
- `evals/datasets/ground_truth_multirepo.json`: 41 cases, including 31 positive cases and 10 unsupported queries across RepoPilot and three pinned repository snapshots.

## Prepare the blind packet

Generate the current 56-case packet before the reviewer sees expected labels:

```bash
python evals/create_review_packet.py
```

This writes `docs/evaluation-review-packet.md` with only case IDs, questions, and links to exact pinned source revisions, plus blank fields for independent judgments. The generator deliberately excludes expected facts, paths, symbols, ranges, categories, and abstention labels. Send the packet to the reviewer and ask them to save a completed copy before comparing it with the datasets.

## Review process

1. Select a reviewer who did not author the dataset labels. Record the reviewer's GitHub handle only with their agreement.
2. Check out the exact source revisions recorded in each case. Do not silently substitute a newer branch or working tree.
3. Give the reviewer a blind packet containing case IDs, questions, repository IDs, and source snapshots, but omit expected paths, symbols, evidence ranges, and expected abstention labels.
4. For each case, have the reviewer independently record the answerable fact or abstention decision, expected repository, supporting file and line range, and whether the evidence supports the complete claim.
5. After the independent answers are frozen, reveal the maintainer labels and compare them case by case. Mark each as `agree`, `label correction`, `ambiguous`, or `unresolved`; explain every disagreement.
6. Have the reviewer confirm any proposed label correction against the pinned source. Re-run the evaluator only after corrections are approved, and preserve the previous report for comparison.

## Review record

Store one row per case with these fields:

| Field | Record |
| --- | --- |
| Dataset and case ID | Dataset path and stable case identifier |
| Source revisions | Exact commit for every repository used |
| Independent result | Answer, abstention, repository, paths, and line ranges |
| Claim support | Whether every material answer claim is supported by the cited lines |
| Comparison | `agree`, `label correction`, `ambiguous`, or `unresolved` |
| Reviewer and date | Reviewer handle with consent and UTC review date |
| Notes | Rationale, disagreements, and follow-up issue if needed |

## Reporting rules

- Report the reviewed numerator and denominator separately for each dataset and category.
- Keep automated retrieval/citation validity separate from human semantic-support judgments.
- Do not describe the cases as independently reviewed until every case has a recorded independent result and disagreements have been adjudicated.
- Do not claim production retrieval accuracy or security from these synthetic cases.

The current automated evaluation checks retrieval rank, recorded source ranges, symbol spans where available, and unsupported-query abstention. It does not prove that an LLM's natural-language claim is semantically entailed by its citation.
