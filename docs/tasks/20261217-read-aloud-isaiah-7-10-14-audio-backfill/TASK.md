# 《以赛亚书 7:10-14｜神与我们同在》单篇有声回填任务

- Task ID：WEBSITE_READALOUD_AUDIO_BACKFILL_20261217_ISAIAH_7_10_14
- Owner / Role：Website / MASTER_CONTROL
- Canonical workspace：ws_24bb9de8a7d62a054469455b
- Repository：RonnieCross/个人网页项目，branch main
- Status：PUBLISHED_AND_ONLINE_VERIFIED / PASS
- User authorization：2026-12-17，Owner 明确批准“在 Website 正式仓库为这篇文章启动独立有声回填任务，并推进上述接入与线上验收”。

## 1. 最初需求与目标

将已由 VOICE_AI Owner 完成生产、技术验收且经用户人耳试听通过的《以赛亚书 7:10-14｜神与我们同在》Revision02 音频，接入现有 Website 文章，完成 WAV NAS append-only 归档、MP3 R2 exact-object 交付、audioUrl 绑定、构建、Git 发布及 Cloudflare 线上验收。

固定对象：
- articleId：post-86d11781eb303591
- post：src/content/posts/2026-12-06-以赛亚书-7-10-14｜神与我们同在.md
- accepted WAV source：[allowed-root]/tasks/current/voice-ai-isaiah-7-10-14-full-reproduction-20261216/revision-02-targeted-repair/final-audio-revision-02-targeted-repair.wav
- WAV SHA-256：e98b45153a0f31e225fe51245e799da29a1505c2c9be8911106daafde6b11e0d
- WAV：110,611,244 bytes；19:12.20；IEEE Float32 / mono / 24 kHz
- VOICE_AI Production：production-28dcc536d5ca482bbf6d850fb3ecd46b
- VOICE_AI Revision：revision-55710a5539ac4e95b363b9bca48caf99
- VOICE_AI Merge：merge-2d9d0244633a4187b75840ff1759961c
- VOICE_AI closure：语音模型/tasks/current/voice-ai-isaiah-7-10-14-full-reproduction-20261216/HUMAN_LISTENING_CLOSURE.md

## 2. 本计划如何直接服务目标

文章目前已发布且无 audioUrl。唯一阻断是已验收 WAV 尚未进入 Website 的媒体交付和文章音频绑定路径。本任务只为该 exact articleId 增加音频，不重做 TTS、不改正文或文章元数据、不启用未来文章自动化。

## 3. 最小必要范围与 operation classes

允许的 exact-object write-set：
1. 本任务证据目录 `docs/tasks/20261217-read-aloud-isaiah-7-10-14-audio-backfill/**`。
2. 固定文章 `src/content/posts/2026-12-06-以赛亚书-7-10-14｜神与我们同在.md`：仅新增精确 audioUrl frontmatter 字段，不改正文、标题、日期、作者、经文、分类、tags、publishedAt 或 articleId。
3. 固定 NAS append-only 目录：`/Volumes/home/RonnieArchive/ReadAloud/articles/2026-12-06_以赛亚书 7-10-14｜神与我们同在_post-86d11781eb303591/`（实际目录名以现有 `safe_title` 规则核验）；只新增缺失 WAV master 和 manifest，已有同 SHA 文件可验证复用，冲突即停止，不覆盖。
4. 固定 R2 key：`audio/articles/post-86d11781eb303591/article.mp3`；仅在对象不存在时上传。若存在则必须 SHA/bytes/Range 全部匹配，否则 fail-closed，绝不覆盖。
5. 网站构建、该文章单文件 Git commit、普通 push main、Cloudflare 自动部署及线上验收。
6. Website 既有 publication lock / previous-release gate / audio-only release receipt；本任务不改变其合同或既有全局 selector。

授权 operation classes：`NAS_APPEND_ONLY`、`R2_CREATE_IF_ABSENT_EXACT_OBJECT`、`WEBSITE_AUDIO_URL_ONLY_WRITE`、`BUILD`、`COMMIT_EXACT_ARTICLE_FILE`、`PUSH_ORIGIN_MAIN`、`DEPLOYMENT_TRIGGER_VIA_MAIN_PUSH`、`LIVE_VERIFICATION`。

