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
REA_PACKAGE = "rea-agents@7.0.0"
REA_FOLDERS = ["decomp-kit", "fnv-decomp", "pokernight-decomp"]
OBSOLETE_AGENTS = ["grunt.md", "matcher.md", "stuck.md"]


def detect_ghidra_env():
    """Prefer Ghidra >=12.2 + JDK 25 when installed locally so REA's Ghidra provider is healthy."""
    extra = {}
    tools = Path.home() / "tools"
    if tools.is_dir():
        candidates = sorted(tools.glob("ghidra_12.[2-9]*"), reverse=True)
        if candidates and candidates[0].is_dir():
            extra["GHIDRA_INSTALL_DIR"] = str(candidates[0])
    if os.name == "nt":
        ms_java = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Microsoft"
        if ms_java.is_dir():
            jdks = sorted(ms_java.glob("jdk-25*"), reverse=True)
            if jdks and jdks[0].is_dir():
                extra["JAVA_HOME"] = str(jdks[0])
    return extra


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}


def add_rea(claude, env):
    run = ["cmd", "/c", "npx"] if os.name == "nt" else ["npx"]
    ghidra_env = detect_ghidra_env()
    desired_args = [*run[1:], "-y", REA_PACKAGE, "mcp"]
    claude_json_path = PROFILE / ".claude.json"
    claude_json = load(claude_json_path)
    projects = claude_json.setdefault("projects", {})
    changed = False
    for folder in (Path.home() / name for name in REA_FOLDERS):
        if not folder.is_dir():
            continue
        key = folder.as_posix()
        proj = projects.setdefault(key, {})
        servers = proj.setdefault("mcpServers", {})
        cur = servers.get("rea") or {}
        if (
            cur.get("command") == run[0]
            and cur.get("args") == desired_args
            and all(cur.get("env", {}).get(k) == v for k, v in ghidra_env.items())
        ):
            print(f"  [ok] rea already up to date in {folder.name}")
            continue
        servers["rea"] = {
            "type": "stdio",
            "command": run[0],
            "args": desired_args,
            "env": {**cur.get("env", {}), **ghidra_env},
        }
        changed = True
        print(f"  [ok] configured rea ({REA_PACKAGE}) in {folder.name}")
    if changed:
        claude_json_path.write_text(json.dumps(claude_json, indent=2), encoding="utf-8")
    return 0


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
    for old in OBSOLETE_AGENTS:
        old_path = PROFILE / "agents" / old
        if old_path.exists():
            old_path.unlink()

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
