# claude_utils

Utilities for managing [Claude Code](https://claude.ai/code).

## Tools

### clean_claude_worktrees.py

Parses `~/.claude.json` and removes project entries whose paths no longer exist on disk. Useful for cleaning up stale worktree references after git worktrees are deleted.

**Usage:**

```bash
# Dry run (default) -- shows what would be removed
python3 clean_claude_worktrees.py

# Actually remove stale entries
python3 clean_claude_worktrees.py --execute

# Use a different claude.json path
python3 clean_claude_worktrees.py --json-file /path/to/.claude.json
```

## License

MIT