Git exact repository identity：canonical Website repository，branch main，remote origin；COMMIT/PUSH 由本次 exact-object Publication Fast Lane 授权分别覆盖。不得 force-push、reset、rebase、amend 或 broad staging。

## 4. 明确非目标

- 不执行任何 TTS、retry、regeneration、Merge、ASR；VOICE_AI 任务已关闭且预算已撤销。
- 不改 VOICE_AI、Sermon、Root、其他 Owner repo；不建立/启用通用自动化、future-post selector、历史 backfill、daemon 或新服务。
- 不触碰旧 exact-one pilot grant / selector / historical BLOCKED finding。
- 不修改文章正文、经文、翻译、metadata、日期、作者、标题、SEO 字段或其它文章。
- 不发送邮件，不调用 email workflow_dispatch，不手动补发。该操作是已发布文章的 `AUDIO_ONLY_UPDATE`，固定策略 `NO_EMAIL / sent_count=0`。
- 不删除、移动、覆盖任何既有 NAS/R2 对象或历史音频。

## 5. 计划前置 Gate

- FINAL_GOAL：为这篇已经发布且试听通过的文章提供网站原生播放器。
- CURRENT_UNIQUE_BLOCKER：WAV 尚未归档/交付，文章尚无 audioUrl。
- WORTH_CONTINUING：是；本任务直接完成用户要求的唯一剩余业务链路。
- SCOPE_DRIFT_CHECK：PASS；只处理一个既有文章的 audio-only update。
- OVERBUILDING_CHECK：PASS；复用现有 media delivery、audio binding、publication lock、release receipt、build 与部署路径，不新增平台或长期自动化。
- OWNER_BOUNDARY_CHECK：PASS；VOICE_AI 仅提供已验收二进制及 lineage；Website 负责媒体交付和网站发布；不重判 TTS 或翻译质量。
- MINIMAL_REUSE_CHECK：PASS；复用现有 Website 工具和现有 audio-only release contract。
- DECISION：CONTINUE。
- Plan verdict：`PASS_MINIMAL_AND_ALIGNED`。

## 6. 执行顺序与 Gate

A. Preflight：确认 WAV 现场路径/regular file/SHA/size；读取文章精确 SHA、articleId、date/title、当前 audioUrl 状态；确认 canonical main clean、HEAD=origin/main；检查 NAS mount 与目标路径是否存在/冲突；检查 R2 目标对象是否存在/匹配；读取当前 previous Website release receipt、live deployment SHA 和线上文章身份。任一身份冲突或 previous release 未 VERIFIED，停止写入并记录。

B. Media delivery：按现有合同将 WAV 转码为 24 kHz mono 64 kbps MP3；完整 decode、probe、duration、codec、SHA/bytes QC。NAS append-only archive WAV + provenance manifest。R2 仅创建 exact key，readback 必须 HTTP 200、完整 SHA/bytes 与 Range 206。所有证据写入本任务目录。

C. Website audio-only update：在 publication lock 下再次核验 previous-release gate、远端 main 与 clean worktree；仅给目标文章增加 `audioUrl: "https://audio.ronniecross.com/audio/articles/post-86d11781eb303591/article.mp3"`；本地 build；核对 dist 中目标页面仅出现一次播放器与精确 URL；只 stage 目标文章文件；commit、push main；记录 `AUDIO_ONLY_UPDATE / PUBLISHED_PENDING_NEXT_PREFLIGHT_VERIFY / NO_EMAIL / 0` receipt。

D. Async deployment wait：不重复 push、不重复部署、不重复写文章。按短间隔只读轮询 `/deployment.json`，直到 commit 精确匹配或超出任务等待上限；保留 PENDING/FAIL chronology。

E. Live verification：目标 canonical page HTTP 200，标题/作者/文章身份存在，audioUrl 与原生 audio player 存在；R2 GET SHA/bytes/Range 复核；检查本次 GitHub Actions/邮件 workflow 结果，确认 audio-only update 未发邮件且发送数为 0；写入 VERIFIED release receipt。

## 7. 停止条件

