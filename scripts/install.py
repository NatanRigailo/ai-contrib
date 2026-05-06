#!/usr/bin/env python3
"""Install or uninstall the ai-contrib hook into ~/.claude/settings.json."""
import argparse
import json
import os
import sys
from pathlib import Path

SETTINGS_PATH = Path.home() / ".claude" / "settings.json"
HOOK_ID = "ai-contrib-post-tool-use"


def hook_command(hook_script: Path) -> str:
    return f"python3 {hook_script.resolve()}"


def load_settings() -> dict:
    if SETTINGS_PATH.exists():
        with open(SETTINGS_PATH) as f:
            return json.load(f)
    return {}


def save_settings(settings: dict) -> None:
    SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(SETTINGS_PATH, "w") as f:
        json.dump(settings, f, indent=2)
    print(f"✓ Updated {SETTINGS_PATH}")


def install(hook_script: Path) -> None:
    settings = load_settings()
    hooks = settings.setdefault("hooks", {})
    post_tool_use = hooks.setdefault("PostToolUse", [])

    command = hook_command(hook_script)

    # Check if already installed
    for entry in post_tool_use:
        for h in entry.get("hooks", []):
            if h.get("command") == command:
                print("✓ Hook already installed, nothing to do.")
                return

    post_tool_use.append({
        "matcher": "",  # matches all tools; hook filters internally
        "hooks": [{"type": "command", "command": command}],
    })

    save_settings(settings)
    print(f"✓ Hook installed: {command}")


def uninstall(hook_script: Path) -> None:
    if not SETTINGS_PATH.exists():
        print("Nothing to uninstall.")
        return

    settings = load_settings()
    command = hook_command(hook_script)

    post_tool_use = settings.get("hooks", {}).get("PostToolUse", [])
    original_len = len(post_tool_use)

    settings["hooks"]["PostToolUse"] = [
        entry for entry in post_tool_use
        if not any(h.get("command") == command for h in entry.get("hooks", []))
    ]

    if len(settings["hooks"]["PostToolUse"]) < original_len:
        save_settings(settings)
        print("✓ Hook uninstalled.")
    else:
        print("Hook not found in settings, nothing to remove.")


def main():
    parser = argparse.ArgumentParser(description="Install/uninstall ai-contrib Claude Code hook")
    parser.add_argument("--uninstall", action="store_true", help="Remove the hook")
    args = parser.parse_args()

    hook_script = Path(__file__).parent.parent / "hooks" / "post_tool_use.py"

    if not hook_script.exists():
        print(f"✗ Hook script not found: {hook_script}", file=sys.stderr)
        sys.exit(1)

    if args.uninstall:
        uninstall(hook_script)
    else:
        install(hook_script)


if __name__ == "__main__":
    main()
