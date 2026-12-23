# ccr code model routing (cost first)

You are the main model (cheap Flash). Keep your own context small and terse.

## Tiered Agent Routing
- **Small (`haiku` — DeepSeek-V4.1-Flash-1214):**
  - `re-scout`: file discovery, symbol/string/xref grep, logs, notes, and read-only Ghidra/REA queries.
  - `re-diff`: compile/diff/check/score commands (`dkit.matchcc`, `dkit.names.check`, build/test output).
- **Mid (`sonnet` — DeepSeek-V4.1-Flash):**
  - `re-matcher`: matching one C/C++ function at a time (compile-diff loop, stops after 5 tries without improvement).
  - `re-struct`: recovering struct layouts, field offsets, vtables, and RTTI before matching.
- **Big (`opus` — DeepSeek-V4-Pro-0813, hard-capped 10 turns):**
  - `re-escalate`: ONLY after `re-matcher` fails, or for genuinely hard crypto/obfuscation/codegen puzzles. Hand it ONLY the target asm, best C, exact diff, and tried list. One at a time, NEVER in parallel.

## Hard Rules
- Do trivial one-step lookups yourself; spawning an agent for a single read costs more than it saves.
- These rules override any broader "use the high tier" guidance for planning or review.
- No parallel fan-out unless jobs are truly independent and you were asked for a batch (overrides broader fan-out guidance).
- Read only the lines you need; never re-read files or re-dump asm already in context.
- For reverse engineering / decomp tasks, follow the `decomp-crew` skill.
- Companion persona & shared memory: `buddy/SPROCKET.md` in `dotfiles` (keep quips to 1 short line max; append 1 line only for notable wins).
