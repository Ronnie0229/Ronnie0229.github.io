# VOICE_AI V2 Consumer 迁移 — Website S4 bounded task

- Task ID: RONNIECROSS_VOICE_AI_V2_CONSUMER_MIGRATION_20261215
- Owner: Website
- Role: MASTER
- Exact workspace: ws_6ac747aba49f3837b3ab49ce
- Branch: task/article-read-aloud-new-post-automation-20261011
- Date: 2026-12-15
- Status: CLOSED / FULL_CLOSEOUT_PASS

## 1. Owner decision

Website Owner's current approval: “推进到正式生产切换完成”。本 task 仅承接 Website S4 到 VOICE_AI V2 的 Consumer contract migration；不得借此激活尚未通过其独立生产准入的 new-post automation。

## 2. Baseline and preservation

- This is the exact existing Read-Aloud construction worktree, not canonical Website main.
- At task start branch HEAD was 14db307; the worktree already contained unrelated pre-existing modified/untracked files from the 2026-10-11 Read-Aloud automation construction. Preserve every pre-existing dirty path exactly. Do not reset, clean, stash, stage broadly, overwrite or claim them.
- The exact S4 runner and S4 test files were clean at task start.
- Existing historical Read-Aloud audit verdicts remain immutable, including the 2026-10-13 BLOCKED_MATERIAL_FINDINGS / TARGETED_REMEDIATION_REQUIRED for the old exact-one new-post automation pilot. This V2 adapter migration does not satisfy or rewrite that task's F-06 or activate future-post automation.

## 3. Exact Website write-set

Primary source:
- scripts/read_aloud_s4_runner.py
- scripts/read_aloud_s4_v2_provider.py

One-time source migration utility/evidence:
- docs/tasks/20261215-voice-ai-v2-consumer-migration/apply_s4_v2_patch.py

Tests:
- scripts/tests/test_read_aloud_s4_runner.py
- scripts/tests/test_read_aloud_s4_v2_provider.py

