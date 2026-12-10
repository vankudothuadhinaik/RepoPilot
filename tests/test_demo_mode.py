"""Read-only public demo mode: policy, seeding and the landing page."""

import pytest
from fastapi.testclient import TestClient

from repopilot import api
from repopilot.demo import is_allowed_demo_request, seed_demo_repositories
from repopilot.store import Store


@pytest.fixture
def demo_client(tmp_path, monkeypatch, fixture_repo):
    monkeypatch.setenv("REP_PILOT_DEMO_MODE", "true")
    monkeypatch.setenv("REP_PILOT_DEMO_PATHS", str(fixture_repo))
    monkeypatch.delenv("REP_PILOT_API_TOKEN", raising=False)
    api.store = Store(tmp_path / "demo.sqlite3")
    with TestClient(api.app) as client:  # entering the context runs the lifespan
        yield client


def test_demo_policy_allows_only_reads_and_search_routes():
    assert is_allowed_demo_request("GET", "/api/repos")
    assert is_allowed_demo_request("POST", "/api/repos/abc/search")
    assert is_allowed_demo_request("POST", "/api/repos/abc/ask")
    for method, path in [
        ("POST", "/api/repos"),
        ("POST", "/api/repos/abc/index"),
        ("POST", "/api/repos/abc/memories"),
        ("PATCH", "/api/memories/abc"),
        ("DELETE", "/api/memories/abc"),
        ("DELETE", "/api/repos/abc"),
        ("POST", "/api/repos/abc/search/extra"),
    ]:
        assert not is_allowed_demo_request(method, path), (method, path)


def test_startup_indexes_configured_paths_and_search_works_without_a_token(demo_client):
    repos = demo_client.get("/api/repos").json()
    assert [r["name"] for r in repos] == ["sample"]
    repo_id = repos[0]["id"]

    search = demo_client.post(f"/api/repos/{repo_id}/search", json={"question": "greet"})
    assert search.status_code == 200 and search.json()["result_count"] >= 1

    ask = demo_client.post(f"/api/repos/{repo_id}/ask", json={"question": "greet"}).json()
    assert ask["mode"] == "retrieval_only" and ask["evidence"] and not ask["abstained"]
    assert "disabled in the public demo" in ask["answer"]


def test_mutating_routes_are_refused_even_with_a_valid_token(demo_client, fixture_repo, monkeypatch):
    monkeypatch.setenv("REP_PILOT_API_TOKEN", "some-token")
    repo_id = demo_client.get("/api/repos").json()[0]["id"]
    headers = {"Authorization": "Bearer some-token"}

    attempts = [
        demo_client.post("/api/repos", json={"path": str(fixture_repo)}, headers=headers),
        demo_client.post(f"/api/repos/{repo_id}/index", headers=headers),
        demo_client.post(
            f"/api/repos/{repo_id}/memories",
            json={"type": "note", "summary": "x"},
            headers=headers,
        ),
        demo_client.delete(f"/api/repos/{repo_id}", headers=headers),
    ]
    assert [r.status_code for r in attempts] == [403, 403, 403, 403]
    assert demo_client.get("/api/repos").json()  # nothing was deleted


def test_landing_page_is_served_with_a_restrictive_csp(demo_client):
    response = demo_client.get("/")
    assert response.status_code == 200
    assert "RepoPilot live demo" in response.text
    assert "Try sample: greet" in response.text
    assert 'sampleButton.disabled = true' in response.text
    assert 'startsWith("sample_repo ")' in response.text
    assert "default-src 'none'" in response.headers["content-security-policy"]
    assert "innerHTML" not in response.text  # results are rendered with textContent only


def test_landing_page_is_absent_outside_demo_mode(client, monkeypatch):
    monkeypatch.delenv("REP_PILOT_DEMO_MODE", raising=False)
    assert client.get("/").status_code == 404


def test_normal_mode_still_requires_the_token(client, monkeypatch):
    monkeypatch.delenv("REP_PILOT_DEMO_MODE", raising=False)
    assert client.get("/api/repos").status_code == 401


def test_seeding_skips_a_missing_path_without_failing(tmp_path, monkeypatch, fixture_repo):
    monkeypatch.setenv("REP_PILOT_DEMO_PATHS", f"{tmp_path / 'missing'},{fixture_repo}")
    names = seed_demo_repositories(Store(tmp_path / "seed.sqlite3"))
    assert names == ["sample"]
