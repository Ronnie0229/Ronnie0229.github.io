# NEXT_HANDOFF — 单篇有声回填

状态：PUBLISHED_AND_ONLINE_VERIFIED / PASS；latest previous-release gate=PREVIOUS_RELEASE_PASS（2026-12-19）
Role：MASTER_CONTROL
Exact workspace：ws_24bb9de8a7d62a054469455b
Task contract：TASK.md
Current evidence：EVIDENCE.md / PREFLIGHT_RECEIPT.md / R2_ATTEMPT_01.md
Result：RESULT.md

目标：为 articleId=post-86d11781eb303591 的既有文章增加原生 audioUrl，并完成线上验收。保持固定 URL：
https://audio.ronniecross.com/audio/articles/post-86d11781eb303591/article.mp3

## 已完成

- Previous-release reconciliation：PASS；现有 gate=PREVIOUS_RELEASE_PASS。
- VOICE_AI Revision02 WAV：Owner 人耳试听 PASS，技术 QC PASS。
- NAS WAV master append-only archive：PASS；110,611,244 bytes；SHA-256 e98b45153a0f31e225fe51245e799da29a1505c2c9be8911106daafde6b11e0d。
- NAS audio-manifest.json 与 delivery-receipt.json 已写入。
- MP3：24 kHz mono / 64 kbps / 19:12.20；9,218,304 bytes；SHA-256 df20d4b80b7ffdb61ef62dba882e5aca1adeced17e0b9a9ec509b6cdd1f678d2；FFprobe/full decode PASS。
- R2 exact object 已创建；Wrangler direct GET 完整 SHA/bytes PASS；cache-busted public GET/Range 206 PASS。

## 历史等待项（2026-12-17；已于 2026-12-18 闭合）

- canonical public URL GET 命中上传前缓存的 negative 404（CF-Cache-Status HIT / max-age=14400）；HEAD HTTP 200；query-busted GET/Range 206 均 PASS。
- Attempt01 的 `R2_UPLOADED_NOT_VERIFIED` 已定位为 stale negative cache，详情见 R2_ATTEMPT_01.md；没有重复上传。
- 当前 Wrangler OAuth token 无 Cache Purge 权限；未执行 purge。
- 当时预计缓存自然过期：2026-12-17 21:19 JST 左右。该等待已于 2026-12-18 通过 canonical URL GET、完整 SHA/bytes、Range 206 实测闭合。

## 已执行步骤（2026-12-18 全部 PASS）

1. 在 publication lock 下重新核验 previous-release gate、remote main、article SHA 和 clean worktree。
2. 仅给目标文章增加精确 audioUrl frontmatter 字段。
3. Website build；核对 dist 中目标页面只出现一次播放器且 URL 精确匹配。
4. 只 stage 目标文章文件；commit/push main。
5. 按部署状态机只读等待，直到 deployment commit 精确匹配。
6. 线上验收页面 HTTP 200、文章身份、audioUrl/player、R2 canonical GET SHA/bytes/Range、email zero。
7. 保留 AUDIO_ONLY_UPDATE / NO_EMAIL / 0。

## 禁止

- 不重传或覆盖 R2 对象；不更改 WAV/MP3。
- 不把 cache-busting query 写入 audioUrl，除非 Owner 明确批准修改固定 URL。
- 不执行 cache purge，除非取得具备 Cache Purge 权限的授权凭据及明确范围。
- 不修改文章正文或其它 metadata；不发送邮件；不重做 TTS/ASR。

## 最终交接（无待办）

- Status：PUBLISHED_AND_ONLINE_VERIFIED / PASS；runtime release receipt=VERIFIED。
- Article commit：22c3f23dce0db6fb39a4259708e7d4aa2014e4a3；origin/main readback PASS。
- Live deployment commit 精确匹配；正式文章页 HTTP 200，articleId/title/Patrick/audioUrl/player 唯一性 PASS。
- R2 full GET SHA/bytes 与 Range 206 PASS；Email workflow 50192055646 success，sent_count=0。
- 文章发布 commit 只包含目标文章。Owner 已另行明确批准本任务状态、结果和证据文档的 docs-only commit/push；本轮 Git 收口只提交文档，不包含执行脚本、MP3 或文章内容。
- Next action：NONE。

## Docs-only Git disposition

- Exact commit write-set：`STATUS.md`、`docs/tasks/current.md`、本目录的 `TASK.md`、`RESULT.md`、`EVIDENCE.md`、`NEXT_HANDOFF.md`、`PREFLIGHT_RECEIPT.md`、`R2_ATTEMPT_01.md`。
- 明确排除并保留在本地：本目录所有 `.py` 执行/诊断脚本及 `delivery/article.mp3`。它们不是本次用户批准的状态/结果/证据文档，不进入 stage/commit/push；不删除、不移动。
- Docs-only checkpoint commit：`15265bc67eecb67decc7b7d59cf851a160530285`；push 成功，独立 remote ref SHA readback 匹配。
- 不触碰已发布文章文件、NAS、R2、runtime receipt；不手动触发 Cloudflare deployment 或 email workflow。Docs-only push 已自动将 canonical deployment 推进到 `15265bc`；正式文章仍 HTTP 200。Runtime previous-release gate 当前因 receipt=`22c3f23` 与 deployment=`15265bc` 不一致而 BLOCKED（`PREVIOUS_DEPLOYMENT_NOT_EXACT`）。
- 历史状态（截至 2026-12-18）：当时 receipt 与 deployment 不匹配，需 Owner 单独授权 runtime successor mutation。该待办已于 2026-12-19 按 Owner 新授权完成：successor=`SITE_MAINTENANCE / VERIFIED / dec9814cfc36815bf6d077e28b7839d8ec3dab20`，previous-release gate=`PREVIOUS_RELEASE_PASS`。详见本文件顶部状态及 `PREFLIGHT_RECEIPT.md` 最新记录。
