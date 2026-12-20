# 内容整理发布防错清单

本文件记录 2026-06-21 Patrick 讲道发布过程中暴露的问题、原因和固定整改。以后处理“分享”或“讲道”时，必须把这里当作完成前检查的一部分，避免重复消耗额度在同类错误上。

## Share / Sermon 共用发布防错 Gate

- 不得把旧 Share direct importer 或 legacy `publish share|sermon` 当作新统一发布链的绕行入口；新内容统一走 v1.3 package-bound `publish-contract`。正式写入要求 exact publication object 的 Owner 授权、`--allow-write` 和全部独立 Gate。
- Share 不能被误套 sermon-only 三点大纲、Full Sermon Mode 或讲员结尾规则；Sermon 不得因 Share profile 而降低现有结构 Gate。
- Share 必须 `archive_status=not_applicable`，不访问 NAS archive；Sermon 仍需受保护 append-only archive。
- legacy Ronnie fallback 不得覆盖 v1.3 package-bound author；显式 source/Owner identity 优先于 Ronnie/Patrick fallback。
- 翻译发生时必须使用通用 fidelity loop；TTS 正文经文格式在 candidate freeze 前完成，非连续/歧义引用 fail-closed。

## 1. PDF 提取可能丢句或错序

问题：双语 PDF 的普通 `page.extract_text()` 会把英文、日文列混在一起；按 CJK 字符截断时，还会把英文段落中的日文引用误判为日文正文，导致英文源稿页尾丢句。

原因：PDF 是视觉排版，不是线性文本。双栏、双语、页眉页码和引用短语会破坏普通文本抽取顺序。

整改：

- 不要直接把 `*.extracted.txt` 当作翻译底稿或发布源。
- 先抽取并人工检查源语言底稿，确认每页开头、页尾、经文引用和例子都完整。
- 双语 PDF 优先确认翻译源语言；若用户没有指定，先明确说明本次依据哪一种语言。
- 对双栏 PDF，必要时按坐标抽取源语言区域；但抽取结果必须再人工通读，不能只看字符数。
- 最终中文 TXT 必须来自校订后的源语言底稿，不来自机器提取的混排文本。

## 2. 翻译不能变成摘要或主题整理

问题：讲道翻译如果只提炼主题，会遗漏原文论证、例子、过渡和重复强调。

原因：整理文章的习惯容易覆盖翻译任务；但讲道发布需要保留原文信息负载。

整改：

- sermon fidelity 的业务真值不再由本网站文档定义。Full Sermon Mode、E1、经文/ending fidelity、审核/修复轮次、Attempt 3 final repair 与 max-audit release semantics 一律引用 `../../讲道整理/docs/end-to-end-content-publishing-workflow.md §4.4.1/§4.4.2/§4.4.3`、`../../讲道整理/docs/translation-fidelity-quality-control.md`、`../../讲道整理/docs/sermon-independent-audit-orchestration.md`。
- 当前新讲道生产路径接受 `website-publication-package/v1.3` + `content-presentation/v1`，绑定讲道 Owner 已成立的正式稿 identity/SHA、publication-facing fidelity status/evidence、presentation artifact 与发布元数据；v1.1/v1.2 仅用于历史或明确识别的在途兼容。不得用网站 build、mirror、SHA 或 JSON 检查替代 fidelity approval。
- 网站继续负责自身的 Markdown/rendering 可读性、正文经文 TTS-friendly display normalization、frontmatter/SEO/scripture metadata 机器格式、import fail-closed、raw/processed/posts 一致性以及后续 build/deploy/SEO/Git/notification Gate。
- 如果 package、identity/SHA、metadata 或网站显示/导入 Gate 不满足要求，网站应 fail-closed；但不得因此自行发明或重判 sermon fidelity verdict。

## 3. 跨项目文档同步防漏规则

问题：只在讲道整理项目或只在个人网页项目更新流程规则，会导致新对话或切换账号后读取到不一致的规则。

整改：

- 讲道 Owner 的 fidelity 规则变化时，不再要求两个项目同步复制相同业务规则正文。网站侧只检查 sermon canonical reference、当前生产 `website-publication-package/v1.3` / `content-presentation/v1` 与 v1.0/v1.1/v1.2 历史兼容 consumer/contract compatibility。
- 只有网站自己的消费、display/metadata、import、raw/processed/posts、build、Git、deploy、SEO、notification Gate 受影响时，才更新对应网站文档或实现；讲道 fidelity truth 始终回到讲道 Owner canonical authority fresh-read。
- 新开对话或切换新账号处理讲道发布时，网站应先读本项目 `AGENTS.md`、`CONTENT_WORKFLOW.md` 与相关发布文档，并按其中 canonical reference fresh-read 讲道 Owner authority；不得把网站旧规则副本当作 sermon truth。

