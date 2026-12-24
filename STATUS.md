# 个人网页项目状态

## 2026-12-24｜Share《安息日如何贯穿圣经：从创世记到启示录》首次发布（PUBLISHED_VERIFIED）

- Micah 整改的 38 个路径已迁入独立 worktree，Website main 恢复 clean 后再导入 Share；Micah 改动未进入本次发布。
- 发布前 previous-release gate 因 runtime receipt 绑定 ef5d987、线上 deployment 已到 24b977a 而 BLOCKED；旧 receipt 已按字节原样归档（SHA-256 e666799c4c5a4cad460e318bee44fa546d9e734c7dee160ee18b4502125f7ac6），创建并验证 SITE_MAINTENANCE successor 24b977a 后 gate PASS。
- Owner Gate v1.1 修正了 Translation Fidelity 证据错绑：Producer 绑定 release-ready state、真实 E1 evidence、accepted paired-result、reviewer result 和 frozen fidelity paired package；Website Consumer 验证文件 SHA、audit/pair-set/source/candidate identity、E1 grade、记录分母及结果汇总。v1.0 保留历史兼容。
- Share package r5 SHA-256 7c05882235635fcf656a13cb1405fd21d5fa34b2fe5225fa8d65ed5be0e1e2b0；Consumer validation、plan、dry-run 和 rendered-structure gate 均 PASS；41/41 fidelity records complete，0 blocking。archive_status=not_applicable，未访问 NAS。
- 正式导入成功，processed/post 已生成；npm run build exit 0，367 pages。构建有 1 条 Micah Duplicate ID warning，已记录且未改动 Micah 文章。
- Article commit/push：53c87ee1107d786f81f2797bc594e66bf054f44a；生产 deployment 已确认同 SHA。线上文章 HTTP 200，RSS、sitemap、search-index 均收录。Email workflow 51542084050：1 post、2 recipients、2 success、0 failed；runtime receipt VERIFIED。

---

## 2026-12-20｜Website 构建警告与通知策略遗留改动复核（LOCAL_FIXES_VERIFIED / NOT_COMMITTED）

- 原《弥迦书 5:2–5》发布 build 的 Duplicate ID warning 保留历史记录；当前源码目录只有一个对应 Markdown 文件，后续连续两次 build 均 366 pages 且无 warning。状态为 `PASS / WARNING_NOT_REPRODUCED`；未将可能的缓存原因写成已证实根因。
- Share importer / notificationPolicy 测试失败根因是断言仍匹配旧的 `args.notification_policy` 写法，而实际实现使用 `getattr(...)`；修正断言并增加生成 Markdown frontmatter 的实际回归检查。package→consumer→workflow→两类 importer→frontmatter→notifier 链路已复核。
- notifier 的 suppress 过滤、未知策略/missing frontmatter fail-closed、历史文章默认 normal_first_publish 均有测试覆盖；没有触发真实邮件或 workflow dispatch。
- 本地验证：email/notifier 11/11；Share importer 44/44；v1.3 Share workflow 13/13；package consumer/validator 40/40；tag pipeline 15/15；knowledge 319 posts / 0 errors / 0 warnings；tags 27/27；两次 build 366 pages 无 Duplicate ID warning；diff check PASS。
- 未 commit、未 push、未部署。原工作区 dirty changes 全部保留；详细记录见 `docs/tasks/20261220-micah-5-2-5-presentation-correction/RESULT.md`。

---

## 2026-12-20｜《弥迦书 5:2–5｜君王降生》已发布文章排版修复（PUBLISHED / DEPLOYMENT_VERIFIED / PASS_WITH_BUILD_WARNING）

- 已按英文原始 PDF 第 1–7 页重新对齐中文段落；合并段内硬换行，修复“普通的村民”拆词、句号后多余空格、经文引号和三点列表后的段落边界。正文字符级对照确认，除明确删除的多余引号外没有翻译内容增删。
- 线上 HTML：83 个正文段落，最长 169 字符；有序列表 3 项；总结段落独立。文章页 HTTP 200，RSS/Sitemap 均包含 canonical URL。
- Commit c31c588ecb7bb778f077ee3cc08496104f0715f5 已 push；Cloudflare deployment 精确匹配该 commit，builtAt=2026-12-20T02:38:41.417Z。Runtime receipt VERIFIED，previous-release gate PASS。
- GitHub Actions run 50571381748 SUCCESS；日志确认没有 changed published posts，邮件发送 0。
- Build exit 0，366 pages，但有 1 条 Astro Duplicate id warning 指向本篇 slug，尚未查明；因此标记 PASS_WITH_BUILD_WARNING，不宣称零警告。
- 完整结果：docs/tasks/20261220-micah-5-2-5-presentation-correction/RESULT.md。其他已有未提交工作未纳入本次 commit。

## 2026-12-19｜Share《尼希米如何教导我们应对令人情绪激荡的处境》首次发布（PUBLISHED / DEPLOYMENT_VERIFIED / NOTIFICATION_SENT）

- 用户已对 exact article task 明确授权 Publication Fast Lane：Website import、结构门禁/build、精确 staging、commit/push、既有部署、线上验收及 package `normal_first_publish` 标准通知流程连续推进；不再要求单独批准 Website import/build。Share `archive_status=not_applicable`，不访问 Sermon NAS archive。
- Owner package `website-publication-package.v1.3.publication-r3.json` SHA-256 `543c0adc272f26da0e1504633398211d878452fa54da11b625132a66f5766fe6`；package schema、identity、fidelity pair、archive semantics、owner-gate binding 均 PASS；fidelity disposition 保持 `pass_by_max_audit_policy`，不宣称 independently verified。
- v1.3 formal import PASS；articleId=`post-e82635a984c56118`；source SHA 与 frozen Chinese candidate 一致。Share rendered-structure PASS（51 paragraphs / 4,403 text chars）；`npm run build` PASS，364 pages；Website Python tests 364/364 PASS；Owner/Sermon tests 227/227 PASS。
- Article content commit `15318545ae6dd185a53e52d91fac3bb64b54588c` 已 push；首轮 Cloudflare deployment 当时 `/deployment.json` exact match，builtAt `2026-12-19T14:35:31.397Z`。随后 docs-only closure commit `6432aa9f50829bf5c999ff0048cdb2a520c7b12d` 与其 chronology 修正 commit `0541668e091e67b98ff83a9bea96e5e6c58c38bf` 均触发 Cloudflare deployment；文章内容未变。后续 docs-only closure/status pushes 均触发 Cloudflare deployment，不改变文章内容；runtime successor receipt 按 lock protocol 始终绑定最新 production deployment。下一任务必须 fresh-read 该 receipt 并执行 previous-release gate。文章页 HTTP 200，canonical、正文 51 段（4,481 rendered chars）、首页、灵命成长分类、RSS、sitemap.xml、search-index 均核验；RSS/sitemap 包含文章 URL。
- GitHub Email published posts run `50499645220` SUCCESS：1 post、2 recipients、2 success、0 failed、0 skipped。Runtime `last_website_release.json` 由 publication lock 管理并始终绑定最新 production deployment；Article commit 的通知证据与被 supersede 的 receipt 均保留在 runtime history。下一任务仍须执行 previous-release gate，不把本轮自检替代下一轮 preflight。
- 修复并回归覆盖 Owner source-path 与 Website canonical Share source selector 不兼容、通用标签被拒绝两项问题；Owner export helper 3 项新增回归。Python urllib verifier 因本机 Python CA trust 缺失报 SSL verify error；改用系统 curl 对相同 production URL/deployment/feed 做独立核验，全部通过。完整结果见 `docs/tasks/20261219-share-nehemiah-emotionally-intense-circumstances/RESULT.md`。

---


## 2026-12-19｜SITE_MAINTENANCE successor receipt 对齐（PREVIOUS_RELEASE_PASS）

- 当前生产 `/deployment.json` 精确返回 commit=`dec9814cfc36815bf6d077e28b7839d8ec3dab20`，builtAt=`2026-12-19T02:27:01.963Z`；目标已发布文章页 HTTP 200，articleId=`post-86d11781eb303591` 与标题身份标记命中。
- Runtime `last_website_release.json` 原 successor 为 `SITE_MAINTENANCE / VERIFIED`、commit=`4c22d1493a83e944804bb6778444c960223faace`。已先按字节备份旧 receipt，SHA-256=`eb4f047d7bf754fc0e51f0a811a82775909eca94c588ae786b385c27b9f6bf87`，随后创建 successor 并通过现有 `verify_previous_article` 核验，现为 `SITE_MAINTENANCE / VERIFIED`、commit=`dec9814cfc36815bf6d077e28b7839d8ec3dab20`。
- 对该 commit 的 `email-published-posts.yml` run 查询为空；maintenance receipt 明确 `NO_EMAIL / 0`。`validate_previous_release` 最终返回 `PREVIOUS_RELEASE_PASS`，部署 SHA、页面身份和通知策略均匹配。
- 本次仅更新 Website runtime release receipt 与其旧版本备份；无文章内容、NAS、R2、邮件发送、Git commit/push 或部署变更。此前 receipt/deployment 不匹配的 BLOCKED chronology 保留。

## 2026-12-19｜静态页面构建性能整改与周末发布预检（LOCAL_BUILD_PASS / LIVE_BASELINE_VERIFIED）

- 定位：`src/pages/bible/[book].astro` 的 70 卷静态路径筛选对 317 篇文章重复调用 `buildPostKnowledge()`，筛选阶段最多约 22,190 次；同一对象在排序和页面渲染时也会重复计算。单次计算原先重复清洗同一正文，并重复计算字数/阅读时间，主题别名还逐篇重复规范化。
- 优化：`buildPostKnowledge()` 增加对象级 WeakMap 缓存；正文只清洗一次，复用结果生成 fallback description、主题、字数和阅读时间；主题别名规范化移至模块初始化。只修改知识层计算，不改文章、路由、发布、通知或部署逻辑。
- 验证：`npm run check:knowledge` PASS（317 篇，0 errors / 0 warnings）；Python 全量测试 364/364 PASS；Node 测试 29/29 PASS；Tag fixtures 27/27 PASS；`npm run build` exit 0，363 pages，13.24s（Astro static route generation 5.63s）。
- 构建产物存在且非空：`dist/index.html`、`dist/rss.xml`、`dist/sitemap.xml`、`dist/search-index.json`、`dist/deployment.json`；builtAt=`2026-12-19T01:44:56.278Z`，本地 deployment commit 标记为 `local`（未发布）。
- 线上只读复核：首页、RSS、Sitemap、deployment.json 均 HTTP 200；`/about/` 与现有 Matt Murton 文章页 HTTP 200 且内容标记存在；`/admin/` HTTP 200。线上 deployment commit 仍为 `4c22d1493a83e944804bb6778444c960223faace`，与当前 canonical main 基线一致，未部署本轮本地优化。
- Git：用户批准精确 5 文件 staging/commit/push；独立 staging 清单与授权完全一致，`git diff --cached --check` PASS。Commit=`91e4103dddf48145da2048e0fcd7270975186ff6`（`perf: cache post knowledge during static generation`），push `origin main` 成功。Cloudflare Pages 自动部署已完成，线上 `/deployment.json` 确认 commit=`91e4103dddf48145da2048e0fcd7270975186ff6`，builtAt=`2026-12-19T02:25:08.844Z`。首页、RSS、Sitemap、About、Admin 均 HTTP 200。未触发文章通知；本轮没有新增或修改文章正文。历史 Build BLOCKED 记录保留，本条 PASS 不覆盖历史 chronology。
- 结论：性能优化已进入 main 并部署到生产；当前待后续任务 fresh-read 的基线为 `91e4103`。

---

## 2026-12-17｜《以赛亚书 7:10-14｜神与我们同在》单篇有声回填（PUBLISHED_AND_ONLINE_VERIFIED / PASS）

- Owner 已批准 exact articleId=`post-86d11781eb303591` 的单篇有声回填与线上验收；任务合同：`docs/tasks/20261217-read-aloud-isaiah-7-10-14-audio-backfill/TASK.md`。
- 历史状态对账完成：历史 release 95ff8f97 的 live player、R2 完整 SHA/bytes/Range、NAS master SHA、email zero 均 PASS，workflow/intake/release receipt 已 COMPLETE / COMPLETE / VERIFIED；历史 release 7ebd1c8 的 live player、R2 HEAD HTTP 200、email zero PASS，但旧记录缺少 expected MP3 SHA，原始 PENDING receipt 已原样归档并保留证据限制。Previous-release gate PASS。
- VOICE_AI Revision02 accepted WAV：110,611,244 bytes，SHA-256=`e98b45153a0f31e225fe51245e799da29a1505c2c9be8911106daafde6b11e0d`；NAS master append-only 归档与源文件 SHA 完全一致，manifest / delivery receipt 已写入。
- MP3：24 kHz mono / 64 kbps / 19:12.20；9,218,304 bytes；SHA-256=`df20d4b80b7ffdb61ef62dba882e5aca1adeced17e0b9a9ec509b6cdd1f678d2`；FFprobe 与完整解码 PASS。
- R2 canonical URL 负缓存于 2026-12-18 自然过期；无 query 的完整 GET、SHA/bytes、Range 206 均 PASS。未重传、未覆盖、未执行 cache purge。
- Website 仅给目标文章增加精确 audioUrl；本地 build PASS，dist 页面只有一个原生播放器与一个精确 URL。Commit `22c3f23dce0db6fb39a4259708e7d4aa2014e4a3` 已 push，远端 SHA 回读一致。
- Cloudflare deployment.json 已精确匹配 commit `22c3f23dce0db6fb39a4259708e7d4aa2014e4a3`；正式文章页 HTTP 200，title/articleId/Patrick/audioUrl/player 均匹配。
- R2 线上完整 GET SHA/bytes 与 Range 206 再验 PASS。GitHub email workflow run `50192055646` success，日志明确无新增发布文章，发送数 0；策略 `AUDIO_ONLY_UPDATE / NO_EMAIL / 0`。
- Website runtime release receipt 已 VERIFIED。历史 negative-cache 等待、R2_UPLOADED_NOT_VERIFIED 与首次本地脚本路径转义保护失败均保留在任务 chronology，不覆盖历史记录。
- Docs-only Git closure commits `15265bc67eecb67decc7b7d59cf851a160530285`、`a7d75d9600b268c79633860d3ca3a1e192365b90`、`f8b9e9ae976d99a66129675fbfd015bc4f003dc0` 已 push。当前 canonical `/deployment.json` 已推进到 docs-only successor `15265bc67eecb67decc7b7d59cf851a160530285`（builtAt `2026-12-18T01:34:16.223Z`），文章页仍 HTTP 200。Runtime audio release receipt 仍绑定 `22c3f23dce0db6fb39a4259708e7d4aa2014e4a3`；只读 previous-release gate 因部署 SHA 不同返回 `PREVIOUS_DEPLOYMENT_NOT_EXACT`。未擅自修改 runtime receipt；需 Owner 单独授权建立 `SITE_MAINTENANCE` successor receipt 并复验 gate。


## 2026-12-15｜Website S4 VOICE_AI V2 Consumer 兼容迁移与生产核验

