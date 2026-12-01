@AGENTS.md

## Claude Code specifics
- Project Skills live in `.agents/skills/` and reach Claude Code through the `.claude/skills`
  symlink. Add Skills there, not under `.claude/`.
- Permissions are in `.claude/settings.json`; keep them equivalent to `.vibe/config.toml`.