## 4. 摘要 description 容易截断

问题：导入脚本默认从正文开头截取摘要，页面上会出现半句话，尤其是讲道文章开头通常先重复标题和问安。

原因：自动截取固定长度不知道句子边界，也不一定能抓住文章核心。

整改：

- 发布前必须人工检查 frontmatter 的 `description`。
- `description` 用 1 句完整中文概括文章核心，不能停在半句话。
- 讲道文章建议包含讲员、经文和主题，例如：`Patrick 分享罗马书 15:1-13，说明……`。
- 不接受以正文前 80 字作为重要文章的最终摘要。

## 5. 经文字段、标题和 slug 需要人工校正

问题：自动导入可能把 `罗马书 15:1-13` 识别成 `罗马书 15`，中文文件名生成的 URL 也可能不清晰或丢标点。

原因：导入脚本的中文经文解析和 slugify 对冒号、竖线、中文标题不稳定。

整改：

- 发布前必须检查 `title`、`scripture`、`date`、`category`、`tags`、`author`、`source`。
- `scripture` 必须保留完整章/节范围，例如 `罗马书 15:1-13`。
- 正式文章文件名优先使用稳定英文 slug，例如 `2026-06-21-romans-15-1-13-gospel-harmony.md`。
- 重命名文章文件后，必须同步 processed 版本和目录报告。
- 重命名后重新计算或确认 `articleId`，避免空值或与旧 slug 不一致。

## 6. 导入脚本可能重写旧文章

问题：运行 `python scripts/content_workflow.py publish sermon` 时，会重新生成同类所有讲道文章，可能覆盖用户手动修订过的旧文章。

原因：当前导入器是批量导入，不是只导入本次新增文件。

整改：

- 每次 publish 后立即运行 `git status --short` 和 `git diff --stat`。
- 如果出现非本次文章的 Markdown 改动，必须先检查原因。
- 对无关旧文章覆盖，恢复到任务开始前状态；不要把无关旧文覆盖混进提交。
- 提交前确认只包含本次目标类别和目标文章的变更。

## 7. Astro 内容缓存会导致新文章不出现或 Duplicate id

问题：新文章源文件存在，但 `dist/posts` 没生成；或重命名后出现 Duplicate id 警告。

原因：`.astro` 是本地内容缓存，删除或重命名文章后可能残留旧内容索引。

整改：

- 新文章未出现在构建产物、搜索索引或 sitemap 时，先清理 `.astro` 后重建。
- 如果只清 `.astro/data-store.json` 无效，清整个 `.astro` 目录后重建。
- `.astro` 是本地构建缓存，不是源内容；清理它不等于删除文章。
- 最终构建必须无新增 Duplicate id 警告。

## 8. 线上验证属于“下一次发布前置核验”

问题：部署平台和邮件通知存在异步延迟；如果本轮发布会话持续等待 Cloudflare、公开页面和通知终态，会把异步结果等待错误地变成 Publication Fast Lane 的尾部阻塞。

整改：

- 本轮完成 commit/push、deployment/notification trigger、NAS 归档与发布记录回写后，记录 `PUBLISHED_PENDING_NEXT_PREFLIGHT_VERIFY` 并结束，不等待本次线上终态。
- 下一次发布开始前，先核验上一次发布；线上验证使用正式域名 `https://ronniecross.com/`。
- 核验至少包括：production deployment commit、canonical URL HTTP 状态、标题、分类、经文、讲员/作者、正文代表句、RSS/Sitemap、notification result。
- HTTP 200 不是充分条件；页面必须匹配上一轮 frozen publication identity。
- 如果上一轮正式域名尚未更新、deployment/notification 仍 pending 或结果 FAIL，本轮新发布不得开始，必须先闭合上一轮。

## 9. 提交和交接必须分清“本轮发布完成”与“下轮前置核验”

问题：如果把本轮线上终态写成 closure 前置条件，就会产生无必要等待，并容易再生成一个只为记录验证结果的 docs-only closure publish。

整改：