- S4 现行 durable workflow 新建请求已明确使用 V2 Schema + language="zh"，原 workflow 生命周期保持不变。V1 新提交继续 fail-closed；历史 V1 descriptor、terminal job/result/artifact identity 可读；未终态 V1 job 因旧生产接口退役而 fail-closed，不调用 provider。
- 测试：迁移分支 S4 专项 65/65、S4+Provider+Workflow+S5 合并 79/79、原 196 项全量测试加 1 项历史 V1 terminal readback 回归为 197/197 PASS；canonical main 集成后 Website Python 全量测试 364/364 PASS。
- V2 Canary 只读复核：LaunchAgent PID 66471，唯一 listener 127.0.0.1:8765，/health ALIVE、/ready READY；production/manifest/generation/merge lineage 与 Canary receipt 一致；artifact GET 200，975404 bytes，ETag/X-Artifact-SHA256 与 SHA 精确匹配。历史 V1 artifact GET 仍 HTTP 200，原 SHA 不变。
- 未重新生成 TTS、未重启服务、未发布文章、未绑定 audioUrl、未写 NAS/R2、未发邮件、未部署、未启用 new-post automation。历史 exact-one pilot BLOCKED finding 保持原样；不宣称整个 Read-Aloud automation 已具备无人值守生产资格。
- 任务交付与 Git：task branch commit `15f85f138ec04afbc2c083619fe6b2bf7cef0db7` 已 push；canonical main 集成 commit `653395473eed4cad647013b6e286b32f009fa0d9`，closure docs commit `70f948bf2f9282dad49feaaa3c41892cd9ce0291` 已 push，独立远端 SHA readback 与本地 HEAD 一致。完整交付及 authority closure 见 `docs/tasks/20261215-voice-ai-v2-consumer-migration/RESULT.md`。


## 2026-12-14｜完整任务收口规则正式纳入 Owner Authority

- 已将“任务收口”定义为完整生命周期动作，写入 `AGENTS.md` 的任务生命周期入口及 `docs/task-handoff-protocol.md` 的“完整任务收口（MASTER_CONTROL 必须执行）”章节。
- 新规则覆盖：正式关闭任务与交接；撤销并验证旧任务权限、同步当前 Authority/Registry/Index/Selector；保留旧 Epoch chronology；完整检查并分类 Git 工作区；仅清理明确允许清理的临时产物；按独立 COMMIT/PUSH Gate 完成 Git 收口；push 后独立核验远端 SHA；最终验证权限失效与工作区状态。
- 阻断规则：仅真实授权边界、安全不确定性、外部 Owner 决策或无法安全解决的技术阻断可停止；必须先完成仍在原授权内的步骤，并给出最小必要动作。
- Authority 边界：这是 Website Owner-local 执行补充；未修改 RonnieCross root 的跨 Owner 总协议，也未改变 Website/Sermon/Translation 各自 Owner 权限。
- 验证：`AGENTS.md` 与 `docs/task-handoff-protocol.md` 已完成读回，新增触发语义、七步收口和阻断处理条款均存在；Git 状态确认仅有本任务四份文档修改，无 staged 或 untracked 项。纯治理文档任务，不需要 Astro build。
- 权限：本次规则编纂任务没有签发任务专属 Root/Workstream Authority、Selector 或临时执行 grant；权限撤销核验记为 `NOT_APPLICABLE`，没有旧 Epoch 需要变更。
- Git：四份修改均为本任务文档；未发现其他任务 dirty paths。Website 子仓库为 `main` → `origin/main`，提交前本地/远端起点 SHA 一致。Owner 已明确授权本次四份文件 COMMIT 与 PUSH；仅 stage 本任务四份文件，随后完成 commit、push 和独立远端 SHA 核验。

## 2026-12-08｜CodexPro 通用工程方法指南引用（ADDED）

- 已在 `AGENTS.md` 的 ProjectStandard 只读引用区后新增“共享工程方法规范引用”，稳定定位 ProjectStandard 发布的 `standards/codexpro/ENGINEERING_METHODS_GUIDE.md`。
- 状态：`REFERENCE_AVAILABLE / PROJECT_ADOPTION_NOT_YET_ASSESSED`。本次只建立引用，不代表工程方法全面采纳；采纳、调整、暂缓或不适用仍由 Website Master 按本项目 Authority 决定。
- 兼容性：本地 Authority、执行协议、任务合同和 Owner 决策优先；引用不授权变更角色、工作流、工具、权限或当前任务。既有职责分离和安全要求保持不变。
- 本次仅修改治理/状态文档；未改业务代码、文章、package、runtime、部署、通知或 NAS；未触碰活动 Read-Aloud worktree；未执行 stage、commit 或 push。
- 验证：已对共享指南路径及 ProjectStandard 当前发布状态进行只读核验；已完成本地声明写入后的文件读回与内容核对。无需 build 或业务测试。

## 2026-12-07｜本地历史分支引用清理

- Website local branch refs：15 条已退休；仅保留活动 Read-Aloud branch `task/article-read-aloud-new-post-automation-20261011`。
- 4 个 superseded branch 的 7 个 unique commits 已归档为完整 patch files；patch SHA-256 见 `docs/tasks/20261207-local-branch-ref-cleanup/PATCH_ARCHIVE_MANIFEST.md`。
- Phase 0 intake/handoff 已由 Master 接受，repository closure closed；Read-Aloud 后续建设仍为活动、未达到 unattended production readiness。
- 清理前 canonical `main` 为 `09ca9d64843fe3453e4750b77f8a991988df8ba6`；本任务 commit `7c7fc61e1a26766d594a04c908abbbcdbea5077a` 已推送，`origin/main` SHA 匹配；remote non-main refs 未变。
- 本任务精确文档 write-set 已 commit/push；初始 commit `7c7fc61e1a26766d594a04c908abbbcdbea5077a` 已核验，Git receipt follow-up 同样纳入推送。

## 2026-12-07｜发布流程前置预检加固与文档收口

- 将 2026-12-06 讲道发布 Attempt 05–08 的失败原因固化为下一篇 Share / Sermon 的强制前置预检，规则见 `docs/content-publishing-error-prevention.md` §21。
- 同步统一发布流程清单与 `skills/article-workflow.md`，明确 package freeze 前检查 Owner 主经文、公开经文标签、TOC/H2 编号、结构 Gate 与 metadata 对齐。
- 仅修改流程文档及项目状态记录；未修改业务代码、文章内容、package、部署或邮件配置。
- 回归验证：Sermon Presentation Node tests 22/22 PASS；Python prepublication structure gate 5/5 PASS。Python 测试输出中的 FAIL 状态为负向 fixture 的预期结果，unittest 总结果 OK。
- Git：本次仅对精确文档收口范围执行本地提交，不 push。无 build/deploy/import/NAS/email 操作。

## 2026-12-06｜《神与我们同在》首次发布完成

- Owner 规则：未注明讲员默认 Patrick；讲道日期采用发布日期 2026-12-06。
- NAS 讲道归档已追加原始 PDF 与正式中文稿，两份文件 SHA-256 均核验匹配。
- Website v1.3 package owner-gate / identity paths / rendered structure 验证 PASS；正式 consumer import PASS，Imported=1。
- 本地 `npm run build` PASS，360 pages。文章 commit `39a6edbe9050979a9e740fd8ed3c89d614cf4ce4`、元数据收口 commit `aef3975`、部署等待状态记录 commit `3d34bb4` 均已 push。
- Cloudflare Pages `/deployment.json` 已核验部署 commit `39a6edbe9050979a9e740fd8ed3c89d614cf4ce4`，builtAt `2026-12-06T01:32:59.820Z`；文章页 HTTP 200，标题、Patrick、主经文与正文指纹均存在。首页、RSS、Sitemap、search-index 均 HTTP 200；文章在首页/RSS/search-index 可检索，Sitemap 编码 slug 出现 1 次。
- 邮件 workflow run `47593559564` SUCCESS：1 篇文章，2 位 confirmed recipients，2/2 发送成功，0 失败；不需要手动补发。
- 最终状态：NAS archive PASS；Website import PASS；build PASS；Git push PASS；Cloudflare production deploy PASS；email notification PASS。

## 2026-12-01 — 恢复网站既有新文章邮件通知策略

- 决策：恢复 `normal_first_publish`。首次正式发布新文章，`main` push 自动触发 `Email published posts`，等待线上部署确认后自动通知 confirmed 订阅者；修改既有文章不发送新文章提醒；D1 去重及现有失败重试机制不变。
- `suppress` 仅保留给明确的特殊修订/重复通知抑制；v1.3 新 package 不再接受 `manual_authorization_required`。历史 package、历史 task 与旧 run 保留原样，不改写 chronology。
- 修正覆盖 Website schema/validator/保护测试/AGENTS/邮件工作流文档，以及 Sermon v1.3 package builder/exporter/schema/prepublish generator 与测试。
- 验证：Sermon builder 15/15、exporter 2/2、prepublish 12/12 PASS；Website email protection 5/5、package validator 12/12、v1.3 consumer 40/40 PASS；Astro build 358 pages PASS。
- 本次不触发任何邮件、不重跑或补发 run `46591470017`，不修改收件人、D1 记录或实际发送服务配置。
- Website commit `d181bee` 已 push 至 `origin/main`，fresh open_workspace 确认 `HEAD=origin/main`、工作区 clean。Sermon commit `40120e6` 已 push 至 `origin/master`，fresh open_workspace 确认 `HEAD=origin/master`；该 push 同时包含此前已存在的 docs-only commit `2583537`，本次只 stage/commit 了邮件策略的 5 个精确路径，其他既存 dirty/untracked 内容未纳入。
- 本次提交只改文档、package contract/producer/consumer 与测试，没有修改 `src/content/posts/**`，因此不匹配新文章邮件 workflow 的 push path filter；没有触发补发或邮件发送。

## 2026-12-01 — 《圣经如何定义婚姻？》Website 发布事务已完成

- 当前对象：Mike Leake / Bible Study Tools 原文《How Does the Bible Define Marriage》；完整中文翻译及 ronniecross.com 公开发布授权已核验。
- Fidelity：Attempt 03 已由 canonical state machine 接受，`release_ready` / `independently_verified`，7/7 complete，0 blocking findings。
- Project Bible：正式 CUVMPS Rv2 scripture gate PASS；8 处书卷/章节引用已解析，3 处直接引文与受控经文文本精确匹配。
- Presentation：`share_article` / `CONTENT_PRESENTATION_STRUCTURE_PASS`；7 组记录、正文顺序和展示结构验证通过。
- Website Consumer：v1.3 canonical-r3 package 验证、dry-run 与正式 import PASS；articleId=`post-8f318a45423dfccb`，slug=`2026-12-01-圣经如何定义婚姻`。
- 本地构建与测试：Astro 358 pages PASS；tag fixtures 27/27；knowledge layer 314 posts、0 errors、0 warnings；v1.3 Consumer 9/9、Share workflow 13/13、presentation 44/44、source identity 4/4 PASS。
- Git：Website `main` 内容发布 commit=`4b908292a21189a94b9a9819a787ede57a2ca078` 已 push，`HEAD=origin/main`，工作区 clean。
- Cloudflare：Git-triggered deployment `215c4e54-7a71-48e4-8287-db3c73ab0ae3` 出现 Deployment Not Found；按既有 fallback 用相同 commit identity 手动部署成功。Production deployment=`6d737a36-ce60-4061-8d02-c77f5b86dd6f`，source commit=`4b90829`，builtAt=`2026-12-01T06:36:31.466Z`。
- 线上验收：`/deployment.json` commit 精确匹配；文章页 HTTP 200，标题、Mike Leake 作者及 Record 6 年龄归属修复指纹均存在；首页标题 1 次、RSS 标题 1 次、Sitemap 编码 slug 1 次、search-index 标题 1 次。
- 邮件历史事实：push 自动触发的 workflow run `46591470017` 后被执行者取消；日志显示 `Wait for deployment and send email` 步骤被取消。该次 package 当时标记 `manual_authorization_required`，属于本次恢复前的错误配置；run 的 CANCELLED chronology 保留，不重跑、不补发。
- Share 文章 `archive_status=not_applicable`，未执行 NAS 归档。

## 2026-12-01 — Push 后 Git 基线复核与状态文档收口

- 本节记录本轮状态文档修正开始前的最新 canonical Git 基线。Canonical：`/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目`，branch `main`。
- 本地 HEAD=`9583c3d13022bd6ebd197e986cbf3ec7e2fd67ba`（`docs: checkpoint publication workflow and closure records`）；`git ls-remote --heads origin main` 返回相同 SHA；分支同步差异为 `0 ahead / 0 behind`。
- 本轮开始前工作区 clean：无 staged、unstaged 或 untracked 文件。此前记录的 `f881e8c` / 7 dirty paths 属于更早观察时点，保留为历史 chronology，不代表本轮开始时状态。
- 本轮只修正 `STATUS.md` 与 `docs/tasks/current.md` 的 Git currentness 记录；随后对这两个精确路径执行 stage、staged readback 和 local commit。**本轮不 push**；push 后状态须在后续授权操作中另行核验。

## 2026-12-01 — Git currentness 与剩余文档归属复核（拟议 checkpoint 前观察快照）

- 本节记录拟议文档 checkpoint 开始前的观察快照，不作为 checkpoint 完成后的动态 Git 状态。
- Canonical：/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目，branch main。
- 本次观察时本地 HEAD 与 origin/main 均为 f881e8c150b959e668c8319d4a0cf29ddf13f2c7（docs: close Website worktree archive evidence）；2026-12-01 push 已成功，远端分支 SHA 已通过 `git ls-remote` 核验，本地与远端同步（ahead 0 / behind 0）。
- 本次观察时没有 staged 文件；工作区有 7 个未暂存路径：5 个既存业务/closure 文档 dirty paths 已逐项审查并确认归属（清单如下），另有本轮 currentness 修正的 2 个状态记录修改（本文件与 docs/tasks/current.md）。
  1. docs/统一内容整理与发布流程.md：新增单篇 v1.3 生产运营闭环检查清单。
  2. skills/article-workflow.md：同步当前 v1.3 发布路径、Owner 边界与通知规则。
  3. tasks/current/20261115-unified-share-sermon-publication-governance/TASK_INDEX.md：Stage F closure、跨 Owner Remediation 01 后续状态更新。
  4. docs/tasks/20261129-email-notification-edit-boundary/DECISION_REQUIRED.md：邮件修改通知政策决定，已 CLOSED / NO_CHANGE_REQUIRED。
  5. tasks/current/20261115-unified-share-sermon-publication-governance/CLOSURE_ADDENDUM_20261129.md：最终 closure addendum 及后续跨 Owner closure chronology。
- 上述 5 个路径仍保持未暂存、未提交；它们不属于已提交的 44-file archive payload 或后续 archive-control checkpoint，也未被本次 push 包含。当前 7 个 dirty paths 的精确提交边界仍待单独审定与授权。
- Sermon canonical 的 9 个精确归档路径已提交并于 2026-12-01 成功 push；远端状态见 Sermon Owner 的 STATUS.md 与 tasks/current/index.md。
- 本次 push 只发布既有 local commit，不改变文章、发布流程实现、邮件策略、部署或生产状态；剩余文档的 stage/commit 仍是独立授权 Gate。

