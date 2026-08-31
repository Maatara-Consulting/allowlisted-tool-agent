from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    mutate: bool
    timeout_seconds: float
    handler: Callable[[dict[str, Any]], dict[str, Any]]


@dataclass
class AuditEvent:
    ts: str
    tool: str
    allowed: bool
    approved: bool | None
    status: str
    detail: str
    latency_ms: int


@dataclass
class AgentPolicy:
    allowlist: set[str]
    require_approval_for_mutations: bool = True


@dataclass
class SecureAgent:
    tools: dict[str, ToolSpec]
    policy: AgentPolicy
    audit_path: Path
    auto_approve: bool = False
    events: list[AuditEvent] = field(default_factory=list)

    def _write_audit(self, event: AuditEvent) -> None:
        self.events.append(event)
        self.audit_path.parent.mkdir(parents=True, exist_ok=True)
        with self.audit_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(event.__dict__) + "\n")

    def invoke(self, tool_name: str, args: dict[str, Any] | None = None) -> dict[str, Any]:
        args = args or {}
        started = time.perf_counter()
        now = datetime.now(timezone.utc).isoformat()

        if tool_name not in self.policy.allowlist or tool_name not in self.tools:
            event = AuditEvent(
                ts=now,
                tool=tool_name,
                allowed=False,
                approved=None,
                status="refused",
                detail="tool not on allowlist",
                latency_ms=0,
            )
            self._write_audit(event)
            return {"ok": False, "error": "Tool not allowed", "tool": tool_name}

        tool = self.tools[tool_name]
        approved: bool | None = None
        if tool.mutate and self.policy.require_approval_for_mutations:
            approved = self.auto_approve
            if not approved:
                event = AuditEvent(
                    ts=now,
                    tool=tool_name,
                    allowed=True,
                    approved=False,
                    status="awaiting_approval",
                    detail="mutation blocked pending human approval",
                    latency_ms=0,
                )
                self._write_audit(event)
                return {"ok": False, "error": "Approval required", "tool": tool_name}

        try:
            with ThreadPoolExecutor(max_workers=1) as pool:
                future = pool.submit(tool.handler, args)
                result = future.result(timeout=tool.timeout_seconds)
            status = "ok"
            payload: dict[str, Any] = {"ok": True, "tool": tool_name, "result": result}
        except FuturesTimeout:
            status = "timeout"
            payload = {"ok": False, "error": "Tool timed out", "tool": tool_name}
        except Exception as exc:  # noqa: BLE001 - demo agent surfaces tool errors
            status = "error"
            payload = {"ok": False, "error": str(exc), "tool": tool_name}

        latency = int((time.perf_counter() - started) * 1000)
        self._write_audit(
            AuditEvent(
                ts=now,
                tool=tool_name,
                allowed=True,
                approved=approved,
                status=status,
                detail=payload.get("error", "completed"),
                latency_ms=latency,
            )
        )
        return payload
