from __future__ import annotations

import importlib
import sys
from types import ModuleType


def test_optional_mcp_server_import_and_registers_tools(monkeypatch):
    class FakeMCPServer:
        def __init__(self, name: str, *, version: str):
            self.name = name
            self.version = version
            self.tools = {}

        def tool(self):
            def register(function):
                self.tools[function.__name__] = function
                return function

            return register

    class FakeStore:
        def list_repositories(self):
            return [{"id": "repo-1"}]

        def repository(self, repository_id):
            return {"id": repository_id} if repository_id == "repo-1" else None

        def search(self, repository_id, query, limit):
            return [{"repository_id": repository_id, "query": query, "limit": limit}]

        def symbols(self, repository_id, query, limit):
            return [{"repository_id": repository_id, "query": query, "limit": limit}]

        def list_memories(self, repository_id):
            return [{"repository_id": repository_id}]

    store_module = importlib.import_module("repopilot.store")
    fake_store = FakeStore()
    monkeypatch.setattr(store_module, "Store", lambda: fake_store)

    mcp = ModuleType("mcp")
    server = ModuleType("mcp.server")
    mcpserver = ModuleType("mcp.server.mcpserver")
    mcpserver.MCPServer = FakeMCPServer
    mcp.server = server
    server.mcpserver = mcpserver
    monkeypatch.setitem(sys.modules, "mcp", mcp)
    monkeypatch.setitem(sys.modules, "mcp.server", server)
    monkeypatch.setitem(sys.modules, "mcp.server.mcpserver", mcpserver)

    sys.modules.pop("repopilot.mcp_server", None)
    module = importlib.import_module("repopilot.mcp_server")
    monkeypatch.setitem(sys.modules, "repopilot.mcp_server", module)

    assert module.mcp.name == "RepoPilot"
    assert module.mcp.version == "0.1.0"
    assert set(module.mcp.tools) == {
        "list_repositories",
        "search_code",
        "find_symbol",
        "repository_overview",
        "retrieve_memory",
    }
    assert module.mcp.tools["list_repositories"]() == [{"id": "repo-1"}]
    assert module.mcp.tools["search_code"]("repo-1", "queue", 3) == [
        {"repository_id": "repo-1", "query": "queue", "limit": 3}
    ]
    assert module.mcp.tools["find_symbol"]("repo-1", "worker", 2) == [
        {"repository_id": "repo-1", "query": "worker", "limit": 2}
    ]
    assert module.mcp.tools["repository_overview"]("repo-1") == {"id": "repo-1"}
    assert module.mcp.tools["retrieve_memory"]("repo-1") == [{"repository_id": "repo-1"}]
