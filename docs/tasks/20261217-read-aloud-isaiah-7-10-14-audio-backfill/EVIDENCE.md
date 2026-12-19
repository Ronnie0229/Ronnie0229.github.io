# EVIDENCE — 单篇有声回填

## 2026-12-19 SITE_MAINTENANCE successor receipt 对齐（PASS）
- Fresh production deployment：`/deployment.json` HTTP 200；commit=`dec9814cfc36815bf6d077e28b7839d8ec3dab20`；builtAt=`2026-12-19T02:27:01.963Z`。
- Canonical page：HTTP 200；`post-86d11781eb303591` 与标题身份标记均存在。
- 原 runtime successor：`SITE_MAINTENANCE / VERIFIED / 4c22d1493a83e944804bb6778444c960223faace`。更新前 byte-identical backup：`[allowed-root]/runtime/read-aloud/website-publication/history/last_website_release-SITE_MAINTENANCE-4c22d149-pre-dec9814.json`；SHA-256=`eb4f047d7bf754fc0e51f0a811a82775909eca94c588ae786b385c27b9f6bf87`。
- 使用现有 `record_pending_under_lock` 创建 successor，再由 `verify_previous_article` 完成验证；最终 runtime receipt=`SITE_MAINTENANCE / VERIFIED / dec9814cfc36815bf6d077e28b7839d8ec3dab20`，`NO_EMAIL / 0`。
- `email-published-posts.yml` 对 dec9814 的 run 查询为 `[]`；`validate_previous_release` 返回 `PREVIOUS_RELEASE_PASS`。
- 仅 runtime receipt 与历史备份有写入；无文章/NAS/R2/Git/deployment/email side effects。旧 BLOCKED chronology 保留。


## 2026-12-17 初始核验
- Owner 授权：明确批准启动此单篇回填并推进线上验收。
- Website canonical workspace：ws_24bb9de8a7d62a054469455b。
- Repository：main / origin/main；初始 Git status clean。
- Article：post-86d11781eb303591；固定文章路径见 TASK.md；frontmatter 当前没有 audioUrl。
- Source WAV：VOICE_AI Revision02 已通过技术验收与用户人耳试听；SHA-256 e98b45153a0f31e225fe51245e799da29a1505c2c9be8911106daafde6b11e0d；110,611,244 bytes；19:12.20。
- VOICE_AI source lineage：production-28dcc536d5ca482bbf6d850fb3ecd46b / revision-55710a5539ac4e95b363b9bca48caf99 / merge-2d9d0244633a4187b75840ff1759961c。
- 目前只做了 Website 文件/状态只读核验与本任务计划文档创建；尚无外部或生产副作用。

## 2026-12-17 previous-release preflight（初始 BLOCKED，chronology 保留）
- 初始 last_website_release receipt：post-0d153ce310d0eebd / commit 7ebd1c87e538011bebea04793208c1f36b6c7f97 / AUDIO_ONLY_UPDATE / PENDING。
- 初始另有 pending intake：post-96857c36a5b473fb / commit 95ff8f9731ce8798acece3580156c142840323ce / AUDIO_RELEASE_PENDING_VERIFY。
- 当前部署 642dd01；两个历史 commit 都是其祖先，但 receipt 与 intake identity 不匹配。既有 verifier 返回 PENDING_RELEASE_RECEIPT_MISMATCH；没有写入 runtime。
- 初始目标文章页面 HTTP 200、无播放器；R2 exact key 404；NAS 已挂载、目标目录不存在。
- 该 BLOCKED 是真实历史状态，后续 closure 不抹去。

## 2026-12-17 独立历史状态对账（PASS_WITH_HISTORICAL_LIMITATION）
- Owner 明确批准独立历史发布状态对账与必要 Website runtime 状态收口。
- 历史 release 95ff8f97：
  - live page：正确 canonical URL，audioUrl 与原生 audio player 均存在。
  - R2：完整 SHA-256 0e08348451d4df69a52bcb2a776dbd2b7dea272dae3d4a0b81d33966e0697791；10,167,789 bytes；完整 readback/Range 206 PASS。
  - NAS：master WAV 存在，122,004,560 bytes；SHA-256 8753ff0043889adf2eab3d65006b6dbaedce7c8fcaa70e3362f5943b10dd09cc，与 workflow manifest 一致。
  - email zero：PASS；current deployment 642dd01 是该 release commit 的后继部署。
  - 对应 workflow、intake、独立 release receipt 已分别收口 COMPLETE / COMPLETE / VERIFIED，verification_mode=DESCENDANT_DEPLOYMENT。原始 intake、workflow、release receipt 已逐字节备份。
- 历史 release 7ebd1c87：
  - live page audioUrl 与原生 player：PASS；email zero：PASS。
  - R2 HEAD：HTTP 200 / audio/mpeg / 4,269,549 bytes / Range supported。
  - 原始 active receipt 没有记录该 MP3 的预期 SHA，也未找到可将其与当前对象做完整 SHA 对账的 surviving workflow proof；因此没有把该历史媒体标为 full SHA verified。原始 PENDING receipt 按字节备份并保留原状态。
