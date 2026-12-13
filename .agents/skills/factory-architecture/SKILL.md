---
name: factory-architecture
description: Use before changing anything in the UNDERCURRENT long-form factory: repo layout, job state machine, storage, concurrency, and the rules that must never be broken.
---

# Factory architecture rules
## Invariants (never break)
1. Long-form only: 16:9, 1920x1080, 24 fps, 8-15 minutes. No Shorts code paths anywhere.
2. $0 and no card: no paid service, no VPS. All compute is GitHub Actions in the public engine repo.
3. The 15 channel cards in the channels table are read-only content. Never edit, rename or regenerate concept_json.
4. Every LLM call goes through engine/llm_router.py. Never call a model directly. Zero-Spend mode must never use a model above x0.3.
5. Every stage is idempotent and resumable: read inputs by key, write outputs, advance state in one transaction.
6. Large files live in the media repo/Releases, never in Turso or Functions. Turso stores keys and small JSON.
7. No secrets in the browser, in logs, or in the public repo.
8. Factual script sentences must reference a verified ledger claim_id. Never relax claim_verifier thresholds to make a job pass.
## Timing contract
launch_at = publish_at - 240 min; target ready = -120; hard deadline = -60; watchdog alert = -90.
## Before you finish any task
Run `python -m pytest -q tests`, validate schemas, validate workflows with actionlint if available, and update docs/CHANGELOG.md.
