---
name: pipeline-stage-implementation
description: Use when writing or modifying a pipeline stage (topic, research, verify, script, tts, scenes, stitch, qc, package) or its prompt.
---

# Stage implementation guide
## Stage contract
```python
def run(job, ctx) -> StageResult:  # ctx has db, storage, router, channel, style_dna
    # 1. read inputs by key; 2. if outputs already exist and hash matches, return early
    # 3. call ctx.router.run(task, prompt, validate=...) only; 4. validate output against schema
    # 5. write outputs to storage; 6. return StageResult(next_state=..., keys={...})
```
## Rules
- Prompts live in engine/prompts/<stage>.txt exactly as written in the blueprint; code fills {placeholders} only.
- Validation must be strict: JSON parses, matches schema, ids unique, claim ids exist. On failure return to router so it tries the next model.
- Research fetchers use only the domain whitelist and store id, url, retrieved_at, text. Models may cite only given source ids.
- Verifier model must differ from the builder model in the same job.
- Verify gate: pass_ratio >= 0.9 and zero rejected claims, otherwise loop to research, max 2 loops.
- Never invent sources, quotes, statistics or dates. If a fact is not in the ledger, it is not in the script.
## Tests
Every stage gets a unit test with a stub router (see tests/test_engine.py) plus one golden-file test.