## 2026-11-30 — Publication workflow stages 1–3 closed（该日 closure 观察时点快照）

- Unified Share/Sermon v1.3 is in normal operational use; no new core build is required. The per-article v1.3 operational checklist is now recorded in `docs/统一内容整理与发布流程.md`, and `skills/article-workflow.md` has been aligned with the current package-bound production route and current Owner boundaries.
- Current verification: Python 353/353, Node 28/28, Knowledge Layer 313/0/0, Tag Pipeline 27/27, Astro build 357 pages, diff-check PASS. Website `main` and `origin/main` both resolve to `1f7e5669ebdd36fd9dd8b4a459de7da33e14e3e0`; live `/deployment.json` matches. Sermon `master` and `origin/master` both resolve to `c9f8325ff6f87ab843aed2ca429f0836d0b2af8a`; both repositories are synchronized (`0/0`).
- Live RSS/Sitemap return HTTP 200; Share 95 and Psalm 77 canonical article URLs return HTTP 200 after redirect. No production import, deployment, email, or NAS operation was performed for this closure.
- TTS audio generation/distribution/site publication remains deferred until the language-model project remediation is complete. Textual scripture display normalization remains part of the existing pre-freeze content gate.
- 在该 2026-11-30 closure 记录形成时，Website governance documents 与 Sermon current-state docs 尚未提交；这是当时的观察时点，不代表后续 Git 状态。随后 Website 已于 2026-11-30 将四份 archive-control records 与 STATUS.md、docs/tasks/current.md 共 6 个精确路径提交为 f881e8c；Sermon 已将 9 个精确路径提交为 25124ec。两个提交均尚未 push。Accepted PASS_WITH_FINDINGS remain disclosed and unchanged.
## 2026-11-30 — Email edit-notification policy decision

- Owner decision: `NO_CHANGE_REQUIRED`. Editing an already-published article does not automatically send email; important edits require separate exact Owner authorization; new-article notification behavior remains unchanged.
- Decision follow-up `docs/tasks/20261129-email-notification-edit-boundary/DECISION_REQUIRED.md` is CLOSED. No notification code/configuration was changed and no email was sent for this decision.

## 2026-11-30 — Git disposition review

- Website absorbed-worktree archive payload has an exact 44-file manifest; independent checksum recheck: 44/44 MATCH.
- Three absorbed Website source worktrees are retired 3/3; source branch refs remain. The Read-Aloud worktree remains active.
- At the initial disposition-review epoch, no commit/push/merge had been performed. The exact 44-file archive payload was subsequently committed as `1f7e5669ebdd36fd9dd8b4a459de7da33e14e3e0`. At the later 2026-11-30 checkpoint, the four companion archive-control records plus `STATUS.md` and `docs/tasks/current.md` were committed as `f881e8c150b959e668c8319d4a0cf29ddf13f2c7`; the current local HEAD is that commit while `origin/main` remains at the 44-file payload commit. Five other Website dirty documentation paths remain separately bounded and are listed in the 2026-12-01 currentness entry above. Full disposition: `docs/tasks/20261129-worktree-evidence-reconciliation/GIT_DISPOSITION_REVIEW_20261130.md`.
- Email edit-notification policy is CLOSED as `NO_CHANGE_REQUIRED`; existing workflow behavior remains unchanged.

## 2026-11-29｜已吸收 worktree 历史证据归档（CLOSED_WITH_EVIDENCE_RETAINED）

- Website 三个已吸收实现 worktree 的 45 个 dirty paths 已完成归属核对；14 个源路径与 canonical 字节一致，其余历史 task、audit、package attempt 与旧版本快照均已保存在 canonical。
- alias fix、旧 Owner Gate Consumer、v1.3 Consumer integration 的实现无需再次整合；当前 canonical 代码未被旧版本覆盖。相关证据见 `docs/tasks/20261129-worktree-evidence-reconciliation/RESULT.md`。
- 归档对账完成时，三个来源 worktree 尚未退休；这是当时的 point-in-time 状态。随后 Owner 单独授权并于 2026-11-29 实际退休 3/3，post-check 确认三个目录 ABSENT、branch refs 保留；当前退休真值见 `docs/tasks/20261129-worktree-evidence-reconciliation/RETIREMENT_APPROVAL.md`。归档当时未 commit/push/deploy/import，未触发邮件或访问 NAS。邮件修改既有文章的自动化策略当时仍待决；该决策现已于 2026-11-30 由 Owner 明确作出并关闭为 `NO_CHANGE_REQUIRED`。
- Sermon v1.3 integration 与早期 Presentation Safety / Owner Gate worktree 的历史证据也已由 Sermon Owner 归档；Sermon historical Remediation 01 SHA pointer reconciliation 已由 Sermon Owner 于 2026-11-30 正式关闭，双 Owner 当前报告 SHA 已重新核验，详见 Sermon `tasks/current/20261128-v13-owner-gate-presentation-safety-integration/REMEDIATION_01_SHA_POINTER_RECONCILIATION_20261130.md`。

## 2026-11-29｜分享与讲道统一发布工作流最终 Master closure（CLOSED_WITH_ACCEPTED_FINDINGS）

- Stage A/B PASS；Stage C/D/E/F 均按原固定合同由 Master 接受 PASS_WITH_FINDINGS；Stage F 双仓库 bounded release 已合并，Website production capability 已部署并核验。原独立审核 FAIL 与后续修复 chronology 均保留。
- 2026-11-29 两篇真实文章均通过 Website canonical v1.3 package-bound consumer：Share《众人以为美的事要留心去做》、Sermon《记念神的信实（教会五周年）》；导入、部署与线上验证均完成。Sermon 的 NAS append-only archive 完成；经 Owner 授权后邮件 2/2 发送成功。
- 本次 canonical workspace fresh build：357 pages PASS。没有剩余阻断性实现阶段，统一 Share/Sermon v1.3 工作流可用于下一篇文章（仍须逐篇冻结身份、Owner exact-object 授权及完整 Gate）。
- 已逐项记录 Stage A 初始 FAIL 后续关闭、Consumer A04 初始 FAIL 经整改和 R1 独立复审关闭，以及 Stage C/D TOCTOU、Stage D D-12 dirty-lineage、Stage E E-AUDIT-01、Stage F F-08、Consumer jsonschema 环境限制的接受/处置状态。原始 FAIL chronology 保留；截至本次 2026-11-29 closure 记录形成时，Sermon 历史 SHA pointer reconciliation 仍为 OPEN cross-owner follow-up，随后于 2026-11-30 由 Sermon Owner 正式关闭。
- 邮件自动 push detector 仅对新增文章触发；修改既有文章不会自动触发。此边界已登记并于 2026-11-30 由 Owner 明确关闭为 `NO_CHANGE_REQUIRED`，详见 `docs/tasks/20261129-email-notification-edit-boundary/DECISION_REQUIRED.md`；Psalm 77 整改邮件此前已通过 Owner 授权的独立手动 dispatch 发送。自动化规则未修改，也未实现新策略。
- 最终 Master closure：`tasks/current/20261115-unified-share-sermon-publication-governance/CLOSURE_ADDENDUM_20261129.md`。在本次 2026-11-29 closure 记录形成时，Sermon construction 历史 Remediation 01 SHA pointers 仍是 OPEN cross-owner reconciliation follow-up；该项随后于 2026-11-30 由 Sermon Owner 在其 canonical workspace 正式关闭，Website closure 不代替 Sermon 作该项业务裁决。仅更新治理文档，未执行 commit/push/deploy。


## 2026-11-29｜两篇文章发布后质量整改（PRODUCTION_CORRECTION_PUBLISHED_ONLINE_VERIFIED / EMAIL_NOTIFICATION_SENT）

- 对 Psalm 77 线上截图发现的公开内容缺陷完成 Website-local 修正：移除 1/2/3 讲员提纲的标题/列表呈现，将三项动作与 ARM 记忆说明保留为连贯正文；清除投影片、讲员提示、照片占位和圣餐环节等内部舞台标记。
- Website post 与 processed mirror 完全一致，SHA-256=`bc1ad674bfe1edcd71d4a9abff0f9f5eb76ceeb1230668a330d075bedc39f5b3`（12,750 bytes）；articleId、title、date、author、scripture、slug 等身份字段未改变。原始 PDF、英文源稿、冻结中文 candidate 与 NAS archive 未修改。
- Presentation Gate 实际文章 14 项全部 PASS；Sermon gate tests 22/22、email workflow protection tests 4/4，合计 26/26 PASS；70 个正文段落，0 列表项，未检出已知中文内部提示。
- `npm run build`：357 pages PASS，无 warning/error/duplicate；`git diff --check` PASS。
- `AGENTS.md` 增加生产自动化不可擅自取消规则；`docs/content-publishing-error-prevention.md` 新增讲员提纲/舞台提示与邮件工作流权限两项防错规则；新增负向 fixture、文章专项 regression、email workflow protection test，并将该 test 接入邮件工作流发送前步骤。
- 正文整改提交 `e768301ecb8549c4c3fe036f5dd19123a1b8d00a` 已 push；Cloudflare Pages deployment `c5517472-ff02-4b73-b920-69a4445c629f` Active，线上 `/deployment.json` 回读 commit 匹配。文章页 HTTP 200，标题/作者/三个动作/ARM 均存在，编号提纲与内部舞台提示均不存在；首页、RSS、Sitemap 验证通过（RSS/Sitemap 各 1 条）。
- 自动 push 通知 run `46265199704` 成功但按规则未触发（本次是修改既有文章）。Owner 授权后，check-only run `46266342625` 确认 D1 无既有发送记录；正式发送 run `46267118084` 成功：1 篇、2 位收件人、2 成功、0 失败、0 跳过。D1 记录 ID `44` 状态 `sent`，时间 `2026-11-29T13:22:40.894Z`。发送后 check-only run `46267153900` 命中重复发送保护，确认已有 sent 记录，未发生重复发送。原 run `46238688691` 的 CANCELLED / 未发送历史永久保留。
- 事故与完整整改记录：`docs/tasks/20261129-post-publication-quality-remediation/RESULT.md`。当前状态：`PRODUCTION_CORRECTION_PUBLISHED_ONLINE_VERIFIED / EMAIL_NOTIFICATION_SENT`。

## 2026-11-29 — 诗篇 77:10–15《记念神的信实（教会五周年）》发布（PUBLISHED_ONLINE_VERIFIED / RELEASE_CLOSED）

- Website consumer candidate alias 修复独立审核 10/10 PASS，报告 SHA-256=`f27a25f8b837ac342c37cb6c82b8f94b950df1ec2ba3251f6312c0d405a729f9`；canonical integration 完成。
- importer 对“诗篇77篇10节到15节”标题格式的识别修复已完成。全 Python 353/353、parser focused 11/11、Knowledge Layer 313/0/0、Tag Pipeline 27/27、Astro build 357 pages PASS。
- v1.3 package validation 6/6 PASS；consumer dry-run / publish PASS，正式导入 1 篇。articleId=`post-6535b6fa308faeb8`；slug 路由以 build 输出为准：`2026-11-29-诗篇-77-10-15记念神的信实-教会五周年`。
- NAS append-only archive 已完成：`/Volumes/share/教会讲道/20261129_诗篇77:10-15_记念神的信实（教会五周年）_Patrick`；3 files / 726,053 bytes，逐文件 SHA-256 与总字节校验 PASS。通知关闭。
- 内容提交 `c2424f502adb3f0674fe4ea2eec4a7eb074974de` 已 push；Cloudflare Pages deployment `22a559f2-e58f-4fe8-b9a5-63ea1dab355d` success。`/deployment.json` commit 匹配；文章页 HTTP 200 且正文检查通过；首页出现文章；RSS 标题 1 次；Sitemap 编码 URL 1 次。邮件 workflow `46238688691` 已取消，未发送邮件。
- 任务结果：`docs/tasks/20261129-sermon-psalm77-5year-anniversary/RESULT.md`。最终状态 `PUBLISHED_ONLINE_VERIFIED / RELEASE_CLOSED`。

## 2026-11-29 — Website Consumer v1.3 Owner Gate integration + Share article（PUBLISHED_ONLINE_VERIFIED / RELEASE_CLOSED）

- 历史首轮独立审核固定分母 A01–A13：12 PASS / 1 FAIL / 0 BLOCKED；唯一阻断 A04 为 Owner-Gate-bound v1.3 Schema 接受顶层 `fidelity_status=authorized_exception`。原报告保持不变，SHA-256=`ca8d841371a7fff6230f041a18d30e202da88b0297b0ff625c534240b9a85ef1`。A04 已完成最小整改；R1 独立复审 `PASS_WITH_FINDINGS`，报告 SHA-256=`2e111a039a984db22010fb9302b5e3209ba96dfbf6e0443f4b78db3a662d4ac9`。
- Website canonical 固定分母 A01–A10 独立审核：10 PASS / 0 FAIL / 0 BLOCKED，整体 `PASS_WITH_FINDINGS`；20/20 冻结文件 SHA-256 MATCH。唯一非阻断 finding：环境未安装 Python `jsonschema`，未宣称完整 Draft 2020-12 meta-validation。独立报告 SHA-256=`ad7b4225b81c8d770623c1902279e82fe88b2cbb3741f69d3c2796a1b1f15fff`。初审 FAIL、A04 remediation、R1 与 canonical audit chronology 均保留。
- 文章《罗马书 12:17-21｜众人以为美的事要留心去做》已按 Owner 对 exact article 的授权，在 Website canonical 重新构建 v1.3 package 并受控导入。slug=`2026-11-29-罗马书-12-17-21｜众人以为美的事要留心去做`；articleId=`post-a7627cf5df097be0`；source SHA=`4ba84018b94ae3d171dc0893a8530a1dec01d80fd198ffc5ce3913dddd0538b7`；candidate SHA=`b702e617064490eb506a41eb5e86c9141414aaae167857cc47a862870268708b`；canonical package SHA=`53d666ab4cbaeacc92ea03e114006d93c8dbdb9d7075823f2063a0c307323b05`。
- Canonical Consumer plan / dry-run / publish 均 PASS；Owner Gate、五路径身份绑定、正文结构 Gate 均 PASS。正式导入 1 篇、版权复核 0、缺少经文 0。邮件通知保持 `manual_authorization_required`，未发送；Share archive=`not_applicable`，未访问 NAS archive。
- 发布后验证：Full Python 349/349、Knowledge Layer 312 posts / 0 errors / 0 warnings、Tag Pipeline 27/27、Astro build 356 pages、`git diff --check` PASS（仅 CSV CRLF→LF 提示，无 diff-check error）。Website release commit `7d3598034c82dd5803868bef56b099715976979b` 已 push 至 GitHub `main`，Cloudflare Pages Production deployment ID=`fec85293-f462-4a5c-a72e-62a7640c6f2f`，source=`7d35980`。线上 `/deployment.json` 精确匹配 commit，builtAt=`2026-11-29T00:28:35.924Z`；文章页 HTTP 200、标题/正文/canonical identity 核验通过；`/rss.xml` HTTP 200 且含文章条目；`/sitemap.xml` HTTP 200 且含文章 URL，`robots.txt` 正确指向 `/sitemap.xml`。当前状态：`PUBLISHED_ONLINE_VERIFIED / RELEASE_CLOSED`。
- 任务记录：`docs/tasks/20261129-website-v13-owner-gate-consumer-integration/`；文章发布证据由 Sermon task `tasks/current/20261129-share-95-good-deeds/` 管理。
## 2026-11-21 — 分享文章《神如何看待我们的善行？》已发布并完成通知（RELEASE_CLOSED）

