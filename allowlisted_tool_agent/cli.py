from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from .tools import build_demo_agent


def parse_intent(text: str) -> tuple[str, dict]:
    lower = text.lower()
    if "close" in lower:
        match = re.search(r"t-\d+", lower, re.I)
        return "close_ticket", {"ticket_id": (match.group(0).upper() if match else "T-0")}
    if "delete" in lower:
        return "delete_account", {"user_id": "u-1"}
    if "slow" in lower:
        return "slow_search", {"sleep": 2}
    match = re.search(r"t-\d+", lower, re.I)
    return "lookup_ticket", {"ticket_id": (match.group(0).upper() if match else "T-100")}


def main(argv: list[str] | None = None) -> None:
    argv = argv if argv is not None else sys.argv[1:]
    text = " ".join(argv) if argv else "lookup ticket T-100"
    root = Path(__file__).resolve().parents[1]
    agent = build_demo_agent(root / "logs" / "audit.jsonl", auto_approve=False)
    tool, args = parse_intent(text)
    result = agent.invoke(tool, args)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
