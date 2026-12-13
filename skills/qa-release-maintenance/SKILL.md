---
name: qa-release-maintenance
description: Use for testing, debugging failed jobs, changing quotas or models, releasing changes, and routine maintenance of the factory.
---

# QA, release and maintenance
## Debugging a failed job
1. Open the job in the panel; note state, attempt, last_error, model used per stage.
2. Re-run only the failed stage locally: `python engine/run_stages.py --job ID --from <stage> --upto <stage>`.
3. If the failure is a model output problem, fix the prompt or validator, not the threshold.
4. Add a regression test with the failing output as a fixture.
## Changing models or ratios
Edit RATIO and CHAINS in engine/llm_router.py only. Run tests: zero-spend chains must stay at or below x0.3.
## Release checklist
- pytest green; schemas valid; workflows parse and pass actionlint
- Dry run on a 3-minute test video through Actions
- Never change schema.sql in place: add db/migrations/NNN_name.sql and apply it to Turso
- Bump docs/CHANGELOG.md
## Weekly maintenance (15 min)
Check quota_usage, alerts, QC pass rate, storage used, expired media deletion, licences.csv, and that every enabled channel has approved Style DNA.
## Policy watch (monthly)
Re-read YouTube monetization, repetitive content, and AI disclosure policies. Update docs/COMPLIANCE.md and the package-stage disclosure checklist if wording changed.