- WAV 缺失、SHA/bytes 不匹配、不是普通文件。
- NAS 未挂载、目标目录/文件身份冲突或 manifest 不一致。
- R2 已有对象与本次 MP3 SHA 不同；不允许 overwrite。
- previous release receipt 缺失/过期/未 VERIFIED，live deployment SHA 与 receipt 不一致。
- Website main 与 origin/main 不一致、工作区不 clean、文章 source SHA 漂移或文章已有 audioUrl。
- build、精确 staging、commit/push 或线上验证出现无法安全恢复的失败。
- 不得通过创建全局 selector、启用未来文章自动化或借用旧 pilot grant 绕过任何 Gate。

## 8. 证据与关闭要求

记录源 WAV provenance、post/render SHA、NAS mount/archive manifest、MP3 codec/duration/SHA/bytes、R2 GET/Range、previous-release preflight、article diff、build、精确 staged path、commit SHA、push readback、deployment 状态机、live page/player、email zero evidence、最终 Git status 和权限撤销。

更新 Website `STATUS.md`、`docs/tasks/current.md`、本任务 RESULT/EVIDENCE/NEXT_HANDOFF。保留所有既有历史 PASS/FAIL/BLOCKED。任务结束后撤销任务专属授权；不清理任何 NAS/R2 正式媒体。

## 9. 2026-12-17 现场 preflight 结果与阻断

- Source WAV：现场 regular file；110,611,244 bytes；SHA-256 与冻结值 `e98b45153a0f31e225fe51245e799da29a1505c2c9be8911106daafde6b11e0d` 完全匹配。
- Article：articleId/title/date 匹配；原始 post SHA-256=`bd63cfe0ed644f630257f789f2dcc505fb7bd72fb18fb4a063003a3dd5f73bfc`；无 audioUrl。
- Git：canonical main HEAD 与 origin/main 均为 `642dd01ddc1240bd2ce20733e9558889fc77a0b0`。当前 dirty paths 全部由本任务建立（STATUS/current/task docs/preflight scripts），尚无文章改动或 staged files。
- NAS：`/Volumes/home` 已挂载，ReadAloud/articles 根存在；目标 articleId 目录不存在，尚无写入。
- R2：目标 key `audio/articles/post-86d11781eb303591/article.mp3` 的只读 HEAD 返回 HTTP 404，尚无写入。
- Live deployment：`/deployment.json` 返回 commit `642dd01ddc1240bd2ce20733e9558889fc77a0b0`；目标文章页面 HTTP 200，当前没有 audioUrl/播放器绑定。
- **Previous-release blocker**：runtime `last_website_release.json` 仍为 `PUBLISHED_PENDING_NEXT_PREFLIGHT_VERIFY`，kind=`AUDIO_ONLY_UPDATE`，articleId=`post-0d153ce310d0eebd`，commit=`7ebd1c87e538011bebea04793208c1f36b6c7f97`。其旧文章 live page HTTP 200，audioUrl 与 `<audio>` 均存在，邮件零发送核验 PASS；但 current deployment SHA 已是 `642dd01...`，不是 receipt commit。
- 另有 runtime intake `[allowed-root]/runtime/read-aloud/new-post-intake/0cfd6bf78d41920f79c8dd3e57ba304a9f0df50d99016b630154be6ad2d25b44.json` 仍为 `AUDIO_RELEASE_PENDING_VERIFY`，articleId=`post-96857c36a5b473fb`，website_commit=`95ff8f9731ce8798acece3580156c142840323ce`，workflow state=`AUDIO_READY_PENDING_PUBLICATION_GATE`；其 R2 MP3 SHA/bytes readback PASS。该 commit 与旧 receipt commit 均为 current deployed commit 的祖先，但两项历史记录彼此不匹配，且都未与 current deployment SHA 对齐。
- 运行既有 `verify_one()` 只读诊断时返回 `PENDING_RELEASE_RECEIPT_MISMATCH`；函数在一致性检查处停止，未写入 runtime。现有 `publish_one()` 会因 previous receipt stale / pending intake mismatch fail-closed。
- 结论：`BLOCKED_PREVIOUS_RELEASE_STATE_RECONCILIATION`。不得跳过 previous-release gate、手工伪造 VERIFIED、重写历史 receipt、清除 intake 或启用 selector。需要先对两条旧 pending 记录做单独的、受控的状态对账/收口授权。
- 本轮尚未执行 NAS archive、R2 upload、audioUrl 修改、build、commit、push、deploy、email 或任何 TTS/ASR。

