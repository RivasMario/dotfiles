"""Point CCR's `code` profile at DeepInfra, test it, and roll back if the test fails.

Asks for the DeepInfra key on screen. The key is stored only in CCR's own database.
"""
import datetime
import getpass
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

CCR_HOME = Path(os.environ["APPDATA"]) / "claude-code-router" if os.name == "nt" else Path.home() / ".claude-code-router"
CCR = CCR_HOME
DB = CCR / "config.sqlite"
SETTINGS = CCR / "profiles" / "default-claude-code" / "claude" / "settings.json"

FLASH = "deepseek-ai/DeepSeek-V4.1-Flash-1214"
PRO = "deepseek-ai/DeepSeek-V4-Pro-0813"
KIMI = "moonshotai/Kimi-K3.1-Pro"
QWEN = "Qwen/Qwen4-35B-A3B"
MODELS = [FLASH, PRO, KIMI, QWEN, "zai-org/GLM-5.3-Flash"]
SLOTS = {"model": FLASH, "sonnetModel": FLASH, "opusModel": PRO, "haikuModel": FLASH, "smallFastModel": FLASH}
ENV = {"ANTHROPIC_MODEL": FLASH, "CCR_CLAUDE_CODE_MODEL": FLASH, "CODEXL_CLAUDE_CODE_MODEL": FLASH,
       "ANTHROPIC_DEFAULT_SONNET_MODEL": FLASH, "ANTHROPIC_DEFAULT_OPUS_MODEL": PRO,
       "ANTHROPIC_DEFAULT_HAIKU_MODEL": FLASH}
URLS = ["https://api.deepinfra.com/v1/openai", "https://api.deepinfra.com/anthropic"]


def copy_db(src, dst):
    a, b = sqlite3.connect(src), sqlite3.connect(dst)
    with b:
        a.backup(b)
    a.close()
    b.close()


def apply(url, key):
    db = sqlite3.connect(DB)
    with db:
        for row, raw in db.execute("select key, value_json from app_config").fetchall():
            cfg = json.loads(raw)
            if "Providers" not in cfg:
                continue
            cfg["Providers"] = [p for p in cfg["Providers"] if p["name"] != "deepinfra"]
            cfg["Providers"].append({"name": "deepinfra", "api_base_url": url, "api_key": key,
                                     "models": MODELS, "enabled": True})
            cfg["preferredProvider"] = "deepinfra"
            profile = cfg.setdefault("profile", {})
            profile["enabled"] = True
            profiles = profile.setdefault("profiles", [])
            code = next((p for p in profiles if p.get("name") == "code"), None)
            code = code or next((p for p in profiles if p.get("id") == "default-claude-code"), None)
            if code is None:
                code = {"id": "default-claude-code", "agent": "claude-code",
                        "settingsFile": "~/.claude/settings.json"}
                profiles.append(code)
            # "ccr" + "cli" keeps plain claude and the Claude desktop app on Anthropic
            code.update({"name": "code", "enabled": True, "scope": "ccr", "surface": "cli"})
            code.setdefault("env", {})["CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY"] = "1"
            targets = [code] + ([profile["claudeCode"]] if "claudeCode" in profile else [])
            for target in targets:
                target.update({k: f"deepinfra/{v}" for k, v in SLOTS.items()})
            db.execute("update app_config set value_json = ? where key = ?", (json.dumps(cfg), row))
    db.close()
    if SETTINGS.exists():
        settings = json.loads(SETTINGS.read_text(encoding="utf-8-sig"))
        settings.setdefault("env", {}).update({k: f"deepinfra/{v}" for k, v in ENV.items()})
        settings["env"]["CLAUDE_CODE_AUTO_COMPACT_WINDOW"] = "120000"
        SETTINGS.write_text(json.dumps(settings, indent=2), encoding="utf-8")


def run(ccr, *args, timeout=60):
    try:
        subprocess.run([ccr, *args], timeout=timeout, stdin=subprocess.DEVNULL,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        pass


def passed(since):
    usage = sqlite3.connect(CCR / "usage.sqlite")
    rows = usage.execute("select status_code from usage_events where provider = 'deepinfra' "
                         "and created_at >= ?", (since,)).fetchall()
    usage.close()
    for (code,) in rows:
        print(f"    DeepInfra answered with status {code}")
    return any(code == 200 for (code,) in rows)


def configured():
    if not DB.exists():
        return False
    db = sqlite3.connect(DB)
    rows = db.execute("select value_json from app_config").fetchall()
    db.close()
    for (raw,) in rows:
        cfg = json.loads(raw)
        if any(p.get("name") == "deepinfra" for p in cfg.get("Providers", [])):
            return any(p.get("name") == "code" and p.get("model", "").startswith("deepinfra/")
                       for p in cfg.get("profile", {}).get("profiles", []))
    return False


def main():
    ccr = shutil.which("ccr")
    if not ccr:
        sys.exit("ccr not found. Nothing changed.")
    if "--if-needed" in sys.argv and configured():
        print("  [skip] ccr code already on DeepInfra")
        return 0
    if not DB.exists():
        run(ccr, "ui", "--no-open")
        time.sleep(5)
        run(ccr, "stop")
    if not DB.exists():
        sys.exit("CCR has no config yet. Run `ccr ui` once, then run this again.")
    key = getpass.getpass("Paste your DeepInfra key (right-click pastes, nothing shows), then Enter: ").strip()
    if len(key) < 20 or " " in key:
        sys.exit("That doesn't look like a key. Nothing changed.")
    print("Close any open `ccr code` window now.")
    run(ccr, "stop")
    backup = CCR / "config.sqlite.before-deepinfra"
    copy_db(DB, backup)
    old_settings = SETTINGS.read_bytes() if SETTINGS.exists() else None
    try:
        for url in URLS:
            print(f"Trying {url} ...")
            apply(url, key)
            run(ccr, "ui", "--no-open")
            since = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
            run(ccr, "code", "--", "-p", "Reply with the word OK", timeout=180)
            time.sleep(5)
            if passed(since):
                print("DONE. `ccr code` is on DeepInfra.")
                return 0
            run(ccr, "stop")
    except Exception as error:
        print(f"    error: {type(error).__name__}: {error}")
    run(ccr, "stop")
    copy_db(backup, DB)
    if old_settings is not None:
        SETTINGS.write_bytes(old_settings)
    run(ccr, "ui", "--no-open")
    print("FAILED. Put your old settings back. Tell Claude what printed above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
