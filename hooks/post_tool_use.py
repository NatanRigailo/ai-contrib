#!/usr/bin/env python3
"""Claude Code PostToolUse hook — detects PR creation and stamps the PR body."""
import json
import os
import re
import subprocess
import sys


def main():
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        return

    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {})
    tool_response = data.get("tool_response", {})

    # Handle both Bash (gh pr create) and MCP create_pull_request
    pr_url = None

    if tool_name == "Bash":
        command = tool_input.get("command", "")
        if "gh pr create" not in command:
            return
        output = tool_response.get("output", "") or tool_response.get("stdout", "")
        match = re.search(r"https://github\.com/[^\s]+/pull/\d+", output)
        if not match:
            return
        pr_url = match.group(0)

    elif tool_name == "mcp__github__create_pull_request":
        result = tool_response if isinstance(tool_response, dict) else {}
        pr_url = result.get("html_url") or result.get("url", "")
        if not re.match(r"https://github\.com/.+/pull/\d+", pr_url):
            return

    if not pr_url:
        return

    parts = pr_url.rstrip("/").split("/")
    pr_number = parts[-1]
    repo = f"{parts[-4]}/{parts[-3]}"

    stamp_script = os.path.join(os.path.dirname(__file__), "..", "scripts", "stamp_pr.py")
    subprocess.run(
        ["python3", stamp_script, "--pr-url", pr_url, "--repo", repo, "--pr-number", pr_number],
        check=False,
    )


if __name__ == "__main__":
    main()