## 10. 2026-12-17 独立历史状态对账与恢复

- Owner 已明确批准对两条历史 pending release 记录进行独立受控核验及必要 Website runtime 状态收口。
- 第二条历史音频 release（95ff8f9731ce8798acece3580156c142840323ce）重新核验 live player、R2 完整 SHA/bytes/Range、NAS master SHA、email zero；对应 workflow、intake、独立 release receipt 已收口 COMPLETE / COMPLETE / VERIFIED。原始字节备份及 SHA 已记录于 runtime reconciliation ledger。
- 第一条历史音频 release（7ebd1c87e538011bebea04793208c1f36b6c7f97）live player、R2 HEAD HTTP 200、email zero PASS；原始 receipt 缺少 MP3 expected SHA，故原始 PENDING receipt 保留为历史档案，不伪造 full media verification。
- 当前部署 642dd01 是 docs-only 后继提交。建立 SITE_MAINTENANCE successor receipt，并通过现有 verify_previous_article 核验 exact deployment SHA、canonical page identity、NO_EMAIL；receipt=VERIFIED，previous-release gate=PREVIOUS_RELEASE_PASS。
- 原始 last receipt、第二条 intake/release receipt/workflow 已逐字节归档；runtime reconciliation ledger：website-publication/reconciliations/historical-audio-release-reconciliation-2026-12-17.json。
- 重新执行当前文章 preflight：source WAV、article identity、Git/deployment、NAS target、R2 404、live page 200 全部核验；previous-release blocker 已解除。
- 当前任务状态推进为 IN_PROGRESS_MEDIA_DELIVERY。下一步按第 6 节顺序执行 WAV NAS append-only archive、MP3 QC、R2 exact-object delivery，再执行 audioUrl-only 网站发布。

## 11. 2026-12-17 媒体交付与缓存等待

- NAS WAV append-only archive 已完成：110,611,244 bytes，SHA-256 与 accepted VOICE_AI WAV 完全一致；audio-manifest.json 已创建。
- 从 NAS master 转码 MP3 并通过 FFprobe 与完整 decode：24 kHz / mono / 64 kbps / 19:12.20；9,218,304 bytes；SHA-256 df20d4b80b7ffdb61ef62dba882e5aca1adeced17e0b9a9ec509b6cdd1f678d2。
- R2 exact object 已创建。Wrangler authenticated direct GET、完整 SHA/bytes PASS；cache-busted public GET 与 Range 206 PASS；delivery-receipt.json 已追加至 NAS metadata。
- Attempt01 的 post-upload public verifier 返回 R2_UPLOADED_NOT_VERIFIED。后续证据证明原因是上传前产生的 canonical URL negative 404 缓存（CF-Cache-Status HIT / max-age=14400），不是 R2 object 缺失。原始失败保留于 R2_ATTEMPT_01.md；没有重复上传或覆盖。
- canonical URL GET 仍为缓存 404；query-busted URL 为 HTTP 200 且 SHA/bytes/Range 全匹配。当前 Wrangler OAuth token 无 Cache Purge 权限，未执行 purge。
- 缓存等待阶段保持合同中精确 audioUrl，不追加 query、不更改 R2 object。当时状态为 WAITING_PUBLIC_AUDIO_CACHE_EXPIRY；预计 2026-12-17 21:19 JST 左右缓存自然过期后复验 canonical GET/Range。该等待已于 2026-12-18 闭合，最终结果见第 12 节。
- 缓存复验通过前，不修改文章 audioUrl，不执行 build、Git stage/commit/push、Website deployment 或 email。保持 AUDIO_ONLY_UPDATE / NO_EMAIL / 0。

## 12. 2026-12-18 最终发布与线上验收（PUBLISHED_AND_ONLINE_VERIFIED / PASS）

