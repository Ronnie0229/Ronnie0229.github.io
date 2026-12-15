# NEXT HANDOFF — Website S4 V2 Consumer Migration

Status: READY_FOR_GIT_CLOSURE
Task: RONNIECROSS_VOICE_AI_V2_CONSUMER_MIGRATION_20261215
Exact workspace: ws_6ac747aba49f3837b3ab49ce
Task path: docs/tasks/20261215-voice-ai-v2-consumer-migration/TASK.md

## Verified current truth

- V1/V2 compatibility repair is implemented. New durable workflows create explicit V2 descriptors with language="zh".
- V1 descriptors and terminal V1 job/result/artifact identities remain readable. New V1 submissions are rejected; pending V1 jobs fail closed before provider access because the V1 production endpoint is retired.
- Focused S4 runner + V2 provider: 65/65 PASS.
- S4 + provider + workflow + S5 combined: 79/79 PASS.
- Full Website Python suite: 197/197 PASS.
- V2 Canary evidence and live local V2 service were freshly revalidated read-only. No new TTS, service restart, publication, NAS/R2, email, deployment or automation activation occurred.
- Exact details and hashes are in RESULT.md and V2_PRODUCTION_CANARY_RECEIPT.json.

## Remaining execution

Only Git closure and current-status/index updates remain:
1. Preserve every unrelated pre-existing dirty path.
2. Stage the task-owned paths exactly. In scripts/read_aloud_workflow.py, stage only the two V2 descriptor-factory hunks; the remaining pre-existing automation changes are out of scope.
3. Verify staged diff, commit the task write-set, and ordinary non-force push the task branch.
4. Integrate only the task commit into canonical Website main using the project branch/worktree policy. The construction branch is 80 commits behind origin/main; do not rebase, reset, force-push or stage broadly.
5. Verify local/remote SHA and update STATUS.md, docs/tasks/current.md, TASK.md and RESULT.md with the final commit/push/integration disposition.
6. Revoke this task's temporary authority and complete applicable TASK_FULL_CLOSEOUT_PROTOCOL_V1 checks. Do not close the historical new-post automation finding or activate its selector.

Owner has already authorized exact-path task commit and ordinary non-force push in TASK.md. Do not ask again unless a real authority/scope conflict is discovered.