- 当前 deployment successor：
  - commit 642dd01ddc1240bd2ce20733e9558889fc77a0b0 的变更仅为 Website V2 closure 两份 docs 文件。
  - 当前 Matt Murton article canonical page HTTP 200，title identity 命中；该 commit 的 NO_EMAIL 终态核验 PASS。
  - 建立 SITE_MAINTENANCE successor receipt，使用现有 verify_previous_article 完成精确部署、live identity 与 email zero 验证，结果 VERIFIED。
  - validate_previous_release 返回 PREVIOUS_RELEASE_PASS；reconciliation ledger 位于 runtime `website-publication/reconciliations/historical-audio-release-reconciliation-2026-12-17.json`。
- 原始 receipt/intake/workflow 备份 SHA：
  - last receipt: 17bea4caaa329830da745c546368538e075214afd86b269483b2100a529da3f0
  - second intake: 50f58c77422e310c8debe04004b7ec90a232219e0a189b761b08822c4ec1d974
  - second release receipt: f5990e388ceb757d7c68b6945bd140f784604bf7f7f2ec27785b00b88f334a4b
  - second workflow: b524e5a2253e0d0a06a90e2383ecfae4aa823c2a654748a21590788f885efde3
- Postcheck：last receipt VERIFIED 且 commit=deployment；previous-release gate PASS；第二条 intake/workflow/release receipt 已关闭；verify_one 无 pending intake。

## 2026-12-17 当前文章 fresh preflight（PASS）
- WAV regular file：PASS；110,611,244 bytes；SHA-256 与冻结值完全匹配。
- Article：post-86d11781eb303591；articleId/title/date 正确；原始文章 SHA-256 bd63cfe0ed644f630257f789f2dcc505fb7bd72fb18fb4a063003a3dd5f73bfc；audioUrl absent。
- Git：branch main；HEAD=origin/main=642dd01ddc1240bd2ce20733e9558889fc77a0b0；worktree 仅有当前任务文档、STATUS/current 状态记录。
- Deployment：/deployment.json HTTP 200，commit=642dd01ddc1240bd2ce20733e9558889fc77a0b0。
- NAS：/Volumes/home 已挂载；canonical safe_title 目标目录不存在；尚未写入。
- R2：目标 key HTTP 404；尚未上传。
- Live target article：HTTP 200；标题存在；无 audioUrl、无 audio player。
- Preflight helper 修复：复用 read_aloud_media_delivery.safe_title；curl 替代本机 Python urllib 网络读取，避免本机 CA trust failure。

## 2026-12-17 NAS WAV archive（PASS）
- NAS master：/Volumes/home/RonnieArchive/ReadAloud/articles/2026-12-06_以赛亚书 7-10-14｜神与我们同在_post-86d11781eb303591/master/2026-12-06_以赛亚书 7-10-14｜神与我们同在_master.wav
- Bytes：110,611,244；SHA-256：e98b45153a0f31e225fe51245e799da29a1505c2c9be8911106daafde6b11e0d；与 source WAV 完全匹配。
- audio-manifest：metadata/audio-manifest.json；SHA-256 19c2a8fb26684ab91b87e03c0a45030450ec3c1c3ec04385a3fb323a32ea75bc。
- Website workflow_id：efe32a1c2ecda6d382d97fd2544589446c4a54c2723a2562c834185e417717f5；render_sha256=9df33c8ff3cd83ffb70a3eb01caed8456b8b0b7dcca18dc102b9d485c4cc6eca。

## 2026-12-17 MP3 conversion / QC（PASS）
- Source：NAS authoritative WAV master（not the local source copy）。
- MP3：24,000 Hz / mono / libmp3lame / 64,000 bps；duration=1,152.200 sec（19:12.20）。
- Bytes：9,218,304；SHA-256：df20d4b80b7ffdb61ef62dba882e5aca1adeced17e0b9a9ec509b6cdd1f678d2。
- FFprobe codec/sample rate/channels/bitrate/duration：PASS；full decode：PASS。