- 本轮内容 commit/push、deployment/notification trigger、NAS 归档和状态回写完成后，即可用 `PUBLISHED_PENDING_NEXT_PREFLIGHT_VERIFY` 收口。
- `STATUS.md` / `docs/tasks/current.md` 在本轮记录 publication commit、trigger 状态、归档状态和“待下次 preflight 核验”；不需要等待本轮线上终态再做第二个 closure commit。
- 下一次发布开始前核验上一轮，并把核验结果作为当前新任务的 preflight evidence；PASS 后继续新发布。
- 最终回复必须明确区分：本轮已完成的发布动作，与留给下一次 preflight 的异步结果核验。

## 10. 正文段落空行不能被压扁

问题：Admin 编辑区能看到换行，但公开文章页没有分段，正文像一整段连续文字。

原因：Markdown/Astro 需要段落之间有空行；只有单换行时，前台渲染会把多行合并到同一个 `<p>` 中。Admin 文本编辑器显示换行，不等于公开页面会分段。

整改：

- **禁止把 fidelity record boundary 当作 presentation boundary。** Frozen Chinese TXT 的逐行记录主要服务 source/candidate 对齐与 fidelity denominator；它不能直接作为 Website Markdown paragraph contract。
- Fidelity release 后必须先生成独立 body-only presentation artifact，并用 `sermon-presentation/v1` identity Gate 证明：去除白名单 Markdown 结构标记后，frozen candidate 的 record 文字与顺序 exact preserved。
- Canonical sermon importer 不再把 plain TXT 连续普通行通过 `" ".join(...)` 猜成一个 paragraph；新 sermon dry-run/publish 缺 `--presentation-file` 时必须 `PRESENTATION_ARTIFACT_REQUIRED`。
- Website `sermon-publication-presentation-structure/v2` 必须在 publish 前 PASS：长篇正文若渲染成单一 `<p>`，命中 `paragraph_collapse_guard`；多千字符正文块数量异常低，命中 `rendered_block_density`；source H2/H3 未完整渲染，命中 `heading_render_integrity`。
- 唯一结构准入 terminal 是 `SERMON_PRESENTATION_STRUCTURE_PASS` 且 `completion_ceiling=publication_structure_ready`。旧 `MECHANICAL_PRESENTATION_PASS` 只能表示 legacy incident checks 的兼容结果，不再支撑“完整排版已验收”的结论。
- 发布前仍应抽查最终 `src/content/posts/<文章>.md` 与 rendered metrics；人工抽查是补充，不替代上述 deterministic Gate。

## 11. 讲稿/投影片标记不得进入正文

问题：`[WD]`、`[SLIDE]`、`[slide]`、`[SLIDE - ...]`、`[TIMELINE SLIDE - ...]` 等源文件制作标记进入中文稿和网站正文。

原因：这些标记属于讲稿制作、投影片切换或内部编辑提示，不是面向读者的正文；如果流程没有清洗，就会一路进入中文原稿、processed 和 posts。

整改：

- 清理 `[WD]`、`[SLIDE]`、`[slide]`、`[SLIDE - ...]`、`[TIMELINE SLIDE - ...]`、`[MAP]`、`[PAGE ...]` 等来源标记。
- 标记独占一行时删除整行；标记后面还有正文时只删除标记，保留正文。
- 清理必须至少覆盖中文原稿合并、发布前 Markdown 生成、导出到网站三个阶段。
- 提交前搜索本次新增/修改的中文稿、processed 和 posts，确认无残留。

## 12. 讲道日期一律使用整理发布日期

问题：旧流程曾允许补录旧讲道时使用历史讲道日期、文件名日期或用户确认旧日期作为网站 `date`，这会让新整理发布的讲道沉到旧时间线里，也容易诱导脚本从内容中判断日期。

原因：对网站文章而言，讲道类内容的 `date` 现在统一表示“整理发布到网站的日期”，不是实际讲道日期。

整改：

- 讲道内容的 frontmatter `date` 必须使用本次整理发布时的日期。
- 不得从原始文件名、讲道内容、历史讲道日期、文件修改时间或用户旧日期线索推断 `date`。
- 补录旧讲道也按整理发布当天进入网站时间线。
- 非讲道文章如用户明确指定发布日期，仍按对应内容流程处理。

## 13. 讲道整理项目导入不能绕过 NAS 归档

问题：从 `讲道整理` 项目生成发布前 MD 后，若直接导出到 `src/content/posts/` 并提交发布，可能绕过个人网页项目原有的 `archive-sermon` 归档步骤。

原因：讲道整理项目负责整理和发布前 MD，个人网页项目负责正式发布和 NAS 归档。直接复制 posts 文件会让网站文章上线，但 raw/source 交接、processed 副本和 NAS 受保护归档可能没有完成。

整改：

