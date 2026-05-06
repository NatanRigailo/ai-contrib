#!/usr/bin/env python3
"""Generates and injects the AI Contribution block into a GitHub PR."""
import argparse
import os
import subprocess
from datetime import datetime


def get_git_context():
    def run(cmd):
        return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()

    branch = run(["git", "branch", "--show-current"])
    files_raw = run(["git", "diff", "--name-only", "origin/main...HEAD"])
    files = [f for f in files_raw.splitlines() if f] if files_raw else []
    commits = run(["git", "log", "--oneline", "origin/main...HEAD"])
    return branch, files, commits


def create_gist(content: str, branch: str) -> str | None:
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    filename = f"ai-session-{branch}-{timestamp}.md"
    result = subprocess.run(
        ["gh", "gist", "create", "--filename", filename, "--desc", f"AI session: {branch}", "-"],
        input=content,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip() if result.returncode == 0 else None


def build_gist_content(pr_url: str, branch: str, files: list, commits: str) -> str:
    model = os.environ.get("CLAUDE_MODEL", "Claude Code")
    files_md = "\n".join(f"- {f}" for f in files) if files else "_(none)_"
    return f"""# AI Session Context

**PR:** {pr_url}
**Branch:** {branch}
**Model:** {model}
**Date:** {datetime.now().isoformat()}

## Files Changed
{files_md}

## Commits
```
{commits or "(no commits)"}
```
"""


def build_block(model: str, gist_url: str | None, branch: str, files: list, commits: str) -> str:
    files_md = "\n".join(f"  - `{f}`" for f in files) if files else "  - _(none)_"
    gist_link = f"[session transcript]({gist_url})" if gist_url else "_(not available)_"

    return f"""

---

## AI Contribution

- **AI Contribution tools:** {model}
- **AI Contribution description:** _(auto-generated — edit to describe what the AI did)_
- **Manual Engineering rate:** \\_\\_%  ← edit before merging
- **Manual Engineering description:** _(describe what you did manually)_  ← edit before merging
- **Link to AI conversations:** {gist_link}

<details>
<summary>Git context</summary>

**Branch:** `{branch}`

**Files changed:**
{files_md}

**Commits:**
```
{commits or "(no commits)"}
```

</details>
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pr-url", required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--pr-number", required=True)
    args = parser.parse_args()

    branch, files, commits = get_git_context()
    model = os.environ.get("CLAUDE_MODEL", "Claude Code")

    gist_content = build_gist_content(args.pr_url, branch, files, commits)
    gist_url = create_gist(gist_content, branch)

    block = build_block(model, gist_url, branch, files, commits)

    current_body = subprocess.run(
        ["gh", "pr", "view", args.pr_number, "--repo", args.repo, "--json", "body", "--jq", ".body"],
        capture_output=True,
        text=True,
    ).stdout.strip()

    new_body = (current_body or "") + block

    result = subprocess.run(
        ["gh", "pr", "edit", args.pr_number, "--repo", args.repo, "--body", new_body],
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        print(f"✓ AI Contribution block added to PR #{args.pr_number}")
        if gist_url:
            print(f"  Gist: {gist_url}")
    else:
        print(f"✗ Failed to update PR: {result.stderr}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    import sys
    main()
