from pathlib import Path

from allowlisted_tool_agent.tools import build_demo_agent


def test_allowlist_refuses_unknown_tool(tmp_path: Path):
    agent = build_demo_agent(tmp_path / "audit.jsonl")
    result = agent.invoke("delete_account", {"user_id": "u-1"})
    assert result["ok"] is False
    assert "not allowed" in result["error"].lower()


def test_mutation_requires_approval(tmp_path: Path):
    agent = build_demo_agent(tmp_path / "audit.jsonl", auto_approve=False)
    result = agent.invoke("close_ticket", {"ticket_id": "T-1"})
    assert result["ok"] is False
    assert "approval" in result["error"].lower()


def test_mutation_with_approval(tmp_path: Path):
    agent = build_demo_agent(tmp_path / "audit.jsonl", auto_approve=True)
    result = agent.invoke("close_ticket", {"ticket_id": "T-1"})
    assert result["ok"] is True
    assert result["result"]["status"] == "closed"


def test_timeout(tmp_path: Path):
    agent = build_demo_agent(tmp_path / "audit.jsonl")
    result = agent.invoke("slow_search", {"sleep": 2})
    assert result["ok"] is False
    assert "timed out" in result["error"].lower()


def test_audit_written(tmp_path: Path):
    path = tmp_path / "audit.jsonl"
    agent = build_demo_agent(path)
    agent.invoke("lookup_ticket", {"ticket_id": "T-9"})
    assert path.exists()
    lines = path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