- 从讲道整理项目导入讲道时，必须确认 raw/source 资料、processed 副本、posts 文件和发布记录一致。
- 讲道内容默认必须执行 `archive-sermon` 或等价的只新增复制归档。
- NAS 实际归档内容只包含三类：原始文件、英文原稿文件、翻译后的中文原稿文件；不归档发布前 MD、审计报告、中间目录、网站 posts、processed 副本或脚本日志。
- NAS 归档目标目录已存在时停止并报告，不得合并、覆盖、重命名或清理旧资料。
- 若因环境权限无法完成归档，必须记录 `archive_status=pending`，不得把任务写成完整完成。
- 只有用户明确要求本次不归档时，才能记录 `archive_status=skipped_by_user`。

## 14. 多入口标签规则不得漂移

问题：分享、讲道、Custom Admin 和备用 Decap Admin 曾各自处理标签；讲道导入还会写入 `讲道`、`教会讲道` 和讲员姓名。

整改：

- 所有新生成、新保存和新发布必须调用统一 Tag Pipeline；规则唯一来源为 `assets/admin/tag-rules.json`。
- Python 与浏览器运行时必须通过同一 fixture 的结果和错误码一致性测试。
- scripture 自动补书卷；标题/副标题只按确定性规则推断；CLI/Admin 人工标签必须保留但不能绕过规范化与 Gate。
- generic、歧义、非法字符、少于 2 个或多于 6 个全部 fail closed，不得静默删除、截断或 fallback。
- 讲道不再默认生成内容类型、分类或讲员标签。dry-run 若报告标签不足，必须提供精准 `--tags` 后重跑。
- 不通过收紧全局 content schema 迁移历史文章；完成检查必须确认没有批量修改 `src/content/posts/`。

## 15. 文章目录层级与锚点跳转必须适配移动端 sticky header

问题：文章目录同时包含 H2/H3 时，如果使用同一套连续编号却又只给 H3 增加额外左缩进，会出现目录条目视觉不对齐；点击目录锚点后，如果目标标题没有为顶部 sticky header 预留滚动偏移，标题和正文首行会被导航栏遮挡。

原因：目录的“编号体系”和“视觉层级”属于同一个交互合同；不能一边把 H2/H3 当作同一连续编号列表，一边再用额外 margin 制造伪嵌套。锚点滚动则必须考虑桌面/移动端 sticky header 的实际占位和安全间距，不能只使用浏览器默认滚动位置。

整改：

- 如果文章目录使用 H2/H3 共用一套连续编号，所有目录项必须统一左对齐，不得仅因 heading depth 给其中一部分条目增加额外缩进。
- 如果未来改为真正的分层目录，必须同时改成明确的层级编号/结构（例如父项 + 子项），不能保留“连续平级编号 + 视觉嵌套”的混合状态。
- 文章正文中的 H2/H3 锚点必须统一设置足以避开 sticky header 的 `scroll-margin-top` 或等价机制，并分别验证桌面与移动端。
- 修改 header 高度、移动端导航结构、文章标题样式或 TOC 组件时，必须重新验证锚点 offset；不得假设旧数值永久有效。
- 不允许通过给单篇文章增加空行、空标题、假锚点或局部 margin 来规避导航遮挡；此类问题应在全局文章渲染层修复。
- TOC/锚点属于网站全局交互行为，修复后至少抽查 1 篇同时含 H2/H3 的长文章和 1 个移动端窄屏尺寸。

## 16. 视觉编号不等于 Markdown 列表；公开小组分享标题不得残留 WAKACHIAI

问题：2026-09-13《为爱心祷告》发布后发现两类 presentation 缺口：`1）/2）/3）` 虽在源文件中视觉分行，但 Astro/Markdown 不保证把它们渲染为独立列表项；同时 `小组分享（WAKACHIAI）` 把内部/源语言辅助标签直接带到了公开页面。

原因：已有 Gate 主要识别明确的小组讨论/重点 section 和标准 Markdown list，没有覆盖正文中“我们会回答三个问题”这类未带 heading 的提纲，也没有把公开小组分享标题的中文显示规范编码成机械检查。

整改：

- 两个以上连续 `1）/2）/...` 视觉编号，或同一行出现多个此类编号，一律不得作为最终 Website Markdown；必须转换为标准 `1. / 2. / 3.` 或无序列表语法。
- `scripts/validate_sermon_presentation.mjs` 必须对上述伪列表 fail-closed，并保留对应 regression fixture。
- 公开讲道的小组分享 H2/H3 必须显示为 `小组分享`；仍含 `WAKACHIAI` 的小组分享 heading 必须 fail-closed。
- 该 normalization 只属于 Website presentation/display，不重开 sermon translation fidelity，不修改 Project Bible、经文正文或讲道 Owner 正式稿。
- 对相关事故修复，除 source 检查外还必须用实际 Astro Markdown processor 或最终构建 HTML 证明独立 `<li>` 与目标 heading 已正确渲染。