- Bible-v2 中文候选已独立忠实度审核并由通用状态机正式接收：39/39 Complete、0 material finding；Project Bible CUVMPS Rv2 gate 25/25 引用、15/15 直接引语匹配。
- Website 已按 v1.3 package-bound 路径正式导入并发布：articleId=`post-8db3e78d383a8c06`，slug=`2026-11-21-how-does-god-view-our-good-deeds`；无单一主经文按已确认 metadata 处理，不人为指定主经文；Share archive=`not_applicable`。
- 为支持 metadata 已确认的非单一主经文 Share，最小修复 Share importer：仅 v1.3 package-bound 且 `metadataStatus=confirmed` 时允许无主经文发布；未确认 metadata 仍 fail-closed。新增回归测试。Python 306/306、Tag 27/27、Knowledge Layer 310/0/0、Astro build 354 pages PASS。
- 发布 commit `9e6aa22d963f3b4c269ea6d237a401d386571647` 已 push；Cloudflare production `/deployment.json` 精确匹配该 commit，builtAt=`2026-11-21T11:25:03.153Z`。文章页 / RSS / Sitemap 均 HTTP 200，标题与正文、canonical、RSS 单条、Sitemap 单条均核验通过。
- Email workflow run `44898944204` / job `136830503860` completed/success：1 post、2 recipients、2 success、0 failed、无 skipped slug。
- 原始 PDF 未移动或修改；未访问 NAS，未执行 TTS/R2。任务结果：`docs/tasks/share-article-how-does-god-view-good-deeds-20261121/RESULT.md`。当前状态 `PUBLISHED_DEPLOYED_NOTIFIED / LIVE_VERIFY_PASS / RELEASE_CLOSED`。

## 2026-11-20 — Website canonical 同步 Stage F 与 v1.3 操作指引对齐

- canonical workspace `/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目` 已 fast-forward 同步至 `origin/main`；当前 `main` / `origin/main` 同为 `60e48148f1546477a1e990e199123b40e0477727`。
- 同步前先将原有 4 个本地文档修改保存到 `stash@{0}`，同步后恢复；`STATUS.md` 与 `docs/tasks/current.md` 的冲突已保留远端 Stage F 记录和本地 2026-11-18 提示词治理记录。原 stash 保留作为额外恢复点；提示词长度治理的 4 个文件差异已通过独立 checkpoint `e48d39b` 提交。
- 发现 canonical 操作指引仍把 Stage F 写成未启用，已将 `AGENTS.md`、`CONTENT_WORKFLOW.md`、`docs/统一内容整理与发布流程.md`、`docs/content-publishing-error-prevention.md`、`skills/article-workflow.md`、`docs/sermon-content-rendering-binding.md` 对齐到 v1.3 当前生产入口；旧 v1.0/v1.1/v1.2 与 legacy 命令保留为历史/在途兼容，不再作为新内容流程。
- canonical 现场验证：Python 全量 `305/305 PASS`；Stage F focused `94/94 PASS`；Node sermon rendered-structure `21/21 PASS`；Tag Pipeline `27/27 PASS`；Astro build `353 pages PASS`；5 个相关 CLI help、`git diff --check` 均 PASS。
- 本次仅做本地同步、文档对齐与验证；未导入/发布真实文章，未访问 NAS，未执行 TTS/email/notification/deploy。两条文档任务线已拆分为独立 Git checkpoint；Stage F 操作指引 checkpoint 随本次提交收口。未执行 push。
## 2026-11-20 — 分享与讲道统一发布治理（Stage A/B PASS；Stage C/D/E/F Master accepted PASS_WITH_FINDINGS；repository release merged；production cutover DEPLOYED / LIVE VERIFIED）

- Stage F 已获 Owner 于 2026-11-20 明确授权，并由 Master 于 2026-11-20 接受 `PASS_WITH_FINDINGS`。冻结计划 Revision 01 SHA-256=`46fb82aabb7f2e248b946e010d757e1b5bfc01aa42338af4d751c9e4bf4e9b3f`；固定分母 F-01..F-11 未调整。F-01..F-07、F-09..F-11 PASS；F-08 PASS_WITH_FINDINGS，唯一非阻断 finding 为部分 Workflow→Importer 测试使用 mocked subprocess dispatch。独立报告 `tasks/current/20261115-unified-share-sermon-publication-governance/independent-audit/STAGE_F_AUDIT_REPORT.md` SHA-256=`27700237647643af609c5c3102ed13a6422cc9453997cbb577ea3c0f325bebe41`。
- Stage F implementation report SHA-256=`3e6a8c5e838dfd66ae1eb47768e4860e7c4cbb202accf8adb571d507ee9cf5dd`；独立审核请求 SHA-256=`fb838b25812c3a9fd6d6c424f8ef53b3b6fceb3f7dfcd5c356b517cc6413ead0`；独立审核报告 SHA-256=`27700237647643af609c5c3102ed13a6422cc9453997cbb577ea3c0f325bebe41`。
- Producer construction worktree 的 `generate_prepublish_md.py` 与 `build_website_publication_package.py` 新内容默认已改为 v1.3，显式 v1.2 legacy compatibility 保留。Website construction worktree v1.3 写入授权已从 consumer 传递并在 workflow、Share importer、Sermon importer 各层独立强制；Sermon direct importer 额外复核 package/schema、source folder、speaker/date/category、presentation artifact。
- 最新验证：Website Python `305/305`；Stage F focused `94/94`；Sermon Python `60/60`；Sermon producer focused `28/28`；Website Node `21/21`；Tag fixtures `27/27`；Python compile、CLI help、`git diff --check` PASS。
- Stage F bounded repository release 已完成：Website PR #3 merge commit=`79e5be408b1830d14afe555dbef852a3828e3e8a`；Sermon PR #3 merge commit=`ab88dc629bd3391507f10a5e3c8b3be85018c0fa`。Website local build 353 pages PASS。Release report `tasks/current/20261115-unified-share-sermon-publication-governance/STAGE_F_RELEASE_REPORT.md` SHA-256=`28163875ee15ae63fdb2207ece2d3ab3fae37e77253f98fb8f201374648a0a83`。Live `ronniecross.com/deployment.json` HTTP 200，commit 精确匹配 Website merge commit `79e5be408b1830d14afe555dbef852a3828e3e8a`，builtAt=`2026-11-20T08:38:07.471Z`。`/`、`/rss.xml`、`/sitemap.xml`、`/search-index.json` 均 HTTP 200；`/about` canonical redirect 后 HTTP 200。Production capability cutover 已 DEPLOYED / LIVE VERIFIED。canonical local worktrees 的既有 dirty 文件未触碰；未导入真实文章、未访问 NAS、未执行 TTS/email/notification。

- Stage B Remediation 01 独立复审 PASS 已由 Master 接受；正式报告 SHA-256=`9a4616989cd8cbdd390158dca14b40cd27f6ccff885a4b0c164604c0bbaed0ea`。Stage B 首轮 FAIL 与 Stage A chronology 保持原样。
- Stage C 首轮独立审核正式 FAIL：F-01（P1）直接 Share importer 可绕过 package 并写入；F-02（P2）底层 workflow 未绑定调用者 source/metadata。原报告 SHA-256=`967cc403d54d27efedc02dc8b50870aedcb5ec1a597178ff4fd77ac2e41e8d47`。
- Stage C Re-Audit 01 正式 FAIL：nested raw path / symlink alias 可绕过 source identity；报告 SHA-256=`48dfec6ce2ef11e86776d024ba747729e2096c6b9c0cfb511fc5b965cf43e77c`。
- Stage C Re-Audit 02 正式 FAIL：workflow 未拒绝 missing source，且 Website shared helper 与 Sermon Owner mirror 不一致；报告 SHA-256=`88b6c116ee2087e5e5a0d12c627aaa7e7d471d470f8eb8b7cdb206fde5178963`。
- Remediation 03 修复 source existence / regular-file gate、strict expected_source API 与 shared helper mirror；本地验证 Python 266/266、focused 65 executions / 48 unique、legacy 25/25、Tag 27/27。实施报告 SHA-256=`3acda94e0d15f0abde9f5da8b5830eb225d86a21d9e2aa80408e8332328ec046`。
- Stage C Re-Audit 03 正式 FAIL，唯一新增阻断 LEGACY-01：旧版 Share workflow 未传作者时 importer 对 None 调用 strip() 导致 AttributeError。报告 SHA-256=`8656e20ed2f421b69dff0b9f39d9dba8d3ef6474e7b434168394badd296a63a5`；该 FAIL 保留，不被本次整改覆盖。
- Remediation 04 仅修复 LEGACY-01：legacy workflow 未提供作者时传入 Ronnie；direct importer 对 None/空值安全回退 Ronnie；显式作者保留；fallback 不进入 v1.3 package-bound 路径。新增 direct importer、真实 workflow-to-importer 与显式作者回归。
- Remediation 04 本地验证：全 Python **269/269 PASS**；Stage C focused **68 executions / 51 unique PASS**（扣除 17 inherited duplicates）；legacy **25/25 PASS**；Share Tag Pipeline **27/27 PASS**；Python compile、Node syntax、`git diff --check` PASS。实施报告：`tasks/current/20261115-unified-share-sermon-publication-governance/STAGE_C_REMEDIATION_04_REPORT.md`；独立复审请求：`INDEPENDENT_AUDIT_REQUEST_STAGE_C_REAUDIT_04.md`。
- Stage C Remediation 04 独立复审整体 verdict 为 **PASS_WITH_FINDINGS**；报告 SHA-256=`08f81f3383688a7e614acf62167d5054a4c72edb61758ef54a61e742aaa7cc63`。LEGACY-01 已关闭；direct importer、真实 Workflow → Importer、v1.3 package-bound author isolation、F-01、F-02、source identity 与 Owner mirrors 均 PASS。回归：269/269 Python、68 executions / 51 unique focused、25/25 legacy、27/27 Tag Pipeline，compile / Node syntax / diff-check PASS。
- Master 最终接受 Stage C：`ACCEPTED · PASS_WITH_FINDINGS`。RF-01（path-based source validation 的 TOCTOU residual）登记为非阻断风险；当前 trusted raw root threat model 下不阻断，若未来存在不可信并发写入者则重新评估 no-follow descriptor handoff。
- Stage D 范围与 D-01..D-12 验收标准按冻结计划执行；计划 SHA-256=`95e6da3471bdc8c9869f83b1949cfb4fb77113dda07b06ba287f4ca56705e93e`。完成 Website/Sermon 双项目文档冲突复核和入口对齐；主要冲突是旧 `publish share` / `publish sermon` 操作段可能被误认为 v1.3 新入口，现已明确标注 Stage F 前 legacy/current production compatibility；v1.3 统一受控消费入口为 `publish-contract`，仅 `plan` / `dry-run`。
- Stage D 首轮独立审核正式 **FAIL**，唯一阻断 D07-F01：v1.3 package-aware Sermon workflow 未绑定调用者 `--folder` 与 package source。原 Auditor 报告 `independent-audit/STAGE_D_AUDIT_REPORT.md` SHA-256=`1670f52a665f4c0db14fd6329884f376c24d6f8cdd0c1f8d34e39866977957c1`，原报告保留不改。
- Master Remediation 01 已在 Website construction 修复：从 package-bound prepublish `source` 解析 Sermon folder，拒绝缺失/不匹配值；正确 folder、错误 folder、缺失 folder 和 legacy 兼容测试已覆盖。全 Python 272/272、Stage C/v1.3 focused 71/71、legacy 25/25、compile、diff-check PASS。实施报告双项目 SHA：Website `0959df7fa2f6e0d78891c1a8c3ef8f083324a562677ce24dc270ca2634f80e92`；Sermon `864bd776571953d24bf4c189699ba67f74e117e98eb4db46882b23eb872d77ae`。
- 独立复审请求：Website `INDEPENDENT_AUDIT_REQUEST_STAGE_D_REAUDIT_01.md` SHA-256=`92b5a238d254949d2063d5f560beacf04db0016f0148e5350724c0c059004dd6`；Sermon mirror SHA-256=`19dbcdab2e868e4fa21a1da100dac78f3710a0b7f0162c301f9aeb8adb775a08`。Auditor 唯一报告路径：Website construction `independent-audit/STAGE_D_REAUDIT_01_REPORT.md`。
- Remediation 01 之后当时的状态为 Stage D FAIL / NOT ACCEPTED，等待 Re-Audit 01；该状态记录保留为历史 chronology，不代表当前进度。
- Stage D Remediation 01 独立复审正式 **FAIL**，发现 D07-F01-R01：package-bound in-root symlink alias 可使 importer 解析到另一个真实 Sermon 目录。Auditor 报告 SHA-256=`60181632307336e1c194581ffea095d84617cc7740ce789529b741aa45869df4`，报告保持不变。
- Master Remediation 02 已在 Website construction 修复：selector/workflow 严格解析 canonical folder，拒绝 symlink alias；v1.3 workflow 将 expected canonical source folder 传给 importer；importer 在 presentation gate 前独立复核，并在 package-aware iteration 跳过 symlink 目录。新增 in-root alias、importer positive/mismatch/entrypoint 回归。
- Remediation 02 验证：Workflow/importer focused 17/17；Stage C/v1.3 focused 77/77；legacy 25/25；Full Python 278/278；Stage F `--allow-write` negative 1/1；compile、CLI help、`git diff --check` PASS。实施报告 SHA-256=`f7a21b22af3fc56ecc362b040c470a57af9a0c3dc0250ee3a619eb1cd66868bd`。
- Independent Re-Audit 02 请求已建立：`INDEPENDENT_AUDIT_REQUEST_STAGE_D_REAUDIT_02.md`，SHA-256=`2ddb1dbd30cd8bc8a153d1dd4e638e810506af61eb1516b3d37d5686f0c9055b`；唯一 Auditor 报告路径为 `independent-audit/STAGE_D_REAUDIT_02_REPORT.md`。
- 以上为 Re-Audit 02 回交前的历史状态记录。2026-11-19 Auditor Re-Audit 02 正式 **PASS_WITH_FINDINGS**，Master 已独立核验并接受 Stage D：D-01..D-11 PASS，D-12 PASS_WITH_FINDINGS；D07-F01-R01 已关闭。报告 `tasks/current/20261115-unified-share-sermon-publication-governance/independent-audit/STAGE_D_REAUDIT_02_REPORT.md`，SHA-256=`771cc20c2fba9eab9447db606a90d26f04feeff86bef50fca59aaa000cca5812`。非阻断发现：路径式文件操作仍有 TOCTOU residual，仅在当前 trusted raw-intake threat model 下接受；若未来允许不可信并发写入者，须另行授权 descriptor-based/no-follow 设计。Sermon construction `STATUS.md` / `tasks/current/index.md` 的 Remediation 01 历史 SHA 指针不一致已记录，未在本次擅自修改，留待独立状态对账。当时 Stage E 为 **Master synthetic execution complete / independent audit pending**；其后于 2026-11-20 经独立审核并由 Master 接受为 **PASS_WITH_FINDINGS**。Stage F **DISABLED**；v1.3 non-dry-run 继续 fail-closed，现行生产入口/default 不变。原始 Stage D FAIL 与 Re-Audit 01 FAIL chronology 均保留。
- Stage E 冻结验收计划 SHA-256=`172b33f4fdc514731ec45fcf8a2c5e63d3bf4307dd6901bfa505b48c6d3d5beb`；执行报告 SHA-256=`a9467b64570c1be2e5bab51f1bbed20782419db851d0cffdaf65ba635dc39ff9`；独立审核请求 SHA-256=`b78b25afa0b3febe691ab89a60b4628b3e6538e1a181a3e75beb1e1c8509679e`；Auditor 正式报告 `tasks/current/20261115-unified-share-sermon-publication-governance/independent-audit/STAGE_E_AUDIT_REPORT.md` SHA-256=`6121e3b95145f93c79792a2f411fbc7d63b4f06ed8a4b3d589afea952b7131d3`。Master 于 2026-11-20 正式接受 Stage E：E-01..E-08 PASS，E-09 PASS_WITH_FINDINGS；E-F01 CLOSED。非阻断 finding E-AUDIT-01：synthetic E2E 最终 workflow dispatch 使用 stub，不冒充真实 importer；独立 importer/workflow 回归证据满足冻结 E-08，不构成阶段阻断。初始 E-F01 FAIL chronology 保留。该句记录 Stage E closure 时 Stage F 尚未获授权的历史状态；Owner 随后于 2026-11-20 授权 Stage F，当前 implementation 已开始。canonical production routes/defaults 仍未切换。
## 2026-11-18 — Codex 任务提示词长度治理规则落盘

