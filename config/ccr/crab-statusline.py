import json
import os
import sqlite3
import sys
import time
import urllib.request
from pathlib import Path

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

ctx = data.get("context_window") or {}
ctx_pct = ctx.get("used_percentage")
ctx_size = ctx.get("context_window_size") or 0

# Auto-compact cap (matches CLAUDE_CODE_AUTO_COMPACT_WINDOW in settings.json)
# Settings env vars are not always in the statusline process env, so fall back to reading them.
cap = 0
raw_cap = os.environ.get("CLAUDE_CODE_AUTO_COMPACT_WINDOW", "").strip()
if raw_cap.isdigit():
    cap = int(raw_cap)
if cap <= 0:
    try:
        import json as _json
        _p = Path(os.environ.get("APPDATA", "")) / "claude-code-router" / "profiles" / "default-claude-code" / "claude" / "settings.json"
        cap = int(_json.loads(_p.read_text(encoding="utf-8")).get("env", {}).get("CLAUDE_CODE_AUTO_COMPACT_WINDOW", "0"))
    except Exception:
        cap = 0
if cap <= 0:
    cap = 120_000

# Best estimate of current context tokens in use
used_tokens = None
cur = ctx.get("current_usage")
if isinstance(cur, dict):
    total_cur = (
        (cur.get("input_tokens") or 0)
        + (cur.get("cache_creation_input_tokens") or 0)
        + (cur.get("cache_read_input_tokens") or 0)
    )
    if total_cur > 0:
        used_tokens = int(total_cur)
if used_tokens is None and ctx_pct is not None and ctx_size > 0:
    used_tokens = int(round((ctx_pct / 100.0) * ctx_size))


def fmt_k(n):
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1000:
        return f"{int(round(n / 1000))}k"
    return str(int(n))


def cents(x):
    return int(round(x * 100))