## 2026-12-17 R2 Attempt 01（object created; canonical public cache pending）
- Attempt detail：R2_ATTEMPT_01.md。
- Exact key：audio/articles/post-86d11781eb303591/article.mp3。
- Existing Website uploader returned command success but post-upload verifier raised R2_UPLOADED_NOT_VERIFIED because the public canonical GET received a cached pre-upload 404. No retry/re-upload was performed.
- Direct authenticated Wrangler R2 GET：9,218,304 bytes；SHA-256 df20d4b80b7ffdb61ef62dba882e5aca1adeced17e0b9a9ec509b6cdd1f678d2（PASS）。
- Public HEAD canonical URL：HTTP 200；audio/mpeg；Content-Length 9,218,304；ETag 3e9176e31da9840378a3a5bdca218bac；Accept-Ranges bytes。
- Public GET canonical URL：HTTP 404；CF-Cache-Status HIT；Age observed 102 sec；Cache-Control max-age=14400。
- Cache-busted public GET：HTTP 200；9,218,304 bytes；SHA matches；Range GET：HTTP 206 / 1,024 bytes。
- Cache-Control:no-cache / Pragma:no-cache did not bypass cached 404. Current Wrangler token lacks Cache Purge permission; no purge attempted.
- NAS metadata delivery-receipt.json created append-only; SHA-256 574cc647a53aea8af5a1f84f93cdccf88ef06340487075fd6cdc74985d532a07。
- Disposition：R2 object and origin readback PASS; canonical public URL is WAITING_PUBLIC_AUDIO_CACHE_EXPIRY. No article audioUrl, build, Git or deployment change.

## 2026-12-18 canonical cache expiry and final Website release（PASS）

- Canonical URL without query: GET HTTP 200; Content-Type audio/mpeg; full response 9,218,304 bytes; SHA-256 df20d4b80b7ffdb61ef62dba882e5aca1adeced17e0b9a9ec509b6cdd1f678d2. Response CF-Cache-Status=EXPIRED at first successful uncached canonical GET.
- Canonical Range GET: HTTP 206 / 1,024 bytes. Final post-deployment R2 verification repeated full GET/SHA/bytes/Range and passed.
- Article source: only audioUrl field added; original SHA bd63cfe0ed644f630257f789f2dcc505fb7bd72fb18fb4a063003a3dd5f73bfc. Dist has 317 post pages; target page unique; audio URL count=1; native audio tag count=1; articleId and title present.
- Build: npm run build exit 0. Initial one-shot publisher aborted before commit due Git's quoted Unicode path differing from the expected literal path; no commit/push. Recovery verified staged blob byte-for-byte and completed the same exact one-file publication.
- Article commit: 22c3f23dce0db6fb39a4259708e7d4aa2014e4a3. Push origin/main and remote SHA readback PASS.
- Cloudflare Pages production deployment ID 1a5d3285-17d4-4bad-af81-638906cac861; source commit 22c3f23; status Active. Canonical /deployment.json later returned exact full commit 22c3f23dce0db6fb39a4259708e7d4aa2014e4a3, builtAt=2026-12-18T00:25:42.936Z.
- Live canonical article URL: https://ronniecross.com/posts/2026-12-06-%E4%BB%A5%E8%B5%9B%E4%BA%9A%E4%B9%A6-7-10-14%E7%A5%9E%E4%B8%8E%E6%88%91%E4%BB%AC%E5%90%8C%E5%9C%A8/ ; HTTP 200; articleId/title/Patrick/audioUrl/native player all matched; URL and audio tag each occur exactly once.
- Email workflow run 50192055646: completed/success; log explicitly states "No changed published posts were found in this push."; sent_count=0.
- Runtime release receipt final state VERIFIED; verification timestamp and deployment/R2/live-page/email evidence persisted. Final status PUBLISHED_AND_ONLINE_VERIFIED / PASS.
- Task evidence files were not staged or included in the one-file article publication commit. Owner subsequently approved a separate docs-only commit/push. Checkpoint commit `15265bc67eecb67decc7b7d59cf851a160530285` and follow-up record commit `a7d75d9600b268c79633860d3ca3a1e192365b90` were pushed and independently confirmed by `git ls-remote origin refs/heads/main`; the exact write-sets are recorded in their commits.

## Docs-only push deployment observation

- Cloudflare Pages Git integration created Production deployment records for docs-only commits. Checkpoint source `15265bc` deployment ID `fc3c6b44-b70c-4c8e-a6ff-b5fdba9f9bfd` is the canonical live successor; `https://ronniecross.com/deployment.json` reports full commit `15265bc67eecb67decc7b7d59cf851a160530285`, builtAt `2026-12-18T01:34:16.223Z`. The checkpoint pages.dev URL redirects to the canonical domain and returns HTTP 200.
- Later sources `a7d75d9` (deployment ID `2d25e8be-cfcb-467e-9392-4a8628c52de5`) and `f8b9e9a` (deployment ID `e314b228-2240-4fdb-9318-9327cfc6d52f`) are listed by Wrangler as `Active`, but their deployment-specific pages.dev root URLs return 404 `Deployment Not Found`; canonical remains at `15265bc`.
- Canonical article remains HTTP 200 and still contains the previously verified audio release. No manual Pages deployment/fallback was performed and no email workflow_dispatch was run.
- Runtime audio release receipt remains VERIFIED for article commit `22c3f23dce0db6fb39a4259708e7d4aa2014e4a3`. Read-only `validate_previous_release` against current canonical deployment `15265bc` returns `BLOCKED / PREVIOUS_DEPLOYMENT_NOT_EXACT`. No runtime successor receipt was written without separate Owner authorization.