- 已在 `AGENTS.md` 明确：提示词不膨胀，完整任务写入正式 task/handoff，提示词只写任务概要、角色、必要工作区、交接文档路径和关键权限/停止边界。
- 已在 `docs/task-handoff-protocol.md` 补充具体分工：任务背景、范围、合同、验收、测试、证据、写集、禁止事项和实施步骤归正式交接文档；短提示词负责定位任务并指向交接文档。
- 本轮仅文档修改；未运行构建，未执行 Git staging/commit/push、部署或其他生产副作用。


## 2026-11-15 — 分享文章《我们如何在基督的恩典和知识上长进？》发布

- Hermes Telegram 三段实战训练已按 Owner 决定终止；不再派发 CHUNK 02/03、不重试 Provider、不启动 Hermes、不向 Telegram 重发。保留 CHUNK 01 PASS / T1 provenance PARTIAL、CHUNK 02 WRITE_STATUS_UNKNOWN、CHUNK 03 未验收等历史状态，详见 `docs/tasks/realtime-staging-test-20261029/TRAINING_TERMINATION_AND_OWNER_TAKEOVER_20261115.md`。
- ChatGPT 按冻结英文源稿接管全文翻译，直接经文引用按 CUVMPS Rv2 Project Bible 核对。整篇没有独立 Auditor 忠实度审核，frontmatter `reviewed: false`。
- articleId=`post-6bd262ae025f7fdd`；slug=`2026-11-15-grow-in-grace-and-knowledge-of-christ`；canonical URL=`https://ronniecross.com/posts/2026-11-15-grow-in-grace-and-knowledge-of-christ/`。raw SHA=`c2bd8e31790a9fae08003c8faf0768a71a7e6be77e8c92a720c599477fbc992c`；processed/post mirror SHA=`14b7b3a0cae8a9e661eac85be261aa1a7946c2c56bfa8d8bca06e2155d165a4d`。
- Tag Pipeline 27/27、Knowledge Layer 309/0/0、Astro 353 pages、RSS/Sitemap each one item 均 PASS；最终 build 无 Duplicate id warning。
- 原有三份治理 dirty changes 原样保存在本地分支 `task/preserve-governance-dirty-20261115`，commit=`fde9ebed8db69fb3970d8ac6318674685821d8ec`，未 push；canonical main 已成功 sync 后发布。
- 本篇 publication commit 与本条记录同一提交；push 自动触发 Cloudflare deployment 与邮件通知 workflow。首次发布时记录 `PUBLISHED_PENDING_NEXT_PREFLIGHT_VERIFY`；2026-11-15 后续 preflight 已全部 PASS：线上 `/deployment.json` commit 与本篇一致；canonical 页面 HTTP 200 且正文身份正确；RSS HTTP 200（309 items，本篇标题 1 次）；`/sitemap.xml` HTTP 200（348 URLs，本篇 slug 1 次）；邮件 run `43719100999` completed/success，1 post、2 recipients、2 success、0 failed。当前 `RELEASE_CLOSED / LIVE_VERIFY_PASS`，详见 `docs/tasks/share-article-grow-in-grace-knowledge-20261115/RESULT.md`。
- 分享文章不适用讲道 NAS 归档；未执行 NAS/TTS/R2。完整记录：`docs/tasks/share-article-grow-in-grace-knowledge-20261115/RESULT.md`。

## 2026-10-29 — 分享收件系统元数据过滤（代码已验证，未发布）

- 依 Owner 批量收件决策，`inspect share` 与 `ingest share` 只忽略 `.DS_Store`；不增加单篇入口、不修改讲道扫描/校验移动，现有 Finder 元数据保留在 NAS。定向回归 3/3 PASS，完整 Python 回归 187 项中 1 个旧讲道 Tag Pipeline mock ERROR（未在本轮扩大修复），真实分享收件只读检查业务 PDF 1 篇及 SHA PASS。
- 后续修复旧讲道 Tag Pipeline 测试替身：补齐 presentation Gate 的 JSON 证据及两次 subprocess 调用断言，生产发布路径未改；完整 Python 回归已重跑 **187/187 PASS**，此前 1 ERROR 作为历史记录保留。
- 本轮未执行真实 Ingest、Git sync/commit/push、部署、通知或 TTS。网站 Git 原有历史音频修复任务目录未追踪且保留；本次代码与文档改动待后续精确 Git 收口。正式发布前仍须执行上次发布 preflight 及同步 Gate。

## 2026-10-13 — Patrick 有声阅读代码及统一上次发布核验

- Patrick exact-one 必要代码 28/28 已经单独 commit/push (`4ab066223c9ecb5a09258aebb99d256d0f17e5b6`)，生产站点 deployment.json 已 fresh readback 对应版本。
- 此前两个 canonical 规划 dirty 文件已独立纳入文档 commit `c562ef8f28dc0a8089dea01ac2e89f2efd93fed6`，与业务代码提交隔离。
- 最新 Owner 策略：文章或音频本次网站 Git push 后不等待 Cloudflare 终态；下一次网站文章/音频发布必须先核实上一轮相应发布结果。音频入口拒绝 missing、pending、unknown、stale receipt，只有与 HEAD/origin/main 匹配的 VERIFIED receipt 允许发布；普通文章仍保留既有 Publication Fast Lane 人工 preflight，不宣称已接入通用机器事务平台。
- 本次局部回归 Python 175/175、Node 2/2、Astro 346 页 PASS；无真实 Patrick TTS/NAS/R2/upload 执行，也未启用 future automatic selector。各轮 FAIL/BLOCKED/PASS chronology 不互相覆盖。



## 2026-10-11 — 历史81篇讲道排版修复 P1→P2→P3

- 本轮据 81 篇旧 FAIL 发现清单定向修复，先 P1=19/19，再 P2=34/34，最后 P3=28/28，全部获得当前结构 Gate PASS；其他 139 篇旧 PASS 未改。旧 FAIL 与新 PASS chronology 均保留。
- 81 篇 `posts/processed` 双副本各自 frontmatter（包含 articleId、发布日期、作者、经文）严格保留；正文原语义词序不变，仅调整视觉编号、Markdown 并列结构、标签标点和清理幻灯片标记；不改 raw/NAS/E1/Project Bible。
- 604/604 mirrors、346 Astro pages、presentation fixtures 20/20、tags 27/27、Knowledge 302/0/0 PASS；P1/P2 典型页面 Chrome 390px 真实独立 `li`、无 overflow，截图与 DOM JSON 留存在本地 `logs/sermon-historical81-repair-20261011/`。
- 精确范围与每篇旧/新 SHA、81篇具体发现见 `docs/tasks/sermon-historical-presentation-triage-20261011/REPAIR_RESULT.md`；不声称已完成81篇逐篇 iPhone Safari 验收或生产网站异步最终 readback。

## 2026-10-11 — 讲道排版质量门专项整改

- 对 Patrick《活着就是基督》手机截图事故进行现有 Website presentation Gate 修复：新增中文并列要点结构检查（含“三个要点”数量一致性），canonical sermon importer prewrite 强制执行 fail-closed；不修改已通过 E1 的正文候选或任何历史文章。
- 新增真实事故/正常结构回归样本，20/20 tests PASS；先前其他旧文可能存在独立排版问题，本次未批量修复。
- 实际 Astro 346 pages build PASS；390/360px Chrome headless 真实页面 DOM：3 个 `li`、相同 `ul` 父节点、无横向溢出；390px 截图已目视核对，证据在 `logs/sermon-presentation-hardening-20261011/`。后续每篇首次发布仍必须留存可视化验收，不能仅靠测试数量。
- 详细专项结果 `docs/tasks/sermon-presentation-quality-gate-20261011.md`；此前 E1 / NAS / Website 发布 chronology 未改变。

## 2026-10-11 — Patrick《活着就是基督》讲道发布事务

- 本文独立 E1 91/91 零阻断，Sermon Owner 已正式 accept 为 `independently_verified / release_ready`，历史 BLOCKED 与 v2 FAIL 保留。
- 受控经文检查、`sermon-presentation/v1` exact-record identity、v1.2 package 及网站 `SERMON_PRESENTATION_STRUCTURE_PASS / publication_structure_ready` 均通过；站点镜像 604/604、Knowledge 302/0/0、Astro 构建 346 pages 完成。
- 网站本文正式 articleId=`post-072eda6a5bfbe1f9`，speaker=`Patrick`，scripture=`腓立比书 1:20-30`；原始 PDF、英文及中文在 NAS 受保护区 3/3 SHA exact。
- 前次 Does James 4 / Curve Ahead 线上网页、RSS/Sitemap 与两次 GitHub 邮件工作流 terminal 已核实；本篇 prepublish website dry-run v1/v2 FAIL zero production side effect、v3/v4 PASS chronology 全部保留。
- 本篇 scoped website Git commit/push 与通知触发应以最终 Git/GitHub readback 为准；本轮生产部署/邮件异步终态按 Publication Fast Lane 由下次 preflight 确认。

## 2026-10-10 — Read-aloud REAL_USAGE / MAINTENANCE readiness

- First-stage closure Git disposition is complete: commit `e7ce0cb` was pushed to `origin/main`; fresh readback confirms `HEAD == origin/main` and clean canonical tree before this REAL_USAGE status update.
- Current operating mode is `REAL_USAGE / MAINTENANCE / ISSUE_DRIVEN_REPAIR`.
- Existing Website player remains the native browser audio control (`controls`, `preload="metadata"`); both production articles currently render the expected audio URL live.
- Both R2 MP3 objects fresh-return Range `206` with `Content-Type=audio/mpeg`; Pilot 1 size=`7337901`, Pilot 2 size=`4848045`.
- Thin tick LaunchAgent fresh readback: `com.ronniecross.read-aloud.tick`, interval=`300s`, last exit=`0`; current not-running state is expected for the short one-shot trigger.
- Durable workflow current truth is terminal/idle: one current workflow is `COMPLETE`, cleanup=`CLEANUP_ELIGIBLE`, open repairs=`0`, with NAS/R2/live verification true and no automatic or operator action pending.
- No production compatibility defect was found in this read-only check, so no business code was changed.
- Remaining acceptance is intentionally human/device-only: iPhone Safari, macOS Safari and Chrome playback/pause/seek plus >=10-minute continuous playback; Pilot 2 full listening remains provisional.
- Minimal checklist: `docs/tasks/article-read-aloud-real-usage-acceptance-20261010.md`.
- Do not reopen engineering expansion unless real usage produces a reproducible defect or a new explicit business goal.

## 2026-10-04 — Sermon presentation boundary hardening

- 《前方弯道》paragraph-collapse 事故的系统整改已在 Owner-local construction worktree 完成并全量验证：fidelity candidate 与 presentation artifact 正式分层；new sermon publication 强制 `sermon-presentation/v1` binding / `--presentation-file`；Website structural Gate 升级为 `SERMON_PRESENTATION_STRUCTURE_PASS / publication_structure_ready`。
- 新 hard checks：`paragraph_collapse_guard`、`rendered_block_density`、`heading_render_integrity`；旧 `MECHANICAL_PRESENTATION_PASS` 仅作 legacy chronology，不再是 publication acceptance authority。
- 验证：Website Python 61/61、Node presentation 14/14、mirrors 600/600、Knowledge 300/0/0、tags 27/27、forced build 344 pages、diff-check PASS。
- 真实 Curve Ahead cross-project candidate：144/144 text identity，138 p / 6 H2 / 144 blocks，package validator/consumer plan PASS。
- 历史只读扫描 219 sermon posts，发现 exact1 同类旧结构坍塌：`2026-07-09-马太福音-7-1-6｜论断人.md`（4300 chars / 1 p）；本轮只登记，不自动修复。
- chronology 保留：Attempt 1=`BLOCKED_INDEPENDENT_AUDIT_WEBSITE_NODE_DEPENDENCIES_NOT_MATERIALIZED`；B-01 targeted re-audit=`PASS_TARGETED_INDEPENDENT_REAUDIT_B01 / READY_FOR_CANONICAL_ADOPTION`。用户已单独授权本整改 canonical adoption + Git commit/push。

## 2026-10-04 — 《前方弯道》presentation-only hotfix

- Incident：首次 publication post 正文被 importer normalization 压成 1 个 4091 字 paragraph（0 blank lines / 0 H2）；现有 `sermon-publication-presentation-mechanical/v1` 未覆盖整篇 paragraph-collapse，因此此前 mechanical PASS 不能代表完整排版 PASS。
- Hotfix 边界：不改 frozen candidate 任何文字；从 fidelity PASS 的 144 条中文记录重建 Website Markdown block，仅增加 blank-line boundaries、6 个 source-native H2（引言 / 我们的挑战 / 我们的处境——请读第1节到第4节 / 我们的选择 / 我们的把握 / 结论），并用 Markdown emphasis 包裹原有经文题头以满足现有 scripture-label Gate；去除 Markdown 标记后与 frozen candidate 144/144 逐行完全一致。
- 修复后 rendered evidence：138 `<p>` / 6 `<h2>`；presentation gate PASS；mirror 600/600 PASS；build 344 pages / Complete。
- articleId、slug、publishedAt、author=`Patrick父亲` 均保持不变；这是 existing-post presentation correction，不是新 publication object。
- 后续另行整改 presentation Gate 的 paragraph-collapse mechanical hard gate；本轮先恢复当前公开文章可读性。

