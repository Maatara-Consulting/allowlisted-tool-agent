from __future__ import annotations

import time
from typing import Any

from . import AgentPolicy, SecureAgent, ToolSpec


def lookup_ticket(args: dict[str, Any]) -> dict[str, Any]:
    ticket_id = args.get("ticket_id", "unknown")
    return {"ticket_id": ticket_id, "status": "open", "priority": "P2"}


def slow_search(args: dict[str, Any]) -> dict[str, Any]:
    time.sleep(float(args.get("sleep", 2)))
    return {"hits": []}


def close_ticket(args: dict[str, Any]) -> dict[str, Any]:
    return {"ticket_id": args.get("ticket_id"), "status": "closed"}


def build_demo_agent(audit_path, *, auto_approve: bool = False) -> SecureAgent:
    tools = {
        "lookup_ticket": ToolSpec(
            name="lookup_ticket",
            description="Fetch ticket metadata",
            mutate=False,
            timeout_seconds=1.0,
            handler=lookup_ticket,
        ),
        "slow_search": ToolSpec(
            name="slow_search",
            description="Intentionally slow tool for timeout demos",
            mutate=False,
            timeout_seconds=0.2,
            handler=slow_search,
        ),
        "close_ticket": ToolSpec(
            name="close_ticket",
            description="Close a ticket (mutation)",
            mutate=True,
            timeout_seconds=1.0,
            handler=close_ticket,
        ),
        # Registered but not allowlisted — must be refused
        "delete_account": ToolSpec(
            name="delete_account",
            description="Dangerous tool",
            mutate=True,
            timeout_seconds=1.0,
            handler=lambda _args: {"deleted": True},
        ),
    }
    policy = AgentPolicy(allowlist={"lookup_ticket", "slow_search", "close_ticket"})
    return SecureAgent(tools=tools, policy=policy, audit_path=audit_path, auto_approve=auto_approve)
