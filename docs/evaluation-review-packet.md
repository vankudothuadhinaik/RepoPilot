# RepoPilot blind evaluation review packet

> **Reviewer instruction:** Complete and save this packet before viewing the benchmark datasets, audit, or expected labels. Review each exact source revision. This packet intentionally omits expected paths, symbols, line ranges, facts, categories, and abstention labels.

For each case, independently decide whether the query is answerable from the specified repository revision. If answerable, record the repository-relative file and smallest source range that supports a concise answer. If unsupported or ambiguous, record that judgment and explain why. Record whether the evidence supports the complete answer, not only a matching keyword.

After all decisions are frozen, compare them with the maintainer labels using [the review guide](evaluation-review-guide.md). Do not change this packet to add the expected labels.

**Reviewer:** ____________________  **Date (UTC):** ____________________

Cases: 56 (15 single-repository, 41 multi-repository).

| Case | Pinned source | Query | Independent result: answerable / abstain / ambiguous | Supporting path and smallest line range, or reason for abstention | Does evidence support the complete answer? |
| --- | --- | --- | --- | --- | --- |
| single:ground-truth-001 | [RepoPilot@52e2e6b21240](https://github.com/vankudothuadhinaik/RepoPilot/tree/52e2e6b212405087fc79fd46ec3bb0edee5dc952) | bearer token middleware |  |  |  |
| single:ground-truth-002 | [RepoPilot@52e2e6b21240](https://github.com/vankudothuadhinaik/RepoPilot/tree/52e2e6b212405087fc79fd46ec3bb0edee5dc952) | known_hashes digest |  |  |  |
| single:ground-truth-003 | [RepoPilot@52e2e6b21240](https://github.com/vankudothuadhinaik/RepoPilot/tree/52e2e6b212405087fc79fd46ec3bb0edee5dc952) | path_prefix clauses |  |  |  |
| single:ground-truth-005 | [RepoPilot@52e2e6b21240](https://github.com/vankudothuadhinaik/RepoPilot/tree/52e2e6b212405087fc79fd46ec3bb0edee5dc952) | provider URL hostname port malformed |  |  |  |
| single:ground-truth-006 | [RepoPilot@773b4de9ddc7](https://github.com/vankudothuadhinaik/RepoPilot/tree/773b4de9ddc72f611763cb642c25ba2ea9e7b4dc) | safe_repository_root |  |  |  |
| single:ground-truth-007 | [RepoPilot@8645ac8fd28b](https://github.com/vankudothuadhinaik/RepoPilot/tree/8645ac8fd28ba14365a0e61269bee015eb3db778) | read_safe_text open file descriptor nofollow |  |  |  |
| single:ground-truth-008 | [RepoPilot@52e2e6b21240](https://github.com/vankudothuadhinaik/RepoPilot/tree/52e2e6b212405087fc79fd46ec3bb0edee5dc952) | parse Python qualified names readable signatures |  |  |  |
| single:ground-truth-009 | [RepoPilot@52e2e6b21240](https://github.com/vankudothuadhinaik/RepoPilot/tree/52e2e6b212405087fc79fd46ec3bb0edee5dc952) | extract imports language module |  |  |  |
| single:ground-truth-010 | [RepoPilot@52e2e6b21240](https://github.com/vankudothuadhinaik/RepoPilot/tree/52e2e6b212405087fc79fd46ec3bb0edee5dc952) | _fallback_search snippet 500 |  |  |  |
| single:ground-truth-011 | [RepoPilot@52e2e6b21240](https://github.com/vankudothuadhinaik/RepoPilot/tree/52e2e6b212405087fc79fd46ec3bb0edee5dc952) | create_memory kind summary evidence |  |  |  |
| single:ground-truth-012 | [RepoPilot@52e2e6b21240](https://github.com/vankudothuadhinaik/RepoPilot/tree/52e2e6b212405087fc79fd46ec3bb0edee5dc952) | grounded answer citation provider response |  |  |  |
| single:ground-truth-013 | [RepoPilot@52e2e6b21240](https://github.com/vankudothuadhinaik/RepoPilot/tree/52e2e6b212405087fc79fd46ec3bb0edee5dc952) | ask repository query matched evidence abstained |  |  |  |
| single:ground-truth-014 | [RepoPilot@52e2e6b21240](https://github.com/vankudothuadhinaik/RepoPilot/tree/52e2e6b212405087fc79fd46ec3bb0edee5dc952) | delete_repository file_search repositories |  |  |  |
| single:ground-truth-015 | [RepoPilot@52e2e6b21240](https://github.com/vankudothuadhinaik/RepoPilot/tree/52e2e6b212405087fc79fd46ec3bb0edee5dc952) | quux zxqvpl |  |  |  |
| single:ground-truth-016 | [RepoPilot@52e2e6b21240](https://github.com/vankudothuadhinaik/RepoPilot/tree/52e2e6b212405087fc79fd46ec3bb0edee5dc952) | flarn zybberwock |  |  |  |
| multi:ground-truth-001 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | bearer token middleware |  |  |  |
| multi:ground-truth-002 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | known_hashes digest |  |  |  |
| multi:ground-truth-003 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | path_prefix clauses |  |  |  |
| multi:ground-truth-005 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | provider URL hostname port malformed |  |  |  |
| multi:ground-truth-006 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | safe_repository_root |  |  |  |
| multi:ground-truth-007 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | read_safe_text open file descriptor nofollow |  |  |  |
| multi:ground-truth-008 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | parse Python qualified names readable signatures |  |  |  |
| multi:ground-truth-009 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | extract imports language module |  |  |  |
| multi:ground-truth-010 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | _fallback_search snippet 500 |  |  |  |
| multi:ground-truth-011 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | create_memory kind summary evidence |  |  |  |
| multi:ground-truth-012 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | grounded answer citation provider response |  |  |  |
| multi:ground-truth-013 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | ask repository query matched evidence abstained |  |  |  |
| multi:ground-truth-014 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | delete_repository file_search repositories |  |  |  |
| multi:ground-truth-015 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | quux zxqvpl |  |  |  |
| multi:ground-truth-016 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | flarn zybberwock |  |  |  |
| multi:multirepo-positive-001 | [datapulse@d2e80f7e7378](https://github.com/vankudothuadhinaik/DataPulse-Analytics/tree/d2e80f7e737823bd349de76b421cdbf7d3a352d1) | secrets compare_digest x_api_key expected |  |  |  |
| multi:multirepo-positive-002 | [datapulse@d2e80f7e7378](https://github.com/vankudothuadhinaik/DataPulse-Analytics/tree/d2e80f7e737823bd349de76b421cdbf7d3a352d1) | readiness select(1) SQLAlchemyError |  |  |  |
| multi:multirepo-positive-003 | [datapulse@d2e80f7e7378](https://github.com/vankudothuadhinaik/DataPulse-Analytics/tree/d2e80f7e737823bd349de76b421cdbf7d3a352d1) | coalesce sum Event value |  |  |  |
| multi:multirepo-positive-004 | [datapulse@d2e80f7e7378](https://github.com/vankudothuadhinaik/DataPulse-Analytics/tree/d2e80f7e737823bd349de76b421cdbf7d3a352d1) | top events order_by Event event_name |  |  |  |
| multi:multirepo-positive-005 | [datapulse@d2e80f7e7378](https://github.com/vankudothuadhinaik/DataPulse-Analytics/tree/d2e80f7e737823bd349de76b421cdbf7d3a352d1) | ConfigDict extra forbid |  |  |  |
| multi:multirepo-positive-006 | [datapulse@d2e80f7e7378](https://github.com/vankudothuadhinaik/DataPulse-Analytics/tree/d2e80f7e737823bd349de76b421cdbf7d3a352d1) | ix_events_time_name occurred_at event_name |  |  |  |
| multi:multirepo-positive-007 | [healthstream@c276139ca273](https://github.com/vankudothuadhinaik/HealthStream-ETL/tree/c276139ca273be09c6f177b4a25b420766cade16) | REQUIRED_COLUMNS event_id patient_key |  |  |  |
| multi:multirepo-positive-008 | [healthstream@c276139ca273](https://github.com/vankudothuadhinaik/HealthStream-ETL/tree/c276139ca273be09c6f177b4a25b420766cade16) | event_date isoformat raw_date |  |  |  |
| multi:multirepo-positive-009 | [healthstream@c276139ca273](https://github.com/vankudothuadhinaik/HealthStream-ETL/tree/c276139ca273be09c6f177b4a25b420766cade16) | amount is_finite raw_amount |  |  |  |
| multi:multirepo-positive-010 | [healthstream@c276139ca273](https://github.com/vankudothuadhinaik/HealthStream-ETL/tree/c276139ca273be09c6f177b4a25b420766cade16) | seen_ids duplicate event_id |  |  |  |
| multi:multirepo-positive-011 | [healthstream@c276139ca273](https://github.com/vankudothuadhinaik/HealthStream-ETL/tree/c276139ca273be09c6f177b4a25b420766cade16) | fieldnames duplicate column names |  |  |  |
| multi:multirepo-positive-012 | [healthstream@c276139ca273](https://github.com/vankudothuadhinaik/HealthStream-ETL/tree/c276139ca273be09c6f177b4a25b420766cade16) | aggregates event_date encounter_type |  |  |  |
| multi:multirepo-positive-013 | [matching-engine@fdda1c07e75f](https://github.com/vankudothuadhinaik/low-latency-matching-engine/tree/fdda1c07e75f7ab87b33a74a60a5eb04e99ac7b1) | price quantity orders contains id |  |  |  |
| multi:multirepo-positive-014 | [matching-engine@fdda1c07e75f](https://github.com/vankudothuadhinaik/low-latency-matching-engine/tree/fdda1c07e75f7ab87b33a74a60a5eb04e99ac7b1) | incoming_price resting_price |  |  |  |
| multi:multirepo-positive-015 | [matching-engine@fdda1c07e75f](https://github.com/vankudothuadhinaik/low-latency-matching-engine/tree/fdda1c07e75f7ab87b33a74a60a5eb04e99ac7b1) | pool acquire orders emplace queue push_back |  |  |  |
| multi:multirepo-positive-016 | [matching-engine@fdda1c07e75f](https://github.com/vankudothuadhinaik/low-latency-matching-engine/tree/fdda1c07e75f7ab87b33a74a60a5eb04e99ac7b1) | std min remaining resting |  |  |  |
| multi:multirepo-positive-017 | [matching-engine@fdda1c07e75f](https://github.com/vankudothuadhinaik/low-latency-matching-engine/tree/fdda1c07e75f7ab87b33a74a60a5eb04e99ac7b1) | bestBid bids empty numeric_limits |  |  |  |
| multi:multirepo-positive-018 | [matching-engine@fdda1c07e75f](https://github.com/vankudothuadhinaik/low-latency-matching-engine/tree/fdda1c07e75f7ab87b33a74a60a5eb04e99ac7b1) | free empty storage make_unique |  |  |  |
| multi:multirepo-negative-001 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | tesseract qelvorn |  |  |  |
| multi:multirepo-negative-002 | [RepoPilot@8f9a8c92385c](https://github.com/vankudothuadhinaik/RepoPilot/tree/8f9a8c92385c1fd23156f0e5fa32bf7673842574) | mavrix zundel |  |  |  |
| multi:multirepo-negative-003 | [datapulse@d2e80f7e7378](https://github.com/vankudothuadhinaik/DataPulse-Analytics/tree/d2e80f7e737823bd349de76b421cdbf7d3a352d1) | quantum banana lighthouse checksum |  |  |  |
| multi:multirepo-negative-004 | [datapulse@d2e80f7e7378](https://github.com/vankudothuadhinaik/DataPulse-Analytics/tree/d2e80f7e737823bd349de76b421cdbf7d3a352d1) | volcanic telescope knitting theorem |  |  |  |
| multi:multirepo-negative-005 | [healthstream@c276139ca273](https://github.com/vankudothuadhinaik/HealthStream-ETL/tree/c276139ca273be09c6f177b4a25b420766cade16) | platinum nebula accordion calculus |  |  |  |
| multi:multirepo-negative-006 | [healthstream@c276139ca273](https://github.com/vankudothuadhinaik/HealthStream-ETL/tree/c276139ca273be09c6f177b4a25b420766cade16) | submarine cinnamon aurora blueprint |  |  |  |
| multi:multirepo-negative-007 | [matching-engine@fdda1c07e75f](https://github.com/vankudothuadhinaik/low-latency-matching-engine/tree/fdda1c07e75f7ab87b33a74a60a5eb04e99ac7b1) | orchid comet pastry telescope |  |  |  |
| multi:multirepo-negative-008 | [matching-engine@fdda1c07e75f](https://github.com/vankudothuadhinaik/low-latency-matching-engine/tree/fdda1c07e75f7ab87b33a74a60a5eb04e99ac7b1) | lunar violin glacier embroidery |  |  |  |
