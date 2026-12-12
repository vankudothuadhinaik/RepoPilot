from evals.create_review_packet import SENSITIVE_FIELDS, load_blind_cases, render_packet


def test_review_packet_has_all_cases_without_expected_labels():
    cases = load_blind_cases()
    packet = render_packet(cases)

    assert len(cases) == 56
    assert "answerable / abstain / ambiguous" in packet
    assert "expected paths, symbols, line ranges, facts, categories, and abstention labels" in packet
    assert len({case["id"] for case in cases}) == 56
    assert all(set(case).isdisjoint(SENSITIVE_FIELDS) for case in cases)
    assert all(len(case["revision"]) == 40 and case["query"] for case in cases)


def test_review_packet_does_not_leak_expected_paths_or_facts():
    cases = load_blind_cases()
    packet = render_packet(cases)
    for case in cases:
        assert case["id"] in packet
        assert case["query"] in packet

    # Spot-check labels from the two datasets that must remain hidden.
    assert "Bearer-token middleware protects API routes." not in packet
    assert "src/repopilot/api.py" not in packet
    assert "backend/app/main.py:33" not in packet
