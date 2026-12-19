# PREFLIGHT_RECEIPT — 2026-12-17

初始结论：BLOCKED_PREVIOUS_RELEASE_STATE_RECONCILIATION（见下方初始 chronology）
最新结论：PASS_PREVIOUS_RELEASE_GATE / PASS_CURRENT_ARTICLE_PREFLIGHT

## 2026-12-19 latest previous-release gate — PASS

- Canonical `/deployment.json`：HTTP 200；commit=`dec9814cfc36815bf6d077e28b7839d8ec3dab20`；builtAt=`2026-12-19T02:27:01.963Z`。
- Runtime successor：`SITE_MAINTENANCE / VERIFIED`；receipt commit 与 deployment exact match=`dec9814cfc36815bf6d077e28b7839d8ec3dab20`；`NO_EMAIL / 0`。
- Canonical identity page：HTTP 200；`post-86d11781eb303591` 与标题命中。该 commit 的 email workflow run 查询为 `[]`。
- 现有 `verify_previous_article` 返回 `VERIFIED`；`validate_previous_release` 返回 `PREVIOUS_RELEASE_PASS`。
- 前一版 `SITE_MAINTENANCE / VERIFIED / 4c22d14` receipt 已 byte-identical 备份，SHA-256=`eb4f047d7bf754fc0e51f0a811a82775909eca94c588ae786b385c27b9f6bf87`。

## Source / article

- WAV regular file：PASS
- WAV bytes：110,611,244
- WAV SHA-256：e98b45153a0f31e225fe51245e799da29a1505c2c9be8911106daafde6b11e0d（expected match）
- Article：post-86d11781eb303591
- Article path：src/content/posts/2026-12-06-以赛亚书-7-10-14｜神与我们同在.md
- Article SHA-256：bd63cfe0ed644f630257f789f2dcc505fb7bd72fb18fb4a063003a3dd5f73bfc
- Frontmatter articleId/title/date：match；audioUrl：absent

## Canonical Git / deployment

- Branch：main
- HEAD：642dd01ddc1240bd2ce20733e9558889fc77a0b0
- origin/main：642dd01ddc1240bd2ce20733e9558889fc77a0b0
- Worktree：仅本任务文档、STATUS.md、docs/tasks/current.md 有未提交改动；无 staged 文件；目标文章未修改。
- Live /deployment.json：HTTP 200；commit=642dd01ddc1240bd2ce20733e9558889fc77a0b0。

## Media destinations

- NAS /Volumes/home：mounted；ReadAloud/articles root exists。
- Canonical Website safe_title() 目标目录：/Volumes/home/RonnieArchive/ReadAloud/articles/2026-12-06_以赛亚书 7-10-14｜神与我们同在_post-86d11781eb303591/
- 目标目录不存在；master 与 manifest 不存在；no write。
- R2 target：https://audio.ronniecross.com/audio/articles/post-86d11781eb303591/article.mp3
- R2 HEAD：404；object absent；no upload。
- Live target article：HTTP 200；标题存在；当前无 audioUrl、无 audio player。

## Previous-release gate — reconciled PASS

- Runtime last_website_release 当前 successor：kind=SITE_MAINTENANCE；commit=642dd01ddc1240bd2ce20733e9558889fc77a0b0；publication_state=VERIFIED；NO_EMAIL / 0。
- 现有 verify_previous_article 已按精确部署 SHA、canonical page identity 与 email-zero 核验 successor receipt。
- validate_previous_release 返回：PREVIOUS_RELEASE_PASS。
- 第二条历史音频 release（95ff8f9731ce8798acece3580156c142840323ce）已验证线上播放器、R2 SHA/bytes/Range、NAS master SHA、email zero；workflow COMPLETE、intake COMPLETE、独立 release receipt VERIFIED。
- 第一条历史音频 release（7ebd1c87e538011bebea04793208c1f36b6c7f97）线上播放器、R2 HEAD HTTP 200、email zero PASS；但 surviving runtime record 无预期 MP3 SHA，未声称 full media SHA verification。原始 PENDING receipt 已原样归档，不删除、不覆盖。
- 原始 last receipt、第二条 intake/release receipt/workflow 的 byte-identical backups 与 SHA 均已写入 runtime reconciliation ledger：website-publication/reconciliations/historical-audio-release-reconciliation-2026-12-17.json。
- Postcheck：no AUDIO_RELEASE_PENDING_VERIFY intake；previous-release gate PASS。

## Initial blocked chronology — preserved

- 原 last_website_release receipt：articleId post-0d153ce310d0eebd；commit 7ebd1c87e538011bebea04793208c1f36b6c7f97；AUDIO_ONLY_UPDATE；PUBLISHED_PENDING_NEXT_PREFLIGHT_VERIFY。
- 另有 pending intake：articleId post-96857c36a5b473fb；website_commit 95ff8f9731ce8798acece3580156c142840323ce；AUDIO_RELEASE_PENDING_VERIFY。
- 当时 current deployment=642dd01；两条旧 commit 都是部署祖先，但 receipt/intake 不匹配；既有 verifier 返回 PENDING_RELEASE_RECEIPT_MISMATCH。
- 当时没有 runtime 写入；该初始 BLOCKED chronology 不被后续 PASS 覆盖。

## Disposition

- 历史状态对账已完成，current previous-release gate PASS。
- 当前文章尚未执行 NAS archive、R2 upload、audioUrl mutation、build、commit、push、deployment、email、TTS 或 ASR。
- NAS WAV archive：PASS；master 110,611,244 bytes，SHA-256 与 source WAV 完全匹配；audio-manifest 和 delivery-receipt 均已追加。
- MP3：PASS；24 kHz mono / 64 kbps / 19:12.20；9,218,304 bytes；SHA-256 df20d4b80b7ffdb61ef62dba882e5aca1adeced17e0b9a9ec509b6cdd1f678d2；FFprobe 与完整 decode PASS。
- R2 object：已创建；authenticated direct GET 完整 SHA/bytes PASS；cache-busted public GET SHA/bytes PASS；cache-busted Range 206 PASS。
- R2 canonical URL（无 query）仍命中上传前缓存的 negative HTTP 404（CF-Cache-Status HIT / max-age=14400）；no-cache / Pragma 无效。当前 token 无 Cache Purge 权限；未清缓存、未重传。
- 当前任务状态：WAITING_PUBLIC_AUDIO_CACHE_EXPIRY。保持 exact audioUrl，不加 query；预计 2026-12-17 21:19 JST 左右 TTL 到期后复验 canonical GET/Range。
- 文章 audioUrl、build、Git stage/commit/push、Website deployment、email 均尚未执行。保持 AUDIO_ONLY_UPDATE / NO_EMAIL / 0。
