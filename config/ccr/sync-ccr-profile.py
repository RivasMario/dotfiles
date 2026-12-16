"""Load the normal Claude Code setup (plugins, skills, agents, commands) into CCR's isolated profile.

Re-run after changing skills or plugins. Never touches API keys, models or permissions.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOTFILES = HERE.parents[1]
USER = Path.home() / ".claude"
CCR_HOME = Path(os.environ["APPDATA"]) / "claude-code-router" if os.name == "nt" else Path.home() / ".claude-code-router"
PROFILE = CCR_HOME / "profiles" / "default-claude-code" / "claude"

# REA (reverse engineering MCP) loads only in these folders, so its tool definitions cost nothing elsewhere.
REA_PACKAGE = "rea-agents@7.1.0"
REA_FOLDERS = ["decomp-kit", "fnv-decomp", "pokernight-decomp"]


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}


def add_rea(claude, env):
    run = ["cmd", "/c", "npx"] if os.name == "nt" else ["npx"]
    failed = 0
    for folder in (Path.home() / name for name in REA_FOLDERS):
        if not folder.is_dir():
            continue
        if subprocess.run([claude, "mcp", "get", "rea"], cwd=folder, env=env, capture_output=True).returncode == 0:
            print(f"  [ok] rea already set up in {folder.name}")
            continue
        add = [claude, "mcp", "add", "--scope", "local", "rea", "--", *run, "-y", REA_PACKAGE, "mcp"]
        code = subprocess.run(add, cwd=folder, env=env).returncode
        print(f"  [{'ok' if code == 0 else 'fail'}] add rea to {folder.name}")
        failed += code != 0
    return failed


def main():
    if not PROFILE.is_dir():
        print(f"  [skip] no CCR profile at {PROFILE} (run `ccr code` once first)")
        return 0

    # later sources win
    for name, sources in {
        "skills": [DOTFILES / "skills", DOTFILES / ".claude" / "skills", USER / "skills"],
        "agents": [USER / "agents", HERE / "agents"],
        "commands": [USER / "commands"],
    }.items():
        for src in sources:
            if src.is_dir():
                shutil.copytree(src, PROFILE / name, dirs_exist_ok=True)

    memory = (HERE / "CLAUDE.md").read_text(encoding="utf-8")
    if (USER / "CLAUDE.md").exists():
        memory += f"\n@{(USER / 'CLAUDE.md').as_posix()}\n"
    target = PROFILE / "CLAUDE.md"
    if target.exists() and not (PROFILE / "CLAUDE.md.bak").exists():
        shutil.copy2(target, PROFILE / "CLAUDE.md.bak")
    target.write_text(memory, encoding="utf-8")

    source = load(USER / "settings.json") or load(DOTFILES / ".claude" / "settings.json")
    settings_path = PROFILE / "settings.json"
    if settings_path.exists():
        shutil.copy2(settings_path, PROFILE / "settings.json.pre-sync")
    settings = load(settings_path)
    for key in ("enabledPlugins", "extraKnownMarketplaces"):
        settings[key] = {**settings.get(key, {}), **source.get(key, {})}
    settings_path.write_text(json.dumps(settings, indent=2), encoding="utf-8")

    claude = shutil.which("claude")
    if not claude:
        print("  [fail] claude not on PATH; plugins not installed")
        return 1
    env = {**os.environ, "CLAUDE_CONFIG_DIR": str(PROFILE)}
    failed = 0
    commands = [("marketplace", "add", m["source"]["repo"])
                for m in source.get("extraKnownMarketplaces", {}).values()
                if m.get("source", {}).get("repo")]
    commands += [("install", p) for p, on in source.get("enabledPlugins", {}).items() if on and "@" in p]
    for args in commands:
        code = subprocess.run([claude, "plugin", *args], env=env).returncode
        print(f"  [{'ok' if code == 0 else 'fail'}] claude plugin {' '.join(args)}")
        failed += code != 0
    failed += add_rea(claude, env)
    print(f"  done: {PROFILE}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
