"""Install the Chinese Crab statusLine + dark-ansi theme into CCR's isolated Claude Code profile.

Safe & idempotent: never stores or modifies API keys.
"""
import json
import os
import shutil
import sys


def get_ccr_dir() -> str:
    if os.name == "nt":
        return os.path.join(os.environ.get("APPDATA", ""), "claude-code-router")
    return os.path.join(os.path.expanduser("~"), ".config", "claude-code-router")


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src_script = os.path.join(here, "crab-statusline.py")
    ccr_dir = get_ccr_dir()
    bin_dir = os.path.join(ccr_dir, "bin")
    dst_script = os.path.join(bin_dir, "crab-statusline.py")

    os.makedirs(bin_dir, exist_ok=True)
    shutil.copy2(src_script, dst_script)

    settings_path = os.path.join(
        ccr_dir, "profiles", "default-claude-code", "claude", "settings.json"
    )
    if os.path.exists(settings_path):
        with open(settings_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        cmd_script = dst_script.replace("\\", "/")
        data["theme"] = "dark-ansi"
        data["statusLine"] = {
            "type": "command",
            "command": f'python "{cmd_script}"',
        }
        with open(settings_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        print(f"  [ok] Updated CCR isolated Claude settings: {settings_path}")
    else:
        print(f"  [ok] Installed crab-statusline.py -> {dst_script} (run `ccr code` once, then re-run to attach statusLine)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
