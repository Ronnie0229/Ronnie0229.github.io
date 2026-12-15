# RESULT — Website S4 V2 Consumer Migration

Status: COMPATIBILITY_AND_VERIFICATION_PASS / GIT_INTEGRATION_PENDING
Task: RONNIECROSS_VOICE_AI_V2_CONSUMER_MIGRATION_20261215
Workspace: ws_6ac747aba49f3837b3ab49ce
Branch: task/article-read-aloud-new-post-automation-20261011

## Outcome

Website's current durable workflow now creates explicit V2 descriptors with language="zh". The workflow lifecycle/state machine remains intact. S4 new submission accepts V2 only; V1 submissions fail closed with LEGACY_V1_SUBMIT_DISABLED.

Historical V1 compatibility is deliberately split:
- V1 descriptors remain canonicalizable and request identities remain reproducible.
- Existing terminal V1 job/result/artifact identities remain readable; a new regression test covers status/result readback.
- Pending historical V1 jobs cannot resume generation because the VOICE_AI V1 production route is retired; they fail closed before any provider call.
- No V1 POST is re-enabled. Historical V1 artifact GET remains read-only.

The original task scope was minimally extended after the first full-suite run proved that read_aloud_workflow.py still built a V1 descriptor with a V2 contract ID and that the S5 regression fixture still attempted V1 submission. The exact scope extension is recorded in TASK.md. Only the descriptor factory lines were changed in the already-dirty workflow file; all unrelated pre-existing hunks remain untouched.

## Verification

- First post-cutover baseline: 196 tests, 19 errors; root cause was V1 schema + V2 contract mismatch in the workflow descriptor factory and legacy S5 fixtures calling the retired V1 submit path.
- Focused S4 runner + V2 provider: 65/65 PASS.
- Combined S4 + V2 provider + durable workflow + S5 regression: 79/79 PASS.
- Full Website Python suite: 197/197 PASS (original 196 plus one explicit historical V1 terminal-read regression).
- No production TTS was run during compatibility remediation or test reruns.

## Canary and production revalidation (read-only; 2026-12-15)

- Canary receipt: V2_PRODUCTION_CANARY_RECEIPT.json; SHA-256 86de97d6e09b7aad0c115ac47aa55704d77b6096c150711b3cc716cc4eaa8b7e.
- S4 job: e69682c8e7d1271daf4ca0ab3c9c8d3d70adb2136e4ab582042ebbd378fc501b; TERMINAL_PASS.
- Request: rc-readaloud-v2:e69682c8e7d1271daf4ca0ab3c9c8d3d70adb2136e4ab582042ebbd378fc501b.
- Production: production-930050501d7f495195784aeaaf1ac6ef; generation: generation-950a0055481c4ddb844f7d8c55a7d5f3; merge: merge-53f1a8b79b444f4e988f0b8605ef2c7c.
- Manifest revision: 1; Chunk: chunk-0001-a00140429fcf8a18.
- Merged artifact: 975,404 bytes; SHA-256 c1d71766fffd568163cd65d7308f35ba01e8d0a5b11a8b6a87a83b123a9df5c8.
- Fresh GET /v2/artifacts readback returned HTTP 200, audio/wav, Content-Length 975404, ETag and X-Artifact-SHA256 both equal the merged artifact SHA.
- Fresh GET /v2/productions/{id} and /v2/merges/{id} returned the same production/manifest/generation/merge/artifact lineage; merge SUCCEEDED and final QC passed.
- Exact terminal replay count in the original receipt remains 2; same S4 job/artifact and no second generation.
- Current LaunchAgent com.ronnie.voice-ai.local-http-v2 is running as PID 66471; exactly one listener on 127.0.0.1:8765. /health reports VOICE_AI_LOCAL_HTTP_V2 / VOICE_AI_TTS_CONSUMER_CONTRACT_V2 ALIVE; /ready reports READY / worker RUNNING. V1 LaunchAgent label is absent.
- Fresh historical V1 artifact GET returned HTTP 200, audio/wav, 110,937,644 bytes, SHA/ETag/header d39e7ade7de9d4b115c0f8da5986f9465ca94a60913deb0a54b1855544d01323.
- V1 POST retirement HTTP 410 V1_PRODUCTION_RETIRED remains recorded in the immutable Canary receipt; no POST was attempted during this read-only revalidation.
- No production TTS, service restart, article publication, audioUrl binding, NAS/R2 write, player release, email, deployment, historical backfill or new-post automation activation occurred.

## Scope and limitations

This proves the Website S4 → VOICE_AI V2 Chinese production canary and the migrated S4 consumer contract. It does not certify all Website Read-Aloud automation as production-ready, close the historical exact-one pilot finding, or authorize future-post automation. No new Japanese/mixed TTS was performed by this task; existing language qualification evidence remains separate and unchanged. P6 remains outside this task and no P6 validator was run or promoted to PASS.

## Git disposition

- Exact task changes are limited to S4 runner/provider, V2 provider tests, the explicitly extended workflow descriptor hunk, the adapted S5 test fixture, and this task's evidence/status files.
- The construction branch is 80 commits behind local origin/main: HEAD 14db307; origin/main and live origin/main are 27f125d09195668498ab8186a480ae7de0ff1fe0. Remote is https://github.com/Ronnie0229/Ronnie0229.github.io.git.
- The task branch has no remote tracking branch. No reset, rebase, force-push, broad staging or unrelated path staging is allowed.
- Next: stage the exact task paths and only the two workflow descriptor hunks; commit/push the task branch normally; integrate only that task commit into canonical Website main using the project branch/worktree policy; verify the live remote SHA.