## 2026-09-27 — Publication Fast Lane governance remediation

- 正式规则已整改：本次 publication 不再等待本次 Cloudflare/live/email terminal；完成 commit/push、deployment/notification trigger、NAS/registry/status/Git closure 后记录 `PUBLISHED_PENDING_NEXT_PREFLIGHT_VERIFY` 并结束。下一次内容发布开始前，先核验上一轮 production deployment、canonical URL、RSS/Sitemap 与 notification result；上一轮未 PASS 时不得叠加新发布。
- Publication Fast Lane 的计划内人工断点只保留 independent reviewer handoff。Reviewer PASS 后 Owner 自动连续进入 scripture gate → publication preparation → Website consumer → build → commit/push → deployment/notification trigger → NAS archive → registry/Git closure；真实 blocker 仍 fail-closed。
- 一次 exact-object `授权发布`（或 current task 已明确包含正式发布）是该 frozen publication object 的 bounded transaction authority；不再把 commit、push、deploy、email、NAS 分拆成重复授权。普通开发/治理/修复任务仍保持原有细粒度 Gate。
- Speaker identity 改为显式完整值：`Patrick` 与 `Patrick父亲` 是不同 identity；显式 speaker 不得被 substring/contains fallback 覆盖；`SPEAKER_TAGS` 仅在没有显式 speaker 时可作为 legacy fallback。
- 本次为 governance/docs-only remediation；未修改业务代码、未触发 build/publish/deploy/notification，未 commit/push。

## 2026-09-27 — 《路得记 1:1-22｜请加满》local publication built

- 当前 verdict：`COMPLETE_COMMITTED_PUSHED_DEPLOYED_NOTIFIED / LIVE_VERIFY_PASS / NAS_ARCHIVED / SERMON_ATTEMPT_2_INDEPENDENTLY_VERIFIED`。
- Frozen v1.2 package SHA=`ebadb6c7efc458debf84d92316f6e811b7741bd6c317ed7e2495932ca81cb3e3`；candidate SHA=`02351979f2e547a6fc98f5d96259410a6b3084d3c7e74fb6370c2810aa689662`；Attempt 2 fidelity 已由 Sermon Owner independently verified，Website 未重开 fidelity。
- Website publication 前两次 fail-closed chronology 均保留：①显式 `Patrick父亲` 被旧 substring alias 覆盖成 `Patrick`；②正文首个子范围 `路得记 1:1-5` 被误判与主范围 `路得记 1:1-22` 冲突。均做 bounded importer compatibility remediation；旧 Patrick suffix 与 genuine conflict fail-closed 行为保持。
- 验证：targeted 9/9 PASS；Python scripts 59/59 PASS；package dry-run PASS；local publish成功；author=`Patrick父亲`；articleId=`post-daed26238a75a8d2`；presentation PASS；mirror 596/596；Knowledge 298/0/0；Tag fixtures 27/27；forced build RC=0 / 341 pages / Complete。
- 正式 `website-publication-result/v1.1` 已写为 `status=built`；`push_status=not_run`、`deployment_status=not_run`、`notification_status=not_run`。Git commit/push、Cloudflare deploy、邮件、NAS archive 均未执行，继续受独立 Gate。
- 后续用户明确将“授权发布”定义为标准发布流程全部收口，并补充授权邮件：Website 主发布 commit=`bb52bf0bd1c3952d09b7ed3b81db160753486e4f` 已 normal push；Cloudflare Pages success，生产 `/deployment.json` builtAt=`2026-09-27T02:46:55.227Z` 且绑定同一 commit；公开 canonical URL=`/posts/2026-09-27-路得记-1-1-22请加满/`，HTTP 200，title/author/两处 targeted-repair 指纹 PASS，RSS/Sitemap 均包含新文章。`verify_publication_release.py` 先后因 Unicode URL 与本机 Python SSL issuer chain 两次 FAIL，随后以 sitemap-derived canonical URL + curl 等价 live verify PASS，chronology 保留。Email run=`36289462999` success：1 post / 2 recipients / 2 success / 0 failed。NAS protected archive 3/3 SHA exact：PDF=`5d46847877e31e80c573b3108f874d21f32dcefab4937263ae6152fd3336f682`、English=`dc6aa3931308003a456bebd71242a2b5febd51de9d4d15c58ebaef315002bf62`、Chinese=`02351979f2e547a6fc98f5d96259410a6b3084d3c7e74fb6370c2810aa689662`。正式 result 已更新为 deployed/pushed/deployed/sent。

## 2026-09-16 — ProjectStandard cross-project mutation / repository binding A5 adoption

- 当前 verdict：`PASS_SOURCE_ADOPTION_CLOSED / MINIMAL_GOVERNANCE_ADOPTED / REPOSITORY_CLOSURE_CLOSED / COMMITTED_PUSHED`。
- Website 已在现有 root governance entry `AGENTS.md` 极薄采用 cross-project mutation exact binding：lawful `READ_ONLY` 保持允许；mutation 前必须由 source-local current authority fresh/exact 绑定 `target root + task/role + bounded write-set + operation class`；`COMMIT` / `PUSH` 额外绑定 exact Website repository identity 且继续分 Gate。
- publication/deploy/email/content/runtime authority 与 `PUBLICATION_FAST_LANE + CONSTRUCTION_ISOLATION` 均未改变；未新增 validator/service/platform/registry/watcher/daemon；未修改 `src/`、`functions/`、`assets/`、`scripts/`、raw/processed/posts。
- 本轮为 governance-only 文档 adoption，不主动运行 build/publish/deploy/notification。Website exact repo=`/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目`，branch=`main`；exact-scope staging verification 与 `git diff --cached --check` 均 PASS。主 adoption commit=`c2f79ca` 已 normal push 到 `origin/main`；随后仅对同一冻结 governance write-set 补齐 closure metadata 并单独提交/推送。

## 2026-09-13 — Sermon presentation list / small-group heading incident remediation COMPLETE

- 正式 verdict：`COMPLETE / TARGETED_REMEDIATION_PASS / 12_OF_12_PRESENTATION_REGRESSION_PASS / COMMITTED_PUSHED_DEPLOYED / NO_FURTHER_ACTION_REQUIRED`。
- 《为爱心祷告》发布后暴露的两类 Website presentation 缺口已做最小 source-owner remediation：非 CommonMark 视觉编号（`1）/1、/1．` 等）不再被当作稳定列表；公开小组分享 H2/H3 仍含 `WAKACHIAI` 时 fail-closed。
- `scripts/validate_sermon_presentation.mjs` 新增 `pseudo_ordered_list_requires_markdown_list` 与 `small_group_heading_public_label`；标准有序列表只接受可稳定渲染的 `1.` / `1)`。新增 5 个事故 fixtures（4 个负向 + 1 个真实 Astro renderer 正向），presentation regression fresh `12/12 PASS`，既有 7 项全部保持 PASS；正向 fixture 机械确认三个问题为独立 `<li>`、H2 精确为 `小组分享` 且无 `WAKACHIAI`。
- 今天修正后的《为爱心祷告》在新 Gate 下 `MECHANICAL_PRESENTATION_PASS`；Knowledge Layer 296 posts / 0 errors / 0 warnings；fresh forced build 338 pages PASS。
- 整改 commit=`5ad5bcd37d70f8f4ad927023a8ff4f611d411b38` 已 push；fresh readback `HEAD=origin/main`。Cloudflare Pages check 已 `completed/success`，生产 `/deployment.json` 绑定同一 commit，builtAt=`2026-09-13T03:00:34.652Z`。
- 规则已同步进入 `docs/sermon-content-rendering-binding.md` 与 `docs/content-publishing-error-prevention.md`。本整改仅属于 Website presentation/display；未重开 sermon fidelity、Project Bible、翻译正式稿或通知语义，也未修改当前线上文章内容。后续新反例必须新建 bounded task，不自动重开本任务。

## 2026-09-13 — Publication Fast Lane dirty-state restoration PASS

- Sermon Parent handoff 指定的 Website canonical dirty-state blocker 已关闭：既有 P4→P5 shadow/preflight/parser lineage 经 formal evidence 归属确认后，以独立本地 commit `6fc35cc` 封存；没有 stash/reset/覆盖/删除或夹带未归属 concurrent change。
- parser remediation fresh regression `55/55 PASS`；随后 `npm run sync` exit=0，`main` 对 `origin/main` 检查为 up to date，canonical 已恢复可 sync 的稳定 fast-lane 状态。
- 本 bounded redecision 未重做 sermon translation/fidelity，未消费新讲道 publication package，未执行 article import/build/deploy/notification。P5/parser commit 的 push 不在本轮单独扩大执行；返回 Sermon Parent 继续 current production route。

## 2026-09-11 — P5 Website scripture parser targeted remediation + independent read-only audit PASS

- Parent-classified blocker `WEBSITE_OWNER_DETERMINISTIC_SCRIPTURE_RANGE_PARSER_COMPATIBILITY_GAP` 已做最小 source-owner remediation：`scripts/import_sermons.py::title_parts()` 仅扩展 spoken range separator 支持 `至`，并仅在紧跟 `至` 时允许首个 `节` 省略；未重写 parser、未 special-case article/package/operation identity。
- test chronology 保留：首轮仅加 `到|至` 后 targeted tests FAIL（1 failure + 1 error）；随后收窄修正后 targeted 5/5 PASS，全部 Python scripts tests 55/55 PASS。
- exact `罗马书12章1至2节` -> `罗马书 12:1-2`；既有 `到`、colon、跨章 range 不回归；exact P5 body 不再产生 `body=罗马书 12` false conflict；genuine conflict 仍 `SystemExit / Scripture conflict detected` fail-closed。
- separate read-only counterexample-oriented verification process PASS；同一 CodexPro session，非独立 LLM context。文章正文、metadata、package、fidelity、Scripture Gate 均未修改/重开；未执行第二次 Website dry-run，未创建新 operation id；build/publish/push/deploy=not_run，notification=suppressed_not_run，production mutation=false，side_effects=[]，commit/push=0/0。返回 P5 Parent redecision。

## 2026-09-11 — P5 successor preflight PASS; exactly one fixed dry-run consumed and fail-closed on Scripture conflict

- Hermes path-only successor SHA=`07c11adfead2b98c3143769434f6c1d657c46e7ed71e2725cc727b8001ddaa5b` 已 fresh-read，并按 current path-boundary 要求 byte-exact复制为 Website task-local carrier；carrier SHA同值，byte equality=true。
- 完整 WEBSITE_CONSUMER_PREFLIGHT=`PASS`：prepublish/official_chinese/English source 均在 RonnieCross content-root 内且 SHA current；staged corrected child SHA exact；metadata.website_source、tags current policy、production_publish_authorized=false、notification_policy=suppress、scope均通过。
- fresh operation id=`p5-same-article-shadow-successor-20260911-v1` 被 exactly one fixed non-production dry-run实际消费；dry-run terminal=`FAIL_CLOSED_WEBSITE_DRY_RUN`，error_stage=`website_dry_run`，consumer stderr=`Scripture conflict detected; please confirm metadata manually: folder=罗马书 12:1-2; file=罗马书 12:1-2; body=罗马书 12`。未重试、未整改。
- website-publication-result/v1.1未创建；dry-run evidence SHA=`3c774594db0b35f4f54a1e371b7b52cb169a49f515b0c87dbbe5d85cdea498ea`；zero-side-effect evidence SHA=`e731e3cadecad217eb3411e76150b5c5cd736269ea0be5d406b003ee22e2702e`。build/publish/push/deploy均not_run，notification suppressed_not_run，production mutation=false，side_effects=[]，commit/push=0/0。正式返回 P5 Parent redecision，不宣告 global closure。

## 2026-09-11 — P5 Website targeted preflight remediation completed; requalification fail-closed on new reference boundary

- Parent-authorized exact blocker A/B remediation completed: Hermes package was copied byte-for-byte into Website task-local carrier; source/carrier SHA both=`8a4e5472daac057eb74e585fc0134c3997f0699af8206a8c8cbc843c4de5516a`, byte equality=true, no package semantic rebuild/re-serialization. Website task-local staged Chinese was replaced by corrected-child exact bytes, SHA=`e91d29548d1d9320927e4a86636eef933dbfac46802cc1ea37deee3916163ca9`; `metadata.website_source` locator unchanged.
- Full consumer preflight requalification then returned FAIL_CLOSED: current Website validator requires package references inside RonnieCross content-root, while unchanged package `prepublish.path` and `official_chinese.path` still point to Hermes. Because package semantic rewrite/rebuild is not authorized, fixed dry-run was not entered.
- actual Website operation id=`NOT_CREATED`, consumed=false; website-publication-result/v1.1 and dry-run evidence were not created. real publish/build/push/deploy=`not_run`, notification=`suppressed_not_run`, production mutation=false, production side_effects=[], commit/push=0/0.
- Formal return to `P5_HQ_SAME_ARTICLE_COMPATIBILITY_JOINT_PRODUCT_MASTER_CONTROL / ACTIVE_MASTER` for redecision on the newly exposed reference-boundary blocker; Website Owner does not declare P5 global closure.

## 2026-09-11 — P5 same-article Website non-production shadow preflight fail-closed

- P5 exact package SHA=`8a4e5472daac057eb74e585fc0134c3997f0699af8206a8c8cbc843c4de5516a` 与 corrected child SHA=`e91d29548d1d9320927e4a86636eef933dbfac46802cc1ea37deee3916163ca9` 已 fresh-read；interface/version、production_publish_authorized=false、notification_policy=suppress、scope 与 tags 均符合 Parent route，current tag policy PASS。
- WEBSITE_CONSUMER_PREFLIGHT=`FAIL_CLOSED`：current fixed dry-run surface要求 contract 位于 RonnieCross 内，exact package 位于 Hermes；机械 probe exit=2 / `contract_path`，operation directory 未创建、operation id 未消费。另 current website_source 的 staged Chinese 仍为 P4 SHA=`b4ce3d9d93f89dd341f6ab75ff2a4b13df1d74875b4495a0edba06998250316a`，未绑定 corrected child SHA。
- 按 frozen rule 未修包、未 staging mutation、未进入 fixed dry-run，因此 website-publication-result/v1.1 与 dry-run evidence 均未创建。real publish/build/push/deploy/notification/production mutation/commit/Git push 全部未运行；zero production side effects PASS。
- 正式返回 `P5_HQ_SAME_ARTICLE_COMPATIBILITY_JOINT_PRODUCT_MASTER_CONTROL / ACTIVE_MASTER` 做 redecision；Website Owner 不宣告 P5 global closure。

## 2026-09-08 — Publication Fast Lane / Construction Isolation Owner Adoption

- Website Owner 正式采用 `PUBLICATION_FAST_LANE + CONSTRUCTION_ISOLATION`：canonical business worktree 保持用于成熟文章发布；长期/并行建设承担 branch/worktree 隔离与后续 baseline requalification 成本。
- 本轮同时把 2026-09-06 已独立通过的 B-min/C-min presentation closure exact files 迁入当前 `main` worktree，保持 B-min SHA=`be9f36e48ae1c60c730a78b264acbef0247cdf6a8b274f6d6d81448798e93f6e`、C-min SHA=`f8d0132d7e97a333cfb46f5691ad054e822b34a70a6c8962d639a35a16272d6f` 不变。
- 本轮不改变 renderer/CSS/layout/已发布正文，不执行 deploy/notification；legacy 20260902 worktree 的物理 retirement 由 RonnieCross topology normalization 总控在零未分类内容后单独执行。

