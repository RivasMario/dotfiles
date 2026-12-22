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
    or os.environ.get("ANTHROPIC_MODEL", "deepinfra/deepseek-ai/DeepSeek-V4.1-Flash-1214")
)
cwd = data.get("workspace", {}).get("current_dir") or os.getcwd()
folder = os.path.basename(cwd.rstrip("\\/")) or cwd
ctx_pct = data.get("context_window", {}).get("used_percentage")

# Song Celadon & Imperial Jade (青瓷翡翠) + Cinnabar Seal ANSI palette
BG_JADE = "\x1b[48;2;18;92;64m"
BG_MODEL = "\x1b[48;2;12;42;34m"
BG_SEAL = "\x1b[48;2;180;42;34m"
FG_GOLD = "\x1b[38;2;255;215;95m"
FG_CELADON = "\x1b[38;2;143;211;184m"
FG_JADE = "\x1b[38;2;64;224;152m"
FG_CINNABAR = "\x1b[38;2;240;100;80m"
FG_WHITE = "\x1b[38;2;237;245;240m"
DIM = "\x1b[2m"
BOLD = "\x1b[1m"
RESET = "\x1b[0m"

# Color-code active model pill by tier (HIGH=cinnabar, MID=jade, LOW=celadon)
m_low = model.lower()
if any(k in m_low for k in ("pro", "opus", "max", "kimi")):
    model_fg = FG_CINNABAR
elif any(k in m_low for k in ("qwen-4-35b", "haiku", "glm-5-3-flash")):
    model_fg = FG_CELADON
else:
    model_fg = FG_JADE

badge = f"{BG_JADE}{FG_GOLD}{BOLD} 🐉 青瓷 · DEEPINFRA {RESET}"
model_part = f"{BG_MODEL}{model_fg}{BOLD} {model} {RESET}"
dir_part = f"{FG_CELADON}{folder}{RESET}"
parts = [badge, model_part, dir_part]
if ctx_pct is not None:
    pct = int(round(ctx_pct))
    pct_color = FG_CINNABAR if pct >= 70 else FG_GOLD
    parts.append(f"{pct_color}ctx {pct}%{RESET}")

print(f" {DIM}│{RESET} ".join(parts))