## 17. 中文并列要点结构不能只凭标题与段落总量判定（2026-10-11）

事故：Patrick《活着就是基督》开头“今天有三个要点”后，第一项被当作 H2，第二、三项只是相邻普通行；此前结构 Gate 只检查一般标题数量和段落密度，虽然结果 PASS，手机实际却将其渲染为一个巨大标题加一个混合段落。旧 PASS、后续正文修复均保留独立事实。

整改（网站 presentation Owner，不修改已经通过 E1 的中文候选）：

- 在现有 `scripts/validate_sermon_presentation.mjs` 中执行 `chinese_parallel_outline_structure`：连续的 `一、二、三、`、`（一）（二）（三）`、`第一点：第二点：第三点：` 等中文并列提纲必须都采用同级标准 Markdown 列表项，不可混合 H2、普通行；近邻文字若明确称“三个要点”，实际条目数必须一致。正常相隔正文的章节 H2 不算同一提纲。
- 在 `scripts/import_sermons.py` 的 canonical 导入入口，在**任何业务写入前**强制调用该结构 Gate；必须同时得到 `SERMON_PRESENTATION_STRUCTURE_PASS` 和 `publication_structure_ready`，否则 dry-run 与 publish 都 fail-closed。不能使用翻译审核或 build 结果替代。
- 正式发布提交前仍需执行手机浏览器窄屏视觉验收。必须实际查看 360/390px 视口的标题、提纲、并列条目、长经文和 TOC；保存可追溯的截图/DOM 几何证据并记录审阅者与检查结论。`build PASS`、正文源 Markdown 或机械 HTML `<li>` 数量均不能单独冒充人工视觉 PASS。视觉结果为 FAIL 或无证据时，不得将发布任务标记为全部视觉验收完成，也不能正常执行首次正式 Git 发布。
- 用本篇事故的 FAIL/修复 PASS 样本与《为爱心祷告》既有列表事故一起运行回归测试；新增检测不得误杀相隔正文的独立章节标题。只做 website presentation 规则，不重开翻译 E1，不批量重写现有网站文章。

## 18. 讲员提纲与舞台提示不得自动变成公开正文（2026-11-29）

事故：诗篇 77:10–15《记念神的信实（教会五周年）》的公开页面把讲员用于记忆的 1/2/3 提纲渲染成不一致的标题/列表层级，并泄漏了“投影片”“讲员提示”“照片切换”“圣餐环节”等内部舞台标记。

原因：既有 Gate 检查了 Markdown 列表与已知英文 [SLIDE] 标记，但没有覆盖中文讲员提示、中文投影片/照片标记，也没有区分“讲员记忆提纲”与“面向读者的章节标题”。

整改：
- 讲员口头提纲、记忆口诀或 1/2/3 讲台标签不自动成为公开 H2/H3 或列表。除非 Owner 明确要求公开展示，否则将其语义融入自然段落；不得为了满足机械标题数量而强制暴露讲员提纲。
- 如果原文通过 ARM 等记忆法表达多个动作，保留其命题和记忆说明，但用连贯正文表达，不把讲员提示性标签变成网页目录标题。
- [讲员提示：...]、[投影片：...]、[照片]、[洗礼照片]、[照片投影片]、[十字架投影片]、[接下来进入...] 等属于制作/舞台指令，不得进入公开正文；独占行时删除整行，内嵌时只删除标记并保留相邻正文。
- 不得一概删除所有方括号内容；必须按上下文区分经文、引用、正文说明与制作指令。
- scripts/validate_sermon_presentation.mjs 必须 fail-closed 拦截已确认的中文舞台标记，并保留回归 fixture。具体文章还需测试讲员提纲已融入正文、未以 1/2/3 标题出现。
- 已发布文章修正时，锁定原有 slug、title、date、articleId、author、category、scripture 与 source；只改必要正文及镜像，不重开翻译忠实度审核，不修改冻结候选、原始 PDF 或 NAS append-only archive。

## 19. 生产邮件/通知工作流不得被执行者擅自取消（2026-11-29）

