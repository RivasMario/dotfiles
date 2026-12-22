---
name: decomp-crew
description: Tiered reverse-engineering and byte-matching workflow that routes small lookups and diffs to cheap models, function matching and struct recovery to mid models, and hard codegen escalations to a strictly capped big model. Use for decomp, binary analysis, Ghidra/REA inspection, and MSVC/x86/x64 function matching.
---

# Decomp Crew — Cost-First Tiered RE Workflow

Route every step to the smallest model tier that can do it reliably. Keep the main thread lean and caveman-terse.

## Agent Roster & Tiers

| Step | Agent | Tier (`ccr code` / DeepInfra) | Turn Cap | Purpose |
|---|---|---|---|---|
| 1. Scout | `re-scout` | `haiku` (`Qwen4-35B-A3B`) | 12 | Files, symbols, strings, xrefs, logs, read-only Ghidra/REA queries, checking `HANDOFF.md`/`PLAN.md`/`LESSONS.md` |
| 2. Verify / Diff | `re-diff` | `haiku` (`Qwen4-35B-A3B`) | 10 | `dkit.matchcc`, `dkit.names.check`, `dkit.names.score`, build/test/asm diff summaries (no MCP bloat) |
| 3. Structs | `re-struct` | `sonnet` (`DeepSeek-V4.1-Flash`) | 15 | Recover struct field offsets, vtables, RTTI, calling conventions before guessing casts |
| 4. Match | `re-matcher` | `sonnet` (`DeepSeek-V4.1-Flash`) | 18 | Single-function C/C++ compile-diff loop (stops after 5 tries without improvement; no MCP bloat) |
| 5. Escalate | `re-escalate` | `opus` (`Kimi-K3.1-Pro`) | **10 (hard cap)** | ONLY after `re-matcher` stalls or for hard crypto/obfuscation/codegen puzzles; max 4 hypotheses, never parallel |

## Standard Loop

1. **Orient cheap:** Use `re-scout` to check project handoff/lessons notes and fetch ONLY the target function's VA, asm, callees, and strings. Never dump whole files into main context.
2. **Types first if messy:** If the function dereferences unknown offsets or vtables, run `re-struct` once to lock down offsets before attempting a match.
3. **Match one function:** Hand `re-matcher` the exact VA, asm, known struct/callee signatures, and target file. One function per agent call.
4. **Verify cheap:** Use `re-diff` for batch summaries (`matchcc --summary`), naming gates (`dkit.names.check`), and build checks.
5. **Escalate sparingly:** Invoke `re-escalate` ONLY when `re-matcher` stalls AND the function is worth the Opus cost. Pass it ONLY:
   - Target asm + VA
   - Best C attempt + exact first divergence
   - List of hypotheses `re-matcher` already tried
   Never run `re-escalate` in parallel.

## Cost & Hygiene Guardrails

- **Trivial one-step lookups:** Do them directly; don't spawn a subagent for a single `Read` or `Grep`.
- **No blind parallel fan-out:** Only parallelize truly independent jobs when explicitly asked for a batch. Never parallelize `re-escalate`.
- **Bulk/mechanical naming:** Offload to local/home GPU jobs (e.g. Ollama / `pn-namer-v1`), never paid cloud tokens.
- **No fabricated names:** Engine names must come from evidence (strings, RTTI, vtables, cross-game matches, symbols).
- **Exact progress terms:** Follow project `TERMINOLOGY.md` when present (Surveyed / Structured / Attributed / Elucidated / Matched / Rebuildable — never loosely say "decompiled").
- **Clean scratch files:** Delete temporary `.scratch*` / test files before finishing or committing.
