from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SENSITIVE_FIELDS = {
    "expected_path",
    "expected_symbol",
    "expected_start_line",
    "expected_end_line",
    "expected_fact",
    "expected_fact_anchor",
    "category",
    "symbol_range_valid",
}


def load_blind_cases(root: Path = ROOT) -> list[dict[str, str]]:
    """Load only question, repository and pinned source provenance for blind review."""
    single = json.loads((root / "evals/datasets/ground_truth.json").read_text(encoding="utf-8"))
    multi = json.loads((root / "evals/datasets/ground_truth_multirepo.json").read_text(encoding="utf-8"))
    repositories = {item["id"]: item for item in multi["repositories"]}
    cases: list[dict[str, str]] = []

    for question in single["questions"]:
        cases.append({
            "id": f"single:{question['id']}",
            "repository": "RepoPilot",
            "upstream": "https://github.com/vankudothuadhinaik/RepoPilot",
            "revision": question["source_revision"],
            "query": question.get("query") or "".join(
                chr(codepoint) for codepoint in question.get("query_codepoints", [])
            ),
        })

    for question in multi["questions"]:
        repository = repositories[question["repository"]]
        cases.append({
            "id": f"multi:{question['id']}",
            "repository": question["repository"],
            "upstream": repository["upstream"],
            "revision": repository["commit"],
            "query": question.get("query") or "".join(
                chr(codepoint) for codepoint in question.get("query_codepoints", [])
            ),
        })

    ids = [case["id"] for case in cases]
    if len(cases) != 56 or len(ids) != len(set(ids)):
        raise ValueError("Expected 56 uniquely identified review cases")
    if any(not case["query"] or len(case["revision"]) != 40 for case in cases):
        raise ValueError("Each review case must have a question and full pinned revision")
    return cases


def render_packet(cases: list[dict[str, str]]) -> str:
    """Render a blind review form without any expected labels or facts."""
    lines = [
        "# RepoPilot blind evaluation review packet",
        "",
        "> **Reviewer instruction:** Complete and save this packet before viewing the benchmark datasets, audit, or expected labels. Review each exact source revision. This packet intentionally omits expected paths, symbols, line ranges, facts, categories, and abstention labels.",
        "",
        "For each case, independently decide whether the query is answerable from the specified repository revision. If answerable, record the repository-relative file and smallest source range that supports a concise answer. If unsupported or ambiguous, record that judgment and explain why. Record whether the evidence supports the complete answer, not only a matching keyword.",
        "",
        "After all decisions are frozen, compare them with the maintainer labels using [the review guide](evaluation-review-guide.md). Do not change this packet to add the expected labels.",
        "",
        "**Reviewer:** ____________________  **Date (UTC):** ____________________",
        "",
        f"Cases: {len(cases)} (15 single-repository, 41 multi-repository).",
        "",
        "| Case | Pinned source | Query | Independent result: answerable / abstain / ambiguous | Supporting path and smallest line range, or reason for abstention | Does evidence support the complete answer? |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for case in cases:
        revision_url = f"{case['upstream']}/tree/{case['revision']}"
        query = case["query"].replace("|", "\\|").replace("\n", " ")
        lines.append(
            f"| {case['id']} | [{case['repository']}@{case['revision'][:12]}]({revision_url}) "
            f"| {query} |  |  |  |"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "docs" / "evaluation-review-packet.md",
    )
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_packet(load_blind_cases()), encoding="utf-8")
    print(f"Wrote {args.output} ({len(load_blind_cases())} blind cases)")


if __name__ == "__main__":
    main()