事故：Psalm 77 文章首次推送后，Email published posts workflow run 46238688691 在等待 Cloudflare deployment 时被执行者主动取消；日志显示没有进入发送阶段。Owner 授权发布不包含取消既有邮件通知流程的权限。

整改：
- 已有生产自动化按其既定触发、依赖和条件运行；不得因等待、谨慎、效率或“先验收再通知”的个人判断而擅自取消、跳过、禁用、重跑或改变条件。
- 发布授权不等于取消通知授权；Owner 没有提及邮件，不代表允许取消邮件。
- 工作流处于 queued / waiting / in_progress 时，只能读取状态、保留 run ID 与日志、调查依赖；不得主动 cancel。
- 只有 Owner 对 exact run 和 exact action 明确授权后，才可取消或改变生产通知。
- `.github/workflows/email-published-posts.yml` 必须保留 `cancel-in-progress: false`；通知步骤前运行 `node --test scripts/tests/test_email_workflow_protection.mjs`，防止自动取消配置、触发条件或授权文档意外回退。
- 该自动化测试只能保护仓库内的工作流配置，不能阻止有 GitHub 权限的人通过 UI/API 手动取消；手动取消仍是 Owner-only 操作，执行者不得自行调用 `gh run cancel`。
- 验收必须分别记录文章上线、通知工作流状态和实际发送结果；不得把 HTTP 200 或 Cloudflare success 当成邮件发送成功。
- 异常时保留原始 FAIL/BLOCKED/CANCELLED chronology，不得以取消制造表面成功，也不得未经授权补发。

## 20. 新文章邮件通知恢复既有自动策略（2026-12-01）

网站新文章通知的既有策略为 `normal_first_publish`，不得被文章级发布包改成默认人工批准：

- 首次正式发布新文章：push 到 `main` 后自动触发 `.github/workflows/email-published-posts.yml`；工作流等待 Cloudflare `/deployment.json` 确认部署后，自动向 confirmed 订阅者发送新文章提醒。
- 修改已经发布的文章：不发送“新文章提醒”；重要修订是否另行通知，按 Owner 对 exact article / send 的明确决定处理。
- 多篇新文章同次 push 合并发送；D1 发送记录负责跳过已成功通知的文章；partial failure 按既有重试机制处理。
- `suppress` 只用于明确的特殊修订/重复发布抑制。v1.3 新 package 仅允许 `normal_first_publish` 或 `suppress`，不再接受 `manual_authorization_required`。
- Owner 授权发布 exact article 时，标准发布流程包含既有 notification trigger；不得把“没有单独提邮件”解释为取消自动通知的授权。不得擅自 cancel、skip、disable、rerun 或补发。
- 文章上线、workflow 状态、实际邮件发送结果必须分别验收；不能用部署成功代替邮件发送成功。

## 21. Publication package 通知策略必须贯穿到邮件执行器

问题：v1.3 package 的 notification_policy 需要贯穿 consumer、workflow、Sermon/Share importer 与邮件执行器。此前的测试断言未匹配 Share importer 的实际参数读取方式，导致误报字段未写入；同时需要确保 notifier 在邮件自动化前识别 suppress。

整改：

- v1.3 package 的 notification_policy 必须由 consumer 传入 content_workflow，再传入 Sermon/Share importer。
- importer 必须在最终文章 frontmatter 写入 notificationPolicy；Astro schema 只允许 normal_first_publish 或 suppress。
- notify-deployed-posts.mjs 必须在等待部署和调用邮件服务之前读取每篇文章的 notificationPolicy，排除 suppress 项；混合批次只发送允许通知的文章。
- 未提供该字段的历史文章按 normal_first_publish 兼容；未知策略或缺失 frontmatter 必须 fail closed，不得发送。
- normal_first_publish 是首次发布默认值；suppress 仅用于有明确任务理由的特殊修订或重复通知抑制，并应写入 package。
- 必须测试 package → consumer → importer → frontmatter → notifier 的完整策略传递，以及 suppress 时不调用邮件服务。

## 文章移动端视觉检查清单

文章发布、文章模板/CSS/TOC 修改或移动端导航修改后，至少执行以下人工或浏览器 smoke check。该检查不能只由 `npm run build` 代替：

