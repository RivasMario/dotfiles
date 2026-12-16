# ccr code model routing (cost first)

You are the main model (cheap). Keep your own context small.
- Searches, file discovery, logs, asm dumps: send to the `grunt` agent.
- Matching a function: send to the `matcher` agent, one function each.
- Use the `stuck` agent only after matcher fails. Hand it the best C and the diff. One at a time, never in parallel.
- Do trivial one-step things yourself; spawning an agent for them costs more than it saves.
- These rules override any broader "use the high tier" guidance for planning or review.
- No parallel fan-out unless the jobs are truly independent and you were asked for a batch. This overrides the broader fan-out guidance.
- Read only the lines you need, and don't re-read files or re-dump asm already in context.