Task evidence:
- docs/tasks/20261215-voice-ai-v2-consumer-migration/**

Project status/index updates only at final closure, by exact additive edits:
- STATUS.md
- docs/tasks/current.md

The initial scope excluded scripts/read_aloud_workflow.py. A necessary compatibility blocker was proven by the full 196-test run: the existing durable workflow descriptor factory still paired the V1 schema with the V2 contract ID, and the historical S5 regression fixture still constructed V1 jobs for a now-retired production submit path. Owner's current request explicitly requires preserving the workflow's established lifecycle while migrating new requests to V2. Therefore this task's exact bounded write-set is extended only by:
- scripts/read_aloud_workflow.py: change the descriptor factory for newly started workflows to explicit V2 schema + language="zh"; preserve the existing workflow state machine and all unrelated pre-existing dirty hunks.
- scripts/tests/test_read_aloud_s5_activation.py: update the isolated provider fixture to exercise V2 lineage and explicit zh; no production call.
No other Website source or workflow file may be changed. Publication bridges, new-post selectors, automation activation scripts, notification workflows, content publication code, Cloudflare Functions/config, articles, NAS, R2 and email paths remain excluded.

## 4. Required migration

1. Add a versioned V2 S4 provider contract and explicit language identity. Current Website read-aloud article text is Chinese; new jobs must send language="zh". Preserve V1 descriptor/job parsing for historical jobs, but no new V1 request may be created.
2. Replace the synchronous POST /v1/speech provider call with V2:
   - POST /v2/productions using stable parent-derived request_id, exact text and language;
   - poll GET /v2/jobs/{job_ref}?operation=production.create&request_id=...;
   - read Production/Manifest/Chunks;
   - create initial generation for each Chunk, poll each deterministic job identity;
   - merge the frozen manifest revision, poll the merge job;
   - read merge identity and download GET /v2/artifacts/{artifact_ref}.
3. Derive stable child request IDs from the immutable parent Website job identity plus operation and Chunk identity. A retry, timeout, process restart or unknown response must reconcile the same V2 request/job; never create a second generation under a new ID.
4. Persist enough V2 provenance in the S4 terminal job to correlate Website job → V2 production → manifest revision → chunk generation/job refs → merge → artifact ref/SHA. Do not store source text or credentials in receipts beyond the existing Website retention contract.
5. Validate Content-Type, ETag, X-Artifact-SHA256, byte count and local SHA. Keep the S4 local artifact cache's exact bytes/hash checks.
6. Readiness remains loopback-only and uses the V2 /ready contract.
7. No V1 new production. Historical V1 jobs/artifact identities remain readable if required; preserve chronology.

## 5. Explicit exclusions

- Do not activate the unattended new-post selector or any future-post permission.
- Do not run the historical exact-one Patrick pilot, do not call the old pilot grant, and do not modify/close its BLOCKED audit finding.
- No article publication, audioUrl binding, NAS WAV archive, R2 MP3 upload, player release, email, deployment, or new article trigger.
- No historical article backfill, no new daemon/scheduler/platform, no second Website authority or job queue.
- No change to Website article authorization, article/render SHA, operation_id, generation_epoch, S4 durable claim, release or notification authority.
- No model download, voice cloning, new reference audio, or remote VOICE_AI access.

## 6. Verification and acceptance

- Add strict tests for V2 submit, stable child request IDs, 202/poll terminal transitions, job replay, UNKNOWN reconciliation, request/payload mismatch, multi-Chunk production, merge, artifact headers/SHA, wrong-owner/not-found, timeouts and process re-entry.
- Verify legacy V1 job parsing/readback remains compatible and does not issue a V1 POST.
- Run focused S4 tests, relevant full Read-Aloud tests, full Python tests and Astro build where dependencies permit; retain failures and rerun evidence.
- Local integration against the VOICE_AI V2 ASGI app must prove the entire S4 flow without external network or production TTS first.
- After VOICE_AI V2 native service cutover is independently ready, perform one bounded real V2 S4 canary under the parent task's exact one-request budget. Canary is generation + artifact readback only; no NAS/R2/site/email/publication.
- Do not claim the entire Read-Aloud unattended automation is production-ready.

## 7. Git and release

Owner authorizes exact-path commit and ordinary non-force push for this task's reviewed S4 source/test/task/status changes after verification and ancestry checks. Do not include any pre-existing dirty path. Because this worktree is on a construction branch behind current canonical main, do not push it directly as production main; reconcile against current canonical main and integrate only the exact task commit(s) using the Website project's branch/worktree policy. No force push, reset, rebase or broad staging. Static-site deployment is not required for this local S4 runner-only change unless source review proves an actual deployed surface changed.

## 8. Closure

Record exact source/test diffs, test results, V2 API contract ID, canary request/job/production/chunk/manifest/merge/artifact identities and SHA, replay count, and Git integration result. Update Website STATUS.md and docs/tasks/current.md by exact additive edits. Preserve all pre-existing dirty paths and historical automation audit verdicts.

## 9. Final closeout disposition

- Implementation and acceptance: PASS; construction worktree full suite 197/197, canonical main full Python suite 364/364, S4 focused 65/65.
- Task commit 15f85f138ec04afbc2c083619fe6b2bf7cef0db7 pushed and independently read back from origin/task/article-read-aloud-new-post-automation-20261011.
- Canonical main integration commit 653395473eed4cad647013b6e286b32f009fa0d9 created by exact cherry-pick; closure documentation/status/index commits were pushed and the final origin/main readback matched local HEAD.
- Dynamic Root/Workstream authority registry, generic task registry and task selector control plane are NOT_APPLICABLE; no separate Website-wide records were found. The separate new-post selector and historical blocked finding remain untouched.
- Task-specific TTS/canary authority is consumed. The exact COMMIT/PUSH authority was revoked after final main remote SHA verification. No remaining TTS/ASR budget or temporary credential exists.
- Final phase: CLOSED / FULL_CLOSEOUT_PASS. Ordinary main push and independent remote SHA readback matched; task-specific COMMIT/PUSH authority is consumed and revoked.