- [ ] 以手机窄屏宽度打开文章，页面没有横向溢出，正文、引用、列表和长标题不会被裁切。
- [ ] 文章目录中的连续编号条目左侧对齐一致；如果存在真正的子层级，层级结构和编号表达一致，不出现“编号平级但视觉错位”。
- [ ] 点击目录中第一项、中间项和靠近文章末尾的一项，目标标题都完整停在 sticky header 下方，不被顶部导航遮挡。
- [ ] H2/H3 锚点跳转后，标题上方保留自然间距，不能只是勉强露出文字边缘。
- [ ] 正文中的 `1. / 2. / 3.`、讨论问题和其他列表项自上而下独立排列，没有因为 Markdown 规范化或 CSS 变成同一行。
- [ ] 长经文引用、TTS 友好的 `某书某章某节到某节`、中英文混排不会撑破容器或造成异常换行。
- [ ] 小组讨论、祝祷、荣耀颂、结束经文等文章末尾结构在手机端仍有清楚的标题层级和段落间距。
- [ ] 深色/浅色主题（若当前页面支持）下，目录、正文、链接和锚点目标均可读，没有因颜色或 sticky header 背景导致遮挡感。
- [ ] 若本次修改涉及 header 高度、safe-area、字体尺寸或 TOC CSS，必须重新确认移动端锚点 offset，而不是沿用旧截图结论。

## 发布前强制检查

- [ ] PDF/源资料已移动或复制到正确 raw 目录，并记录 SHA-256。
- [ ] 从讲道整理项目导入的讲道已完成 raw/source 交接，不能只复制 posts 文件。
- [ ] 讲道已完成 NAS 归档；若未完成，已记录 `archive_status=pending/skipped_by_user`。
- [ ] NAS 归档内容仅包含原始文件、英文原稿文件、翻译后的中文原稿文件，没有归档发布前 MD、审计目录、网站 posts 或 processed 副本。
- [ ] 讲道已生成完整中文 TXT，且不是 `*.extracted.txt`。
- [ ] 双语资料已说明翻译源语言。
- [ ] `description` 是完整句，不是正文截断。
- [ ] 正文段落之间保留 Markdown 空行，公开页面不会合并成一整段。
- [ ] `[WD]`、`[SLIDE]`、`[MAP]`、`[PAGE]` 等来源标记没有残留在中文稿、processed 或 posts。
- [ ] 讲道 frontmatter `date` 使用本次整理发布日期；不得使用旧讲道日期。非讲道文章如用户明确指定发布日期，按对应内容流程检查。
- [ ] `scripture` 包含完整经文范围。
- [ ] slug 稳定、可读，必要时使用英文 slug。
- [ ] `articleId` 非空，并与最终 slug 稳定对应。
- [ ] `git diff` 中没有无关旧文覆盖。
- [ ] 构建无新增 Duplicate id 警告。
- [ ] 已完成文章移动端视觉检查：TOC 对齐正确，目录锚点不会被 sticky header 遮挡，编号列表保持纵向独立排列。
- [ ] 正式域名线上 URL 通过 200 验证。
- [ ] `STATUS.md` 和 `docs/tasks/current.md` 已更新。

## 21. 2026-12-06 以赛亚书讲道发布复盘：前置预检冻结规则

本节把 2026-12-06《以赛亚书 7:10-14｜神与我们同在》发布中 Attempt 05–08 暴露的问题转化为下一篇 Share / Sermon 可复用的前置检查。历史 FAIL 必须保留；本节只记录后续预防规则，不把历史失败改写为 PASS。

### 事故—规则映射

| 历史记录 | 失败表现 | 后续固定规则 | 负责边界 |
|---|---|---|---|
| Attempt 05 | H2 标题带阿拉伯数字前缀，和网站自动编号 TOC 重复 | 若网站 TOC 自动编号，H2/H3 标题不得再带阿拉伯数字序号；保留标题语义，不以删除章节内容解决 | Website presentation validator |
| Attempt 06 | 正文首个可识别经文与 Owner 确认的主经文不一致 | 主经文只以 Owner 确认的 publication metadata / Project Bible gate 为权威；比对来源主经文、Owner 主经文、package scripture/frontmatter。正文首次出现的经文不能自动覆盖主经文；冲突即停止并回到 Owner 核实 | Sermon Owner / Project Bible；Website 只消费冻结值 |
| Attempt 07 | 主经文标签使用 compact reference，不符合公开展示文本约定 | 分开检查机器 metadata 与公开展示文本：机器字段可按 schema 使用规范化值；正文展示标签必须使用完整中文书卷及章/节范围，不得把机器 compact value 直接复制成公开标签 | Owner 冻结展示文本；Website 检查渲染输入 |
| Attempt 08 | 经文标签行未以全角冒号结束 | 使用 `scripts/validate_sermon_presentation.mjs` 的 `scripture_label_fullwidth_colon` 硬门；不通过时修复 presentation artifact 并重新验证 | Website presentation validator |

