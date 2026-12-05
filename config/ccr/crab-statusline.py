import json
import os
import sys

# Ensure UTF-8 output on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

raw = sys.stdin.read().strip()
data = {}
if raw:
    try:
        data = json.loads(raw)
    except Exception:
        pass

model = (
    data.get("model", {}).get("display_name")
    or data.get("model", {}).get("id")
    or os.environ.get("ANTHROPIC_MODEL", "venice/qwen-4-35b-a3b")
)
cwd = data.get("workspace", {}).get("current_dir") or os.getcwd()
folder = os.path.basename(cwd.rstrip("\\/")) or cwd
ctx_pct = data.get("context_window", {}).get("used_percentage")

# Imperial Red & Gold ANSI palette
BG_RED = "\x1b[48;2;155;20;20m"
FG_GOLD = "\x1b[38;2;255;215;0m"
FG_RED = "\x1b[38;2;255;90;75m"
FG_CREAM = "\x1b[38;2;255;235;205m"
DIM = "\x1b[2m"
BOLD = "\x1b[1m"
RESET = "\x1b[0m"

badge = f"{BG_RED}{FG_GOLD}{BOLD} 🦀 大闸蟹 VENICE {RESET}"
model_part = f"{FG_GOLD}{BOLD}{model}{RESET}"
dir_part = f"{FG_CREAM}{folder}{RESET}"
parts = [badge, model_part, dir_part]
if ctx_pct is not None:
    parts.append(f"{FG_RED}ctx {int(round(ctx_pct))}%{RESET}")

print(f" {DIM}│{RESET} ".join(parts))