## 2026-09-06 — Sermon Publication Presentation Website Owner Closure

- RonnieCross `Sermon Publication Presentation Minimal Owner Closure` 已完成正式闭环；首轮独立审计曾因 B-min `F-01` false-positive 裁决 `FAIL`，随后只做该 finding 的最小定向修复，并经新的 targeted independent re-audit `PASS`。历史 FAIL chronology 保留。
- 当前正式 Website Owner closure identities 固定为：
  - B-min Gate：`scripts/validate_sermon_presentation.mjs`，SHA-256=`be9f36e48ae1c60c730a78b264acbef0247cdf6a8b274f6d6d81448798e93f6e`；
  - C-min Rendering Binding：`docs/sermon-content-rendering-binding.md`，SHA-256=`f8d0132d7e97a333cfb46f5691ad054e822b34a70a6c8962d639a35a16272d6f`。
- 当前状态：`OWNER_CLOSURE_COMPLETE / NO_FURTHER_WEBSITE_REMEDIATION_REQUIRED_NOW`。
- 为保持已接受 closure identity，本阶段不再修改上述 B-min/C-min 实体，即使文件内部保留形成 candidate 时的历史状态文字，也不得仅为更新状态标签而改变已验收 SHA。
- 当前不修改 Website renderer/CSS/layout，不新增 sermon-only TOC，不重做/扩大 B-min checks，不建立通用 Markdown/presentation framework，不扫描历史 sermon，不修改/部署《属于基督》。

## 2026-09-06 — 《属于基督》发布稿排版与中文文风整改

- 根因：首次发布漏掉 publication-presentation gate；fidelity PASS 不能替代发布排版/中文编辑验收。
- independently verified semantic baseline SHA=`c738a9705aaf6ae2da7f76b8b9344e3cc21ebd2827ae71e397d2a8d6805eef06`。
- presentation-style revision SHA=`9d92ef8ff7e8fdc0ad66372378ac1b33c939774938cec4f6e1ca83024059ffad`；95/95 semantic-loss diff gate PASS；controlled scripture text unchanged。
- Website revision commit=`6eae292deaf61956b6f43096cbd66bb6c1b60eb3` 已 push/deployed；deployment builtAt=`2026-09-06T02:31:51.856Z`。
- live presentation verify：三大点/小组分享/荣耀颂均为 H2；10 个 scripture blockquote；115 paragraphs；max paragraph=134 chars；stage-direction markers=0。
- 更新既有文章，不属于新增 post；Email workflow run `34006652657` success，未重复发送订阅邮件。
- 本地正式中文稿、Website raw/processed/post、NAS archived Chinese 已同步到 SHA `9d92ef8f...`。

## 2026-09-06 — 《属于基督》正式发布完成

- 当前状态：COMPLETE_COMMITTED_PUSHED_DEPLOYED_NOTIFIED / LIVE_VERIFY_PASS。
- production commit=`ca3d87bd6ed275151441f10e2ed8933daa7dce9f`；`main...origin/main` clean。
- Cloudflare `deployment.json` 已确认 exact commit=`ca3d87bd6ed275151441f10e2ed8933daa7dce9f`，builtAt=`2026-09-06T01:53:45.682Z`；文章 live HTTP 200。
- GitHub Actions `Email published posts` run `34005008294` success：postCount=1、recipientCount=2、successCount=2、failedCount=0、skippedSlugs=[]。
- Website publication result v1.1 已更新为 status=`deployed`、push_status=`pushed`、deployment_status=`deployed`、notification_status=`sent`。
- 讲道 NAS 三文件归档由内容侧 RonnieCross registry/task 记录为 `archived`。

## 2026-09-05 — 《耶稣为何自称人子》正式发布完成

- 当前状态：COMPLETE_COMMITTED_PUSHED_DEPLOYED_NOTIFIED / LIVE_VERIFY_PASS。
- website-publication-package/v1.2 contract plan/dry-run PASS；本篇 raw、processed、post 已生成，slug=2026-09-05-why-jesus-called-himself-son-of-man，articleId=post-3ae5349dbe24efc3。
- 发现全站 17 个既有 body drift 后，独立机械追溯确认 17/17 的正式 post 最后正文修改均来自 H8 commit 15a99304d878608213c88dfd00783dba169c0a49，而 processed mirror 未同步；本轮只将 H8 已批准 post 正文机械同步到对应 processed mirror，不改正式 post。修复后 mirror 588/588 PASS。
- 三个已授权 commits 已 normal non-force fast-forward push 到 origin/main；fresh readback 确认 remote main exact SHA=f553ec4fb75478622f971a07ac9e390e08bad20b，本地与 origin/main=0/0。
- Cloudflare /deployment.json 已确认 commit=f553ec4fb75478622f971a07ac9e390e08bad20b，builtAt=2026-09-05T06:39:16.146Z。线上文章 HTTP 200；标题、canonical、正文指纹“枯骨复活与五旬节”及“人子来，为要寻找拯救失丧的人”均 PASS。
- GitHub Actions Email published posts run 33950361513 成功：postCount=1、recipientCount=2、successCount=2、failedCount=0、skippedSlugs=[]。
- 最终本地验证：articleId 294/294 PASS；mirror 588/588 PASS；Knowledge 294 篇 0 errors / 0 warnings；Astro build 336 pages PASS；git diff --check PASS。

最后更新：2026-09-05 +09:00

## 当前状态

- 2026-08-30 `website-publication-package/v1.2` 已进入 lifecycle/default-write adoption write-set successor candidate：当前 candidate truth=`contract_stable / default write`，validator/controlled consumer 按现有 version-bound 实现消费 v1.1/v1.2；v1.1 保留为 `contract_stable / non_default / compatibility-preserved`，并继续拒绝 max-audit literal。网站未复制或解释讲道 max-audit 业务语义；publish 仍需既有显式授权。该状态待独立 lifecycle adoption audit。
- 项目：使用 Astro 构建的中文文章网站，部署目标为 Cloudflare Pages。
- 当前分支：`main`。
- 当前任务入口：`docs/tasks/current.md`。
- 当前有效业务/生产事实：《希伯来书 11:23-29｜摩西的信心之旅》已完成网站 commit/push、Cloudflare 部署与自动邮件通知；正式 `website-publication-result/v1.1` 记录 commit=`a72f499f67be090dc407f0185b8f9946bee80ea4`、`push_status=pushed`、`deployment_status=deployed`、`notification_status=sent`。该文章不再存在待执行的 commit/push/deploy/notify 动作。
- current-over-history precedence：正常 cold-start 以本文件顶部 current truth、`docs/tasks/current.md` 顶部 current-effective 区及 fresh formal task/evidence 为准；下方历史 chronology 中旧 `ACTIVE/PENDING` 只代表原执行 epoch，不得据此恢复已完成的生产动作。若没有新的正式网站业务任务，不为了填充 current 状态伪造 ACTIVE production task。

## 统一 Tag Pipeline 建设（2026-08-02）

- 已建立 `assets/admin/tag-rules.json` 单一权威规则源、Python/浏览器双运行时，并接入分享、讲道、Custom Admin 和备用 Decap Admin 的新写入边界。
- 讲道导入不再默认生成 `讲道`、`教会讲道` 或讲员姓名；规则不足时 fail closed 并要求人工 `--tags`。
- `website-publication-package/v1.1` 未升级，兼容可选 `metadata.tags` 保持不变；历史 content schema 和历史文章未修改。
- 验证：Python 21 tests PASS；浏览器 fixture 17/17；Admin Save Flow 0 errors；Knowledge Layer 286 篇、0 errors、0 warnings；整站 Astro build PASS；`git diff --check` PASS。
- 未执行真实文章发布、GitHub Admin 保存、部署、通知或 NAS。用户后续明确批准 Git 操作后，实现提交 `d47bf6e` 已推送到 `origin/main`。
- 权威任务包：`tasks/current/content-workflow-tag-pipeline-construction/`。建设阶段曾进入 `CONSTRUCTION_COMPLETE_PENDING_INDEPENDENT_REVIEW`；后续独立复审与 P1 修复状态见下节。

### 独立复审 P1 定向修复

- 独立安全与合同复审正式裁决 `FAIL`：人工标签 alias map 遗漏 `books[*].aliases`，Python/Browser 会一致地把 `1 John` 等别名原样写入。
- 已最小修复两端 alias map；`1 John`、`John`、`约一`、`Genesis` 均进入标准书卷规范化，且与 scripture 自动书卷二次去重。
- 原失败探针现返回 `['信心', '约翰一书', '恩典']`。
- 回归：Python 21 tests、Browser 21/21、Admin 0 errors、Knowledge 286 篇 0/0、Astro build 全部 PASS。
- 修复未修改规则 JSON、历史文章、Knowledge Layer 或 publication contract；未 commit、未 push、未部署、未发布、未操作 NAS。
- 当前状态：`TARGETED_REMEDIATION_COMPLETE_PENDING_NEW_INDEPENDENT_REVIEW`。

### P1 修复后复审与第二次定向修复

- 修复后独立复审再次裁决 `FAIL`：alias map 算法已正确，但权威字典缺少 `First John`。
- 已在单一 JSON 权威源中为所有编号书卷补齐 First/Second/Third 英文序数全称，不在 Python/Browser 写特例。
- 新增 6 个跨运行时 fixture；已确认 First/Second/Third John 和 First Peter 规范化，且中英 scripture/人工别名交叉去重后保留 scripture evidence。
- 定向回归：Python 21 tests PASS，Browser fixtures 27/27 PASS。完整验证记录见任务 `verification.md`。
- 第二次修复后独立复审报告正式裁决 `PASS`，P0/P1/P2 均无，独立确认 17/17 编号书卷矩阵与全部回归通过。
- 剩余风险仅为未来可将 17 卷矩阵全部固化为持久 fixture；不影响本次 `PASS`。
- 关闭前远程同步检查为 `0 0`；闭环主提交 `2fab73d fix: close tag pipeline alias remediation` 已成功推送到 `origin/main`。
- 当前状态：`COMPLETE_INDEPENDENT_REVIEW_PASS_COMMITTED_PUSHED`。

## Search Console canonical alternate 修复（2026-08-01）

- `www` 域名与旧 `/posts/?category=...&focus=...` 的既有 301 逻辑保持不变。
- 已删除的《马太福音 21:19｜为什么耶稣要咒诅无花果树？》详情 URL 及其旧 `focus` URL 改为 HTTP 410，并输出 `X-Robots-Tag: noindex, follow`。
- 新增自定义 `404.astro`；Astro 本地预览已确认未知路径返回 HTTP 404，带 `noindex,follow`且无 canonical。
- robots.txt 已取消 `/posts/?*` 抓取屏蔽，使 Googlebot 可读取旧参数 URL 的 301/410 响应；`/admin/`、`/api/`和 `/search/?*` 仍保持屏蔽。
- 验证：`node scripts/test-search-console-middleware.mjs` 通过；`node --check functions/_middleware.js` 通过；`npm run build -- --force` 通过，327 pages built；Search Console 列出的 34 个 `focus` slug 中 33 个均存在对应生成文章，唯一缺失项为预期返回 410 的已删除无花果树文章；`git diff --check` 通过。
- 实现提交 `15b3dc957f21fb8e7bc692fc0d747fefe6e53e46` 已 push 到 `origin/main` 并由 Cloudflare Pages 自动部署；`/deployment.json` 已确认线上版本与该提交一致。
- 线上验收通过：首页与 RSS 返回 200；`www/about/` 返回 301 到正式域名；普通 `focus` URL 返回 301 到正式文章；已删除文章详情与 `focus` URL 返回 410；未知路径返回 404、`noindex,follow` 且无 canonical；robots.txt 和 sitemap 符合新规则。
- 本轮未直接操作 Google Search Console；后续按任务交接中的步骤重新提交 sitemap 并验证修复。
- 长期规则和 Search Console 操作清单已收敛到 `SEO.md`；部署后 HTTP 验收要求已同步到 `DEPLOY.md`；阶段背景与生产证据保留在 `docs/tasks/search-console-canonical-indexing-phase2.md`。

## Search Console robots.txt 屏蔽修复（2026-08-01）

- 对 Search Console 列出的 27 个 URL 完成分类：23 个 `focus` URL、2 个纯 `category` URL、1 个搜索模板 URL 和 1 个订阅 API URL。
- 23 个 `focus` 中 22 个存在正式文章并按既有规则 301；`2026-06-12-test` 是已于 2026-06-13 删除的测试文章，现登记为 410。
- 两个纯 `category` URL 已在上一轮解除 robots 屏蔽，分别 301 到稳定分类页。
- 移除 robots.txt 中 `/search/?*` 屏蔽，使 Googlebot 可读取页面既有 `noindex,follow`；同时从 `WebSite` JSON-LD 移除已停用的 `SearchAction` / `{search_term_string}`。
- `/api/subscribe` 继续受 `/api/` robots 规则保护，这是预期行为；该接口已输出 `X-Robots-Tag: noindex, nofollow`，不属于可索引网页。
- 本地验证：middleware 测试、语法检查、Knowledge Layer 285 篇 0 错误/0 警告、强制构建 327 pages 和 `git diff --check` 全部通过。
- 实现提交 `7b78d7e04a0e85f25cb60fc6ad07be5ed8e036be` 已 push 到 `origin/main` 并由 Cloudflare Pages 自动部署；`/deployment.json` 确认 `builtAt=2026-08-01T14:01:02.084Z` 且线上 commit 与实现提交一致。
- 直接逐 URL 线上抽查因本地外部访问审批器误拒绝而未完成；已部署的精确提交与本地完整构建/生成物验收一致，后续由 Search Console 实际网址测试和验证流程补齐 Googlebot 视角证据。

## 当前事实源

接手项目时按以下顺序读取：

1. `README.md`
2. `AGENTS.md`
3. `STATUS.md`
4. `docs/tasks/current.md`
5. 与具体任务相关的 workflow、decision 或专项任务文档

`docs/tasks/archive/` 保存历史任务；`.ai-bridge/` 不得保存唯一长期事实。

## 当前发布与接口边界

- 正式内容位于 `src/content/posts/`，网站 raw 与 processed 镜像分别位于 `data/raw/` 和 `data/processed/`。
- 网站当前默认消费 `website-publication-package/v1.3` + `content-presentation/v1`，并继续保留 v1.0/v1.1/v1.2 历史/在途兼容；`website-publication-result/v1.1` 继续负责结果记录。
- v1.3 当前状态=`contract_stable / default write`；v1.0/v1.1/v1.2 保持历史/明确识别的在途兼容。接口状态不等于自动发布；任何真实文章仍须 exact publication object 的 Owner 授权并通过完整发布 Gate。
- 网站写入、构建、push、Cloudflare 部署和邮件发送必须按任务授权和发布流程执行。
- 已发布讲道正文修正不得改变 slug、articleId、日期、作者、分类、经文等锁定身份字段，除非任务明确授权。