def get_deepinfra_balance(ttl=60):
    """Fetch remaining DeepInfra balance with a 60s local cache."""
    ccr_home = (
        Path(os.environ["APPDATA"]) / "claude-code-router"
        if os.name == "nt"
        else Path.home() / ".claude-code-router"
    )
    cache_file = ccr_home / "cache" / "deepinfra-balance.json"
    now = time.time()
    if cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if now - cached.get("ts", 0) < ttl:
                return cached.get("remaining")
        except Exception:
            pass
    db_file = ccr_home / "config.sqlite"
    if not db_file.exists():
        return None
    try:
        con = sqlite3.connect(str(db_file))
        row = con.execute("SELECT value_json FROM app_config WHERE key='default'").fetchone()
        con.close()
        if not row:
            return None
        cfg = json.loads(row[0])
        di = next((p for p in cfg.get("Providers", []) if p.get("name") == "deepinfra"), None)
        if not di or not di.get("api_key"):
            return None
        req = urllib.request.Request(
            "https://api.deepinfra.com/payment/checklist",
            headers={"Authorization": f"Bearer {di['api_key']}"},
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            info = json.loads(resp.read().decode("utf-8"))
        # Stripe balance is negative when in credit (e.g. -20.0 = $20 credit)
        credit = -float(info.get("stripe_balance") or 0.0)
        recent = float(info.get("recent") or 0.0)
        remaining = credit - recent
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(
            json.dumps({"ts": now, "remaining": remaining, "credit": credit, "recent": recent}),
            encoding="utf-8",
        )
        return remaining
    except Exception:
        return None


# Song Celadon & Imperial Jade (青瓷翡翠) + Cinnabar Seal ANSI palette
BG_JADE = "\x1b[48;2;18;92;64m"
BG_MODEL = "\x1b[48;2;12;42;34m"
FG_GOLD = "\x1b[38;2;255;215;95m"
FG_CELADON = "\x1b[38;2;143;211;184m"
FG_JADE = "\x1b[38;2;64;224;152m"
FG_CINNABAR = "\x1b[38;2;240;100;80m"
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

warn_level = 0  # 0=chill, 1=heads-up, 2=panic
if used_tokens is not None:
    left = cap - used_tokens
    ratio = used_tokens / cap if cap > 0 else 0
    if ratio >= 0.85 or left <= 0:
        c = FG_CINNABAR
        warn_level = max(warn_level, 2)
    elif ratio >= 0.60:
        c = FG_GOLD
        warn_level = max(warn_level, 1)
    else:
        c = FG_JADE
    if left <= 0:
        parts.append(f"{c}{BOLD}{fmt_k(used_tokens)}/{fmt_k(cap)} · COMPACT!{RESET}")
    else:
        parts.append(f"{c}{fmt_k(used_tokens)}/{fmt_k(cap)} · {fmt_k(left)} left{RESET}")
elif ctx_pct is not None:
    pct = int(round(ctx_pct))
    pct_color = FG_CINNABAR if pct >= 70 else FG_GOLD
    if pct >= 85:
        warn_level = max(warn_level, 2)
    elif pct >= 60:
        warn_level = max(warn_level, 1)
    parts.append(f"{pct_color}ctx {pct}%{RESET}")

bal = get_deepinfra_balance()
if bal is not None:
    if bal < 2:
        bc = FG_CINNABAR
        warn_level = max(warn_level, 2)
    elif bal < 5:
        bc = FG_GOLD
        warn_level = max(warn_level, 1)
    else:
        bc = FG_JADE
    parts.append(f"{bc}${bal:.2f} left{RESET}")

# Reactive Sprocket (fungal shop gremlin) on the right edge — 0 LLM tokens
# Quips name the actual thing to watch: which meter is high, by how much, what to do.
tick = int(time.time() // 20) + (used_tokens or 0)
is_heavy = any(k in m_low for k in ("pro", "opus", "max", "kimi"))

ctx_level = 0  # 0=chill, 1=ctx heads-up, 2=ctx panic (set below from warn math)
if used_tokens is not None:
    ratio = used_tokens / cap if cap > 0 else 0
    if ratio >= 0.85 or cap - used_tokens <= 0:
        ctx_level = 2
    elif ratio >= 0.60:
        ctx_level = 1
elif ctx_pct is not None:
    if ctx_pct >= 85:
        ctx_level = 2
    elif ctx_pct >= 60:
        ctx_level = 1

bal_level = 0  # 0=chill, 1=balance heads-up, 2=balance panic
if bal is not None:
    if bal < 2:
        bal_level = 2
    elif bal < 5:
        bal_level = 1


def ctx_line(ratio):
    pct = int(round(ratio * 100))
    if ratio >= 0.85:
        return f"(°Д°)! ctx {pct}% — /compact or /clear NOW"
    if ratio >= 0.60:
        return f"(•_•) ctx {pct}% — wrap up, compact soon"
    return f"(^‿^) ctx {pct}%, {fmt_k(max(cap - used_tokens, 0))} headroom"


def bal_line(b):
    if b < 2:
        return f"(╯°□°)╯ wallet ${b:.2f} — top up, burn is ~$1/hr"
    if b < 5:
        return f"(¬_¬) wallet ${b:.2f} — light session only"
    return f"(•‿•) wallet ${b:.2f}, cookin'"


# Face character stays one emoji; the quip names the actual thing to watch.
face = "🍄"

# Pick the worst active alarm; ctx beats balance at the same level (blocks work immediately).
if ctx_level == 2 or bal_level == 2:
    if ctx_level == 2:
        r = (used_tokens / cap) if cap > 0 else (ctx_pct or 0) / 100
        quip = ctx_line(r)
    else:
        quip = bal_line(bal)
    sprocket = f"{FG_CINNABAR}{BOLD}{face} {quip}{RESET}"
elif ctx_level == 1 or bal_level == 1:
    if ctx_level == 1:
        r = (used_tokens / cap) if cap > 0 else (ctx_pct or 0) / 100
        quip = ctx_line(r)
    else:
        quip = bal_line(bal)
    sprocket = f"{FG_GOLD}{face} {quip}{RESET}"
elif is_heavy:
    quip = "opus out — watch cost" if bal is not None else "big gun out"
    sprocket = f"{FG_GOLD}{face} {DIM}{quip}{RESET}"
else:
    # Chill: show whichever meter has more room to complain about
    if used_tokens is not None and cap > 0:
        quip = ctx_line(used_tokens / cap)
    elif bal is not None:
        quip = bal_line(bal)
    else:
        quip = "nice cache"
    sprocket = f"{FG_JADE}{face} {DIM}{quip}{RESET}"
parts.append(sprocket)

print(f" {DIM}│{RESET} ".join(parts))
