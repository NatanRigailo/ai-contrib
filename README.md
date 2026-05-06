# ai-contrib

[![CI](https://github.com/NatanRigailo/ai-contrib/actions/workflows/ci.yml/badge.svg)](https://github.com/NatanRigailo/ai-contrib/actions/workflows/ci.yml)

Claude Code hook that automatically stamps pull requests with an AI Contribution block — documenting what the AI did, what the human did, and linking to the session transcript.

## What it produces

Every PR gets a block like this appended automatically:

```markdown
## AI Contribution

- **AI Contribution tools:** Claude Code (claude-sonnet-4-6)
- **AI Contribution description:** _(edit to describe what the AI did)_
- **Manual Engineering rate:** __% ← edit before merging
- **Manual Engineering description:** _(describe what you did manually)_
- **Link to AI conversations:** [session transcript](https://gist.github.com/...)
```

## How it works

1. A `PostToolUse` hook fires whenever `gh pr create` is called (or the GitHub MCP `create_pull_request` tool)
2. The hook collects git context: branch, files changed, commits since `main`
3. Creates a GitHub Gist with the session metadata
4. Appends the AI Contribution block to the PR body

## Install

```bash
git clone https://github.com/NatanRigailo/ai-contrib.git
cd ai-contrib
make install
```

`make install` edits `~/.claude/settings.json` to register the `PostToolUse` hook globally.

## Uninstall

```bash
make uninstall
```

## Environment variables

| Variable | Default | Description |
|---|---|---|
| `CLAUDE_MODEL` | `Claude Code` | Model identifier shown in the AI Contribution block |

## Requirements

- Python 3.11+
- `gh` CLI authenticated (`gh auth login`)
- Claude Code

## Roadmap

### v0.1 — Core hook ✅
- [x] PostToolUse hook for `gh pr create` detection
- [x] MCP `create_pull_request` support
- [x] Git context collection (branch, files, commits)
- [x] GitHub Gist creation with session metadata
- [x] AI Contribution block injection into PR body
- [x] `make install` / `make uninstall`

### v0.2 — Interactive prompt
- [ ] Pause before injecting to let user set Manual Engineering rate
- [ ] `--dry-run` flag to preview the block without modifying the PR
- [ ] `CLAUDE_MODEL` auto-detection from Claude Code session

### v0.3 — Analytics
- [ ] Local log of AI contribution rates per repo over time
- [ ] Summary command: `ai-contrib stats`