- canonical R2 URL 负缓存已自然过期；不带 query 的 GET=HTTP 200，完整下载 9,218,304 bytes，SHA-256 与 MP3 交付值完全匹配；Range=HTTP 206 / 1,024 bytes。未重传、未覆盖、未 purge。
- Article audio binding：只新增一行精确 audioUrl；正文及其他 frontmatter 未修改。原始 article SHA=bd63cfe0ed644f630257f789f2dcc505fb7bd72fb18fb4a063003a3dd5f73bfc。
- Build：npm run build exit 0；dist 共 317 个 post 页面，目标页面唯一，精确 URL 一次、原生 audio 标签一次，articleId/title 均命中。
- Local publication Attempt01：Git 默认对中文路径做引号转义，导致精确 staged-path 比较保护门误判并 fail-closed；没有 commit/push。工作区目标文章被恢复到 baseline，原始 index 中的唯一目标文章 audioUrl patch 保留。该本地失败与恢复 chronology 保留。
- Recovery Attempt02：逐字节核对 HEAD source、index staged blob 与 plan_audio_binding 预期输出；publication lock、previous-release gate、R2 SHA/bytes/Range、dist 均再次 PASS；仅 stage 目标文章文件。
- Commit：22c3f23dce0db6fb39a4259708e7d4aa2014e4a3；push origin/main PASS；远端 ref readback 与 commit SHA 一致。
- Cloudflare deployment：初始轮询仍见旧 SHA，继续只读等待；随后 /deployment.json 精确返回 commit=22c3f23dce0db6fb39a4259708e7d4aa2014e4a3。未重复 push 或手动触发 deployment。
- Live page：canonical URL HTTP 200；articleId/title/Patrick 均命中；固定 audioUrl 恰好一次；原生播放器恰好一个。
- R2 live readback：完整 GET SHA/bytes PASS；Range 206 PASS。
- Email：GitHub Actions run 50192055646 completed/success；日志为 No changed published posts were found in this push.；sent_count=0。固定 AUDIO_ONLY_UPDATE / NO_EMAIL / 0。
- Runtime last_website_release.json 已由 PUBLISHED_PENDING_NEXT_PREFLIGHT_VERIFY 收口为 VERIFIED，并写入 deployment、R2、live page、email verification evidence。
- 权限：未创建新的 task-specific Root/Workstream Authority、selector 或 pilot grant；撤销核验 N/A。旧 exact-one pilot BLOCKED finding 未修改。
- Git write-set：文章发布 commit 仅包含目标文章文件，遵守当时 audio-only 发布合同。Owner 后续单独批准 docs-only closure；本次独立 Git 收口只包含 STATUS/current 与本任务 Markdown 状态、结果、交接及证据文档，不包含文章文件、执行脚本或 MP3。

## 13. Docs-only Git closure（Owner approved 2026-12-18）

- COMMIT/PUSH：Owner 明确批准将本任务状态、结果和证据文档单独提交并推送。
- Exact write-set：`STATUS.md`、`docs/tasks/current.md`、本目录 `TASK.md`、`RESULT.md`、`EVIDENCE.md`、`NEXT_HANDOFF.md`、`PREFLIGHT_RECEIPT.md`、`R2_ATTEMPT_01.md`。
- Explicit exclusions：本目录 `.py` 执行/诊断脚本与 `delivery/article.mp3` 均保留本地，不 stage、不 commit、不 push；目标文章文件不重复纳入本次 docs-only commit。
- Repository identity：`Ronnie0229/Ronnie0229.github.io`；branch `main`；remote `origin`。文章发布 commit `22c3f23dce0db6fb39a4259708e7d4aa2014e4a3` 已在 docs-only closure 前验证为 HEAD=origin/main。
- Docs-only checkpoint commit：`15265bc67eecb67decc7b7d59cf851a160530285`；push `origin main` 成功，独立 `git ls-remote` 回读 SHA 一致。
- 本次 commit/push 只更新项目状态和任务证据，不修改 Website 内容、不手动触发部署或邮件。main push 触发 Cloudflare Pages 既有 Git 集成；canonical `/deployment.json` 已推进到 docs-only successor commit `15265bc67eecb67decc7b7d59cf851a160530285`（builtAt `2026-12-18T01:34:16.223Z`），正式文章页仍 HTTP 200。后续 `a7d75d9` / `f8b9e9a` 的 deployment-specific URL 返回 404 `Deployment Not Found`，canonical 仍保持在 15265bc。只读 previous-release gate 因 runtime audio receipt 仍绑定 `22c3f23` 而返回 `PREVIOUS_DEPLOYMENT_NOT_EXACT`；本任务没有修改 runtime receipt，需 Owner 单独授权 `SITE_MAINTENANCE` successor receipt。未触发 email workflow_dispatch。