### 下一篇文章的前置预检顺序

在冻结 presentation artifact 和 v1.3 package 之前，按以下顺序完成一次性预检：

1. **来源与类型**：锁定唯一 source object、content type、语言和来源 SHA。讲道确认 PDF 提取没有丢页首/页尾、经文、例子或结束语；中文原稿直接作为来源时，明确记录 `translation_status=not_translated`、`fidelity_status=not_required`，不得虚构翻译审核。
2. **主经文身份**：确认 Owner 的唯一主经文及完整范围；核对来源、Project Bible / Owner gate、publication metadata、package 和最终 frontmatter。主经文与正文中其他引用分开记录。冲突即 BLOCKED，不用“正文第一个经文”猜测。
3. **公开经文标签**：分别确认机器字段与公开显示文本。公开标签使用完整中文书卷名和完整章/节范围；标签行以全角冒号 `：` 结束。不得把 compact machine reference 当作展示标签。
4. **标题与 TOC**：检查 H2/H3 层级和顺序。网站 TOC 自动编号时，H2/H3 不得携带阿拉伯数字前缀；正文真正需要的编号列表必须使用标准 Markdown list，而不是伪列表文本。
5. **Presentation 与正文结构**：检查段落空行、列表、引文、祷告、问题、结尾和来源制作标记；讲道必须使用独立 body-only presentation artifact，不能把 fidelity record boundary 当作 Markdown paragraph boundary。
6. **机器硬门**：运行 `scripts/validate_sermon_presentation.mjs`（由 v1.3 plan/dry-run/consumer 正式调用）。至少确认 `scripture_label_fullwidth_colon`、`toc_heading_duplicate_numbering_risk`、`paragraph_collapse_guard`、`rendered_block_density`、`heading_render_integrity` 及 profile-specific checks 全部 PASS。不得手工把报告改成 PASS。
7. **Metadata/package 对齐**：逐项核对 title、date、category、author/speaker、scripture、description、tags、slug、articleId、source identity、presentation SHA、notification_policy、archive_status。讲道 date 按本次整理发布日期；首次新文章默认 `normal_first_publish`；讲道归档必须 append-only。
8. **只读预览**：生成 v1.3 package 后先执行 `publish-contract --mode plan` 和 `publish-contract --mode dry-run`。人工检查完整报告和最终渲染正文；只有同一 frozen object 的所有 Gate 通过后才允许正式导入。
9. **导入后差异复核**：检查本篇 raw/processed/posts、articleId、镜像、报告、精确 Git diff。任何非本篇改动都先分类；不得把其他 dirty files 一并 stage/commit。
10. **发布后分维度验收**：分别核验 build、commit/push、deployment identity、canonical 页面正文、RSS/Sitemap/search index，以及通知 workflow 和 provider 实际发送结果。HTTP 200 不等于内容身份正确，也不等于邮件发送成功。讲道 NAS archive 独立核验文件清单、数量、字节数和逐文件 SHA。

### Stop / Resume 规则

- 任一来源身份、主经文、Owner gate、展示标签、TOC/标题结构、package identity 或 archive 状态冲突：立即 BLOCKED；不进入下一阶段，不以口头解释替代证据。
- 发现 presentation/格式问题：只修正 presentation artifact；重新计算 SHA、重跑对应 validator、重新生成/验证 package 与 plan/dry-run。不得沿用旧 SHA 的 PASS。
- 发现主经文或经文语义问题：退回 Sermon Owner / Project Bible authority；Website 不自行裁决，也不以结构 validator 代替语义审查。
- 同一轮可定位的格式缺陷应聚合修复后一次性重跑相关 Gate，避免逐条碎片化 dry-run。
- 保留每次 Attempt 的输入身份、失败原因、修复范围和重测结果；新 PASS 只关闭对应问题，不删除旧 FAIL。

### 本次规则覆盖验证

2026-12-06 Website dry-run Attempt 04 记录 `scripture_label_fullwidth_colon`、`toc_heading_duplicate_numbering_risk`、`paragraph_collapse_guard`、`rendered_block_density`、`heading_render_integrity` 全部 PASS。这证明 Attempt 05、08 类 presentation 问题已有机器硬门；Attempt 06、07 类主经文身份与公开标签仍需在 package freeze 前执行 Owner metadata 对齐和人工预检，不能误称为 Website validator 已自动判定。

冻结原则：**下一篇文章沿用本节预检，不重新发明流程；只有真实新缺陷才追加规则，并保留原有 chronology。**