## 最近已验证基线

最近一次完整生产验收为 2026-07-22 的 Psalm 7 分享文章：

- `npm run check:knowledge`：282 篇，0 错误，0 警告；
- Python 发布契约测试：12 tests OK；
- `npm run build -- --force`：323 pages built；
- 网站 `main` 已推送到 `e09641e79d885db971e5f569c3f2eacf43eea5d7`；
- Cloudflare deployment commit 与网站 HEAD 一致；
- 首次邮件 workflow `29927545169` 为 1 篇、3 名收件人、3 次成功、0 次失败；
- 幂等 workflow `29928285307` 为 0 篇、0 收件人，并安全 skip 已发布 slug。

该批次已通过 V2 production acceptance，正式证据位于 `workspace-control/acceptance-runs/20260722-v2-production-acceptance-thessalonica-01/`。

## 当前阻断与待办

- 当前无阻断项。
- 最近一次发布为《我们真能遵行基督的命令吗？》：网站提交 `78f569bce58e9d44efb7a6be47237c6a1f7287f8` 已 push，Cloudflare `/deployment.json` 已部署到该提交，线上正文指纹通过；GitHub Actions run `29986161978` 邮件发送成功，1 篇文章、3 名收件人、3 次成功、0 失败。
- 后续真实修改前仍应先同步 `origin/main`，确认 Admin 或其他入口没有产生远端新内容。

## 历史说明

2026-07-13 以前及其后累积在旧 `STATUS.md` 中的阶段过程、邮件 MVP、访问量修复、source 路径审计和迁移记录，应完整归档为历史状态快照，不再保留在当前 STATUS 中。正式归档后，当前状态只由本文件替换后的 `STATUS.md` 表达。

## RonnieAutomation治理接入边界（2026-07-28）

RonnieAutomation已登记为外部编排参与者，不是网站Owner。网站正式文章、raw/processed/posts、Git、build、Cloudflare和邮件事实仍由本项目拥有。

两个automation-business-operation/v1接口当前仅为`draft`，受控业务代理和网站自动化调用均未实现。未来写入仍必须通过网站正式发布契约、显式授权和本项目Gate；RonnieAutomation不得直接写网站仓库或自我声明发布成功。


## 2026-10-08 — Article read-aloud runtime workspace relocation

Status: `PASS_READ_ALOUD_RUNTIME_WORKSPACE_RELOCATION / PILOT_ARTIFACTS_IN_WORKTREE`.

- Runtime moved from `/Users/ronnie/Library/Application Support/RonnieCross/read-aloud` to `/Volumes/DevSSD/RonnieWork/RonnieCross/runtime/read-aloud` after exact manifest verification; old Library runtime removed.
- Pilot remains `TERMINAL_PASS`; verified artifact cache and claim/job state preserved; no execution owner.
- Existing WAV/64k/96k listening files were not regenerated and now live under the active worktree `artifacts/read-aloud/pilot/post-32d30724d859c99c/` with unchanged SHA-256.
- Regression: S4 54/54, S5 5/5, full Website Python 120/120, py_compile and git diff-check PASS.
- No TTS generation, R2/NAS/deploy, commit or push in this relocation.
- Next step is manual listening, then player/publication decision.


## 2026-10-09 — Article Read-Aloud Pilot production launch

- Status: `PASS_ARTICLE_READ_ALOUD_PILOT_PRODUCTION_LAUNCH / LIVE_PLAYER_AND_R2_AUDIO_VERIFIED`.
- Feature commit `415f94f2483f206cc6c4ee710f926c18e279d2bc` was normally pushed to the construction branch and fast-forwarded to `main`; no force push.
- R2 delivery is live at `https://audio.ronniecross.com/audio/articles/post-32d30724d859c99c/article.mp3`; remote bytes/SHA and Range behavior were verified.
- Pilot article now renders the native Website audio player against the production R2 URL.
- Deployment chronology is preserved: initial Git-triggered Pages deployments returned `Deployment Not Found` and production remained on `029419a`; the first manual fallback was blocked before upload because local `deployment.json` identified itself as `local`; rebuilding with the official `CF_PAGES_COMMIT_SHA=415f94f...` identity and one bounded Wrangler Pages production deploy succeeded.
- Production `/deployment.json` now reports exact commit `415f94f2483f206cc6c4ee710f926c18e279d2bc`; live article title/scripture/player/R2 pointer and live audio HTTP 206 Range were verified.
- Final local verification: read-aloud player 4/4, full Website Python 124/124, Astro 345 pages.
- Known accepted Pilot limitation: `著名` pronunciation remains incorrect; no further Pilot TTS remediation is planned.
- PROJECT_OWNER completed live manual verification and returned `PASS`; final acceptance is `PASS_ARTICLE_READ_ALOUD_PILOT_FINAL_ACCEPTANCE / PRODUCTION_HUMAN_VERIFIED`.


## 2026-10-09 — Article read-aloud targeted pronunciation production replacement

- PROJECT_OWNER approved one audio-only fidelity exception: source text remains `著名教师`, while the audio is allowed to say `著名的教师`.
- Integrated listening of the rebuilt full 64K MP3 passed.
- The existing R2 object was overwritten in place at the same production URL; final remote SHA is `d5f465053f9a217a35a917c8a616d460a315883fc2774abb311fa27c8f4f466b`, bytes=7337901.
- Public readback verified `audio/mpeg`, HTTP 206 Range, exact total bytes, and the live article still points to the unchanged URL.
- No Website URL change or redeploy was required.
- Final verdict: `PASS_TARGETED_CHUNK57_PRODUCTION_REPLACEMENT / INTEGRATED_LISTENING_AND_REMOTE_VERIFY_PASS`.


## 2026-10-09 — Task orchestration fragmentation remediation

- During the Article Read-Aloud exactly-one-article Pilot, task fragmentation and repeated handoff/audit slicing materially lengthened the construction cycle.
- PROJECT_OWNER explicitly directed that work inside the same Owner / authority / bounded write-set should normally stay with one Executor through implementation, verification, local remediation, regression, and evidence closure until a real authority breakpoint.
- The corresponding governance changes in `AGENTS.md` and `docs/task-handoff-protocol.md` are now formally adopted.
- This does not weaken authorization boundaries, independent Auditor/Reviewer separation, scope/Owner/write-set gates, or production side-effect controls.
- Verdict: `PASS_USER_DIRECTED_TASK_ORCHESTRATION_GOVERNANCE_ADOPTION / READY_FOR_GIT_CLOSURE`.


## 2026-10-09 — Article Read-Aloud Phase 1D media lifecycle closure

- Verdict: `PASS_PHASE1D_MEDIA_LIFECYCLE_PILOT / NAS_R2_MANIFEST_PATHS_FROZEN`.
- Final accepted WAV is archived at `/Volumes/home/RonnieArchive/ReadAloud/articles/2026-10-06_基督徒不应该做计划吗_post-32d30724d859c99c/master/2026-10-06_基督徒不应该做计划吗_master.wav`; NAS readback SHA/bytes exactly match the accepted local WAV.
- `metadata/audio-manifest.json` was created under the same human-readable article archive using schema `ronniecross-readaloud-audio-manifest/v1`.
- Final R2 MP3 delivery was fresh-read back and matched the accepted production SHA/bytes.
- Frozen media lifecycle: `/Volumes/home/RonnieArchive` = long-term WAV archival master + manifest; R2 = MP3 Website delivery; Git = code/article pointer/governance evidence. The initial `/Volumes/share/网站有声阅读` Pilot-only copy was rejected by PROJECT_OWNER and removed only after the new archive copy passed exact verification.
- Phase 1D is complete. Phase 2 remaining scope is 2–3 total real Pilot articles plus planned multi-device/browser validation; no automation/platform expansion yet.

## 2026-10-10 — Article Read-Aloud durable workflow controller foundation

- PROJECT_OWNER directed the project to decouple long TTS execution from CodexPro command/session lifetime and to make the final workflow operable by Hermes local model without relying on chat memory.
- Architecture correction: durable workflow control is now Phase 2/3 reliability foundation; Phase 4 remains reserved for business automation such as auto-trigger, batch/backfill, and unattended production publication.
- Future thin trigger cadence is frozen at once every 5 minutes.
- Implemented `scripts/read_aloud_workflow.py` with `start/status/tick/tick-all`; durable workflow state lives under `/Volumes/DevSSD/RonnieWork/RonnieCross/runtime/read-aloud/workflows` outside Git worktrees.
- workflow tests current 8/8 PASS (earlier controller slices passed 6/6 then 7/7); existing S4/S5/player regression 63/63 PASS; py_compile PASS.
- Pilot 2 independently proved long-run execution: detached S4 worker completed and exited naturally, S4 job reached `TERMINAL_PASS`, provider returned READY, execution owner absent.
- Real controller verification reused the exact existing Pilot 2 identity and caused no second generation. One tick consumed the terminal S4 job, re-read the cached WAV, and verified SHA=`551db6adb34d478dd40d13cdd34fe826121d42523121a63a8f5c059b6b2a2ca6`, bytes=58168400.
- Same-scope continuation then mechanically ran WAV technical QC/full decode, encoded the frozen 64 kbps MP3, full-decoded it, and persisted delivery metadata. Pilot 2 MP3 SHA=`386ebaba9d467e3c9c15a7ce361e394a79809b96f3fcb67940c94cc02e22ff3c`, bytes=4848045, duration=605.92s.
- PROJECT_OWNER explicitly granted a provisional PASS without full listening for this Pilot so the project can validate the later repair path; this is recorded as `PROVISIONAL_PROJECT_OWNER_PASS_NO_FULL_LISTENING`, not as completed full-listening acceptance.
- No scheduler/daemon was installed; no commit/push/deploy occurred in this foundation slice.

## 2026-10-10 — Read-aloud local asset cleanup gate + repair support

- PROJECT_OWNER approved deletion of DevSSD WAV/MP3 after complete publication/archive closure, while preserving easy later targeted pronunciation repair.
- Worktree audio is now formally temporary human-review/repair material; NAS is authoritative WAV master and R2 is authoritative Website MP3 delivery.
- Controller now computes a mechanical cleanup gate. Required checks: human listening PASS, NAS verified, R2 verified, Website live verified, repair-support complete, and zero open repairs. Only then is status `CLEANUP_ELIGIBLE`.
- Controller tests are now 8/8 PASS; existing S4/S5/player regression remains 63/63 PASS.
- Pilot 2 repair-support v1 was attached successfully: 75 acoustic chunks, total frames=14542080, sample_rate=24000, support SHA=`07ffa4ebd0b0fd67546e8a17c0ee0fa92ef756e5de7d7fac3ad59fb055640650`.
- Pilot 2 NAS archive + repair-support, R2 full SHA/Range 206/Content-Type, Website binding, 132/132 tests, 345-page build, Git push, exact-commit manual Pages fallback deploy and live verification all PASS. Cleanup gate then reached `CLEANUP_ELIGIBLE`, and the Pilot 2 worktree/runtime WAV/MP3 copies were removed from DevSSD.
- Exact text↔chunk alignment is explicitly `NOT_AVAILABLE` under the current VOICE_AI public contract. The saved map is acoustic frame/time mapping only and must not be represented as text alignment.

- Production feature commit=`a04afe1bd2b9491ae8972e2c77d8dc2c8f0ed588`; Git-triggered Pages did not advance during bounded polling, so the already-authorized manual Pages fallback was used with exact `CF_PAGES_COMMIT_SHA`; production `/deployment.json` then matched the commit and the live article/player/audio URL passed.
- Cleanup execution chronology preserved: the first cleanup command stopped before deletion because an operator-typed NAS path omitted `ea` in the articleId directory. The exact path was corrected; SHA/scope guards re-passed; only then were local media copies deleted.
- Post-cleanup repair restore drill PASS: authoritative NAS WAV restored with exact SHA, archived acoustic `chunk_index=10` localized/extracted at 7.680s and decoded successfully, then temporary drill media was removed. This validates restore/localization readiness but does not claim a real TTS fragment/splice without a known audible defect.
- Pilot 2 durable workflow current state=`COMPLETE`; real-device iPhone/Safari/Chrome acceptance remains pending and is not inferred from machine/live HTTP checks.

## 2026-10-10 — Read-aloud 5-minute thin trigger activation

- Canonical Website main was fast-forwarded cleanly to current origin/main before activation.
- User LaunchAgent `com.ronniecross.read-aloud.tick` is installed with `StartInterval=300` and RunAtLoad, invoking canonical `read_aloud_workflow.py tick-all` as a short-lived process.
- Activation FAIL/PASS chronology is preserved: initial direct-Python/external WorkingDirectory/log-path form registered but exited `EX_CONFIG(78)` without workflow mutation; minimal shell-wrapper + user-Library log-path remediation then passed.
- Current launchd readback: `run interval=300 seconds`; controlled kickstart `last exit code=0`; stdout=`[]`; stderr empty. `[]` is correct because Pilot 2 workflow is COMPLETE.
- This completes the host-side periodic trigger needed for CodexPro/Hermes session-independent continuation. The trigger has no business logic and does not weaken human/operator gates.

## 2026-10-10 — Read-aloud first-stage formal closure

- PROJECT_OWNER authorized formal closure after the independent audit concluded the project is currently goal-aligned and not materially overbuilt.
- Formal verdict: `PASS_FIRST_STAGE_GOAL_ACHIEVED / STOP_ENGINEERING_EXPANSION / SHIFT_TO_REAL_USAGE`.
- First-stage engineering construction is closed. Current controller, 5-minute thin trigger, NAS WAV archive, R2 MP3 delivery, Website binding, cleanup gate and repair-restore path are sufficient for current goals.
- Operating mode changes to `REAL_USAGE / MAINTENANCE / ISSUE_DRIVEN_REPAIR`.
- Pilot 2 remains `PROVISIONAL_PROJECT_OWNER_PASS_NO_FULL_LISTENING`; this closure does not upgrade it to completed full-listening acceptance.
- Real iPhone/Safari/Chrome playback/seek/long-play acceptance remains pending but non-blocking.
- A real targeted fragment regeneration/splice will be performed only if a future actual pronunciation defect is discovered.
- Engineering expansion is paused: no new task-management platform, scheduler/monitor/watchdog layer, general Agent orchestration, Hermes-specific second Website runtime, generalized audio-editing system, historical batch backfill or unattended publication without a new explicit business need.

## 2026-10-10 — Read-aloud real-device acceptance closure

- PROJECT_OWNER explicitly confirmed the full minimal device acceptance matrix passed.
- Formal verdict: `PASS_REAL_DEVICE_ACCEPTANCE`.
- iPhone Safari, macOS Safari and Chrome playback/pause/seek/continuous-play checks all passed; no media/CORS/Range compatibility defect was reported.
- This closes the previously non-blocking real-device acceptance item without requiring any business-code change.
- Pilot 2 full-text/full-audio listening remains separately provisional as `PROVISIONAL_PROJECT_OWNER_PASS_NO_FULL_LISTENING`; device compatibility PASS does not rewrite that quality chronology.
- Current operating mode remains `REAL_USAGE / MAINTENANCE / ISSUE_DRIVEN_REPAIR`; no renewed engineering expansion is justified.
