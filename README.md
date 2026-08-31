# Allowlisted Tool Agent

A tool-calling agent that will only invoke registered tools, applies per-tool timeouts, requires approval before mutations, and writes a structured audit record for every attempt.

In large organisations, agents that can call internal APIs become irreversible the moment a hallucinated tool name or argument reaches a write endpoint. This system encodes the control plane: registry, allowlist, timeout, approval, audit — independent of whichever model proposes the call.

## Context

| | |
|---|---|
| **Environment** | Shared-services operations (ticket lookup and close) |
| **Risk** | Unbounded tool use; writes without an accountable approver |
| **Controls** | Allowlist, mutation gate, timeouts, JSONL audit |
| **Flow** | intent → policy → (approval) → timed invoke → audit |

## Architecture

```
intent → policy check → (approval?) → timed tool invoke → audit log
```

## Scale in the enterprise

The live planner is an LLM with tool calling; systems are reached through the organisation’s OAuth and network controls; audit events ship to SIEM; tool-choice eval and kill switches sit around this same invoke path.

## Run

```bash
cd allowlisted-tool-agent
python -m pip install -e .
python -m allowlisted_tool_agent.cli "lookup ticket T-100"
python -m pytest -q
```
