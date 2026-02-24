#!/usr/bin/env python3
"""
clean_claude_worktrees.py

Parses ~/.claude.json and suggests removing project entries whose paths
no longer exist on disk. Supports a dry-run mode (default) that shows
what would be removed without making any changes.

Usage:
    python3 clean_claude_worktrees.py           # dry run
    python3 clean_claude_worktrees.py --execute  # actually remove entries
    python3 clean_claude_worktrees.py --help
"""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path


CLAUDE_JSON = Path.home() / ".claude.json"


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data: dict) -> None:
    # Write to a temp file first, then replace atomically
    tmp = path.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    shutil.move(str(tmp), str(path))


def find_missing_paths(data: dict) -> list[str]:
    """Return keys under data['projects'] whose paths no longer exist on disk."""
    projects = data.get("projects", {})
    missing = []
    for key in projects:
        if not os.path.exists(key):
            missing.append(key)
    return sorted(missing)


def summarize_entry(key: str, entry) -> str:
    """Return a short summary of an entry for display."""
    if not isinstance(entry, dict):
        return ""
    parts = []
    last_session = entry.get("lastSessionId")
    if last_session:
        parts.append(f"session={last_session[:8]}...")
    last_cost = entry.get("lastCost")
    if last_cost:
        parts.append(f"cost=${last_cost:.2f}")
    return "  " + ", ".join(parts) if parts else ""


def main():
    parser = argparse.ArgumentParser(
        description="Remove stale worktree entries from ~/.claude.json"
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Actually remove entries (default is dry run)",
    )
    parser.add_argument(
        "--json-file",
        default=str(CLAUDE_JSON),
        help=f"Path to claude.json (default: {CLAUDE_JSON})",
    )
    args = parser.parse_args()

    json_path = Path(args.json_file)
    if not json_path.exists():
        print(f"Error: {json_path} not found", file=sys.stderr)
        sys.exit(1)

    data = load_json(json_path)
    missing = find_missing_paths(data)

    if not missing:
        print("No stale entries found. Nothing to do.")
        return

    projects = data.get("projects", {})
    mode = "DRY RUN" if not args.execute else "EXECUTE"
    print(f"[{mode}] Found {len(missing)} stale path(s) in {json_path}:\n")

    for path in missing:
        entry = projects[path]
        summary = summarize_entry(path, entry)
        print(f"  - {path}{summary}")

    print()

    if not args.execute:
        print(
            f"Run with --execute to remove these {len(missing)} entr"
            f"{'y' if len(missing) == 1 else 'ies'} from {json_path}."
        )
        return

    # Confirm before writing
    answer = input(f"Remove {len(missing)} entries? [y/N] ").strip().lower()
    if answer != "y":
        print("Aborted.")
        return

    for path in missing:
        del data["projects"][path]

    save_json(json_path, data)
    print(f"Removed {len(missing)} stale entries from {json_path}.")


if __name__ == "__main__":
    main()
