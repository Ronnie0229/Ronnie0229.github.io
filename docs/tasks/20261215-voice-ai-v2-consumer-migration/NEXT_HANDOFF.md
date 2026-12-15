# NEXT HANDOFF — Website S4 V2 Consumer Migration

Status: CANONICAL_MAIN_PUSH_PENDING
Task: RONNIECROSS_VOICE_AI_V2_CONSUMER_MIGRATION_20261215
Exact workspace: ws_24bb9de8a7d62a054469455b
Task path: docs/tasks/20261215-voice-ai-v2-consumer-migration/TASK.md

## Verified current truth

- V1/V2 compatibility repair is implemented. New durable workflows create explicit V2 descriptors with language="zh".
- V1 descriptors and terminal V1 job/result/artifact identities remain readable. New V1 submissions are rejected; pending V1 jobs fail closed before provider access because the V1 production endpoint is retired.
- Focused S4 runner + V2 provider: 65/65 PASS; combined S4 + provider + workflow + S5: 79/79 PASS; construction-worktree full suite: 197/197 PASS; canonical main full Python suite: 364/364 PASS.
- V2 Canary evidence and live local V2 service were freshly revalidated read-only. No new TTS, service restart, publication, NAS/R2, email, deployment or automation activation occurred.
- Task branch commit 15f85f138ec04afbc2c083619fe6b2bf7cef0db7 is pushed and remote-verified.
- Canonical main integration commit 653395473eed4cad647013b6e286b32f009fa0d9 is created by exact cherry-pick. STATUS.md and docs/tasks/current.md are updated on canonical main.

## Only remaining step

1. Review and commit only the closure task files plus STATUS.md and docs/tasks/current.md.
2. Run git diff --cached --check; ordinary non-force push origin main.
3. Independently read origin/main and verify it equals canonical local HEAD.
4. Update RESULT.md and TASK.md to CLOSED / FULL_CLOSEOUT_PASS; expire the task-scoped COMMIT/PUSH authority.
5. Final verify canonical main clean, task branch remote SHA unchanged, and construction worktree unrelated dirty paths preserved.

No new TTS/ASR, runtime restart, production mutation, article publication, NAS/R2, email, deployment, new-post activation, rebase, reset, amend, force-push or broad staging is authorized or needed.
