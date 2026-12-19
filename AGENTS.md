# AGENTS.md

## 项目总入口

本项目属于 RonnieCross 三项目工作区。若从 RonnieCross 根目录接手，必须先读取根目录 `../AGENTS.md`、`../workspace-control/TAKEOVER_GUIDE.md` 和 `../workspace-control/STATUS.md`；单独打开本项目时，再以本文件作为项目入口。

任何 ChatGPT / Codex 账号接手本项目时，必须先阅读本文件。

本项目不依赖任何单个账号的聊天记忆。项目事实、当前状态、设计规范、内容流程、部署流程和交接记录，都以仓库内文档为准。


## 统一分享与讲道发布治理（Stage F 当前生产路径）

新内容统一遵循 `content-presentation/v1` 与 `website-publication-package/v1.3` 治理合同。统一的是 source/fidelity（发生翻译时）/Project Bible/presentation identity/package/Website rendered-structure/import safety gates，不统一两类内容的正文结构。

- Share：保留原文章标题、段落、列表、引文、对话、祷告、问题和结尾（原文存在时）；不得强加讲道三点大纲或 Full Sermon Mode。默认作者 Ronnie 仅作 fallback，明确来源/Owner 作者优先；分类「灵命成长」；`archive_status=not_applicable`，终态 `SHARE_ARCHIVE_NOT_APPLICABLE`，严禁访问 NAS archive path。
- Sermon：保留 Full Sermon Mode 与现有讲道专属结构 Gate。默认讲员 Patrick 仅作 fallback，明确来源/Owner speaker 优先；分类「教会讲道」；继续执行受保护 NAS append-only archive。
- 两类内容的收件入口分别为 `NAS/分享收件` 与 `NAS/讲道收件`。除入口、默认人员和归档外，不另设较弱的 Share 发布质量路径。
- 任何源语言→中文翻译均使用讲道整理 Owner 的现有通用 fidelity state machine；Website 不重新裁决 fidelity 或 Project Bible。正文经文 TTS 显示规范化必须在 candidate SHA freeze 前完成；不连续/歧义/未受控英文书卷引用 fail-closed，机器 metadata 可保留紧凑格式。
- 正式链路顺序：source extraction → TTS scripture normalization → frozen Chinese candidate SHA + structured/paired records →（发生翻译时）通用 fidelity loop 与独立审核/修复 release gate → Project Bible/CUVMPS gate → body-only presentation artifact + `content-presentation/v1` identity → v1.3 package → Website package consumer / profile-aware rendered structure gate → controlled import。
- v1.0/v1.1/v1.2 与历史 `sermon-presentation/v1` 保持原有兼容；不迁移/重写历史文章、package、URL、articleId 或历史审核 chronology。
- Stage F 已于 2026-11-20 完成并由 Master 接受 `PASS_WITH_FINDINGS`；Website/Sermon bounded repository release 已合并，Website 生产 capability 已部署并核验。新 Share / Sermon 必须使用 `content-presentation/v1` + `website-publication-package/v1.3` package-bound `publish-contract` 路径；`plan` / `dry-run` 只读，正式写入必须显式 `--mode publish --allow-write` 并通过所有 package/source/metadata/presentation/rendered-structure/profile/archive Gate。v1.0/v1.1/v1.2 仅保留历史或明确识别的在途兼容用途。Stage F 只启用能力，不代表任何具体文章已获发布授权。**Exact-object Publication Fast Lane**：当用户明确要求某一篇已冻结 publication package“推进到发布收口结束”，或对该 exact object 明确授权发布时，该授权一次性覆盖 Website 正式导入、rendered-structure/build 验收、必要的内容/状态登记、独立 staging 与精确清单核验、commit、push、既有自动部署触发、部署后线上验收，以及 package 已声明的标准通知触发；不得把 Website import/build 或标准发布链路中的普通步骤拆成重复授权断点。仅在扩大对象/范围、改变通知策略、执行非标准手工通知、不可逆数据操作或遇到真实风险/无法安全判定时暂停。

详见本任务 `STAGE_D_IMPLEMENTATION_PLAN.md` 与 Sermon Owner canonical `DESIGN.md`。


## Project Standard governance locator / read-only consumption

Website future governance cold-start 必须能够稳定定位 current Project Standard：

- stable locator：`/Volumes/DevSSD/RonnieWork/ProjectStandard/AGENTS.md` → `CURRENT.md` → `standards/v1/STANDARD.md`；先 fresh-read/verify current Standard identity，再只按当前治理任务需要读取 task-relevant Core，不 pin 某次 maintenance release，也不复制 Standard 长正文；
- `Website -> ProjectStandard` 仅是 ProjectStandard-specific governance read-only secondary authority channel。读取 Project Standard 不产生 ProjectStandard 或 Website 写权限，不转移 Website 或其它 Owner authority，也不使 Project Standard 成为 Website 的 content/site/SEO/publication/deployment/email business superior；
- 本 channel 不扩大、不替代 Website 现有 RonnieCross root / Sermon / Translation / RonnieAutomation / SkillFactory secondary authority。普通 cross-project secondary authority 仍必须由 current task、contract、interface、locator、read scope 与 purpose 明确约束；任何 cross-project write 仍须 separate explicit current authorization；
- 若当前治理动作把 Project Standard authority 列为 mandatory input，而 stable locator、current identity 或 task-relevant Core 无法合法 fresh-read/verify，则该治理动作必须 fail-closed / BLOCKED，不得以聊天摘要、stale copy、其它项目转述或猜测替代；
- 发现新的 current Standard 或 maintenance delta 只形成 awareness，不自动产生 adoption、remediation、requalification 或 audit；future ACTIVE/in-flight task 继续按其冻结 authority/task/handoff 执行，在自然安全边界后再由 Website own current authority fresh Gate。
- Website 启用 current Project Standard 的 `Shared Knowledge Collaboration` Optional Module，并沿用上述 stable locator，不复制模块正文；Website own authority/current truth 始终优先，shared knowledge / OB 仅作 advisory，lookup/reference 不等于 adoption。meaningful closure 后按该模块做 non-blocking Feedback Check（允许 `NO_UPDATE_REQUIRED`）；普通 cross-owner write 仍需 separate current authorization；已按本文件 Publication Fast Lane 绑定的 exact-object bounded publication authorization 除外。本声明不改变 Website 的 business/content/Git/deploy/production authority。

## 共享工程方法规范引用

本项目可以引用 ProjectStandard 发布的《CodexPro 通用工程方法规范》：

`/Volumes/DevSSD/RonnieWork/ProjectStandard/standards/codexpro/ENGINEERING_METHODS_GUIDE.md`

本规范是跨项目工程方法参考，不替代本项目的 AGENTS.md、当前 Authority、执行协议、任务合同或 Owner 决策。

如本规范与本项目当前有效 Authority 或执行协议发生冲突，以本项目自身的有效 Authority 和执行协议为准。

引用本规范不代表本项目已经采纳其中所有方法。是否采纳、调整、暂缓或不适用，由本项目 Master 在本项目 Authority 下决定。

引用本规范不自动授权变更角色结构、工作流、工具、权限或当前任务。

当前状态：`REFERENCE_AVAILABLE / PROJECT_ADOPTION_NOT_YET_ASSESSED`

### Cross-project mutation / repository binding

- lawful cross-project `READ_ONLY` 保持允许；任何 cross-project mutation 在发生前，必须由 Website/source-local current authority fresh、exact 地绑定 `target root + task/role + bounded write-set + operation class`。默认/最近 workspace、最近聊天或 Project 上下文、历史授权、旧 handoff、ProjectStandard release/proposal 都不能代替本次 mutation authority。
- 普通开发/治理/修复任务若 operation class 是 `COMMIT` 或 `PUSH`，仍必须额外绑定 exact Website repository identity，且 `COMMIT` 与 `PUSH` 保持独立 Gate。**Publication Fast Lane 例外**：当 current task 已明确包含正式发布，或用户针对 exact frozen publication object 给出一次 `授权发布`，该 bounded publication authorization 同时覆盖该对象的 Website write/build、commit、push、deployment trigger、notification trigger、NAS append-only archive 与 registry/status/Git closure；除真实 blocker 外，不得再把这些步骤拆成重复人工授权断点。该例外不外溢到无关代码、其它 publication object、force-push、历史重写或任意 cross-project mutation。
- 发现 wrong-root / wrong-repo / wrong-task mutation 时必须保留 chronology 并 fail-closed；不得通过 auto reset/rebase/amend/force-push 静默抹平可恢复历史。
- 本规则不改变 Website 的 publication/deploy/email/content/runtime authority，不改变 `PUBLICATION_FAST_LANE + CONSTRUCTION_ISOLATION`，也不授权建设新的 validator/service/platform/registry/watcher/daemon。优先复用现有 current task、handoff、Owner authority 与 Git closure 机制。

### Task orchestration — single executor until authority breakpoint

- 默认任务分发采用**一个长生命周期 Executor 连续推进**，而不是把 implementation、局部修复、回归验证、窄整改拆成多个短任务。一次分发时应把同一 Owner、同一 authority、同一 write-set 内可预见的执行/验证/局部 remediation 都写进同一个 task。
- Executor 在不扩大 authority、不改变 Owner、不越过副作用 Gate 的前提下，应连续执行：实现 → 测试/验证 → 对自身发现的局部实现缺陷做最小修复 → 重跑验证 → 更新 task evidence/chronology。不得因为普通测试 FAIL、可定位的局部 bug、同一 task 范围内的窄整改就提前交回用户。
- **只有到真实 authority breakpoint 才停止交回**，包括：需要用户明确授权的真实副作用（例如 commit/push、production mutation、真实 TTS generation、deploy/email/NAS overwrite 等）；必须切换到独立 Auditor/Reviewer 以保持独立性；发现需要扩大 scope/write-set/Owner 或修改外部项目；出现无法安全判定或必须由 PROJECT_OWNER 裁决的冲突；或 task 明确冻结的 stop condition。
- 独立审核仍必须保持独立角色/上下文，不能由原 Executor 自审替代；但 Auditor 如仅发现同一 bounded scope 内的 material finding，应一次性交回一个**聚合后的最小整改边界**，Master 后续再分发一个 Executor 连续整改到下一个真实 authority breakpoint，避免 finding-by-finding 碎片化分发。
- Master/Coordinator 写 task 时必须优先设计“推进到下一授权断点”的完整生命周期，而不是“完成一个小步骤就停”。除非独立性、安全性或 authority 明确要求拆分，否则不得把同一目标连续链路机械切碎。

## 项目定位

- 本仓库是 RonnieCross 个人文章网站的唯一正式代码仓库。
- 网站开发、设计、内容整理、SEO、部署、后台配置和维护都在本仓库完成。
- 当前活动仓库路径以工作区实际挂载位置为准；本次Mac工作区为 `/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目`。旧Windows路径只可保留在历史迁移记录中，不得作为活动配置。
- 日常开发应使用本机 SSD 上的 Git 工作副本，不要直接在 NAS 目录运行 Git、Node、Astro、Codex 或文件监听。
- GitHub 是代码和正式网站内容的长期事实来源。

## 新账号必读顺序

新账号进入项目后，先按顺序阅读：

1. `AGENTS.md`
2. `PROJECT.md`
3. `PROJECT_DECISIONS.md`
4. `STATUS.md`
5. `RUNBOOK.md`
6. `docs/account-switching.md`
7. `docs/task-handoff-protocol.md`
8. `docs/context-engineering.md`
9. `docs/tasks/current.md`

按任务类型继续阅读：

- 设计 / 前端 / 主题：`DESIGN.md`、`docs/ui-spec.md`、`风格重新设计素材/ronniecross_astro_design_spec.md`
- 内容 / 文章 / 讲道 / 分享：`CONTENT_WORKFLOW.md`、`docs/统一内容整理与发布流程.md`、`docs/content-style.md`、`docs/content-publishing-error-prevention.md`、`skills/article-workflow.md`；讲道 publication presentation/rendering 还必须读取 `docs/sermon-content-rendering-binding.md`。
- SEO：`SEO.md`、`src/pages/sitemap.xml.ts`、`src/pages/rss.xml.ts`、`src/pages/search-index.json.ts`
- 部署 / 后台：`DEPLOY.md`、`docs/网站后台使用与配置.md`、`wrangler.jsonc`、`functions/`
- Git / worktree / 多账号协作：`docs/branch-workflow.md`、`docs/account-switching.md`
- 历史交接记忆：`docs/codex-handoff-memory.md`
- 继承文档 / Mac 迁移接手：`docs/workflows/website-maintenance-workflow.md`、`docs/decisions/website-decisions.md`
- 样式结构重构：`docs/tasks/style-structure-refactor-plan.md`

## 全账号通用工作原则

### 讲道 Owner → 网站 consumer 边界

讲道 fidelity、Full Sermon Mode、E1、经文/ending 完整性、审核/修复轮次、Attempt 3 final repair 与 max-audit release semantics 只由 `讲道整理` Owner 的 current canonical authority 定义。网站不得复制、重新定义或自行判定这些业务规则。当前 canonical reference：`../讲道整理/docs/end-to-end-content-publishing-workflow.md §4.4.1/§4.4.2/§4.4.3`、`../讲道整理/docs/translation-fidelity-quality-control.md`、`../讲道整理/docs/sermon-independent-audit-orchestration.md`。

网站通过当前默认 `website-publication-package/v1.3` + `content-presentation/v1` 消费讲道 Owner 已成立的正式稿 identity/SHA、publication-facing fidelity status/evidence、发布元数据与 body-only presentation artifact。**Frozen fidelity candidate 不是 presentation artifact**：Website 不得把 plain TXT 的 record/newline boundary 当作 Markdown paragraph boundary，也不得再用 importer heuristic 猜正式讲道正文结构。v1.1/v1.2 与历史 `sermon-presentation/v1` 仅保留历史、已生成或明确识别的在途兼容行为；新内容必须通过 v1.3 package-bound consumer，并由 workflow/importer 独立核验 package/schema、source folder、metadata、presentation artifact、archive/profile 与 rendered structure。网站继续拥有 rendered structural hard gate、raw/processed/posts、display/metadata/scripture rendering、import fail-closed、build、Git、deploy、SEO、notification 与线上发布事实；这些网站职责不得反向推给讲道 Owner。

以后讲道 Owner 规则变化时，不再双边复制 sermon 业务规则正文；网站只需检查上述 canonical reference 与 current default `website-publication-package/v1.3` / `content-presentation/v1` consumer/contract compatibility（以及需要时的 v1.0/v1.1/v1.2 历史兼容），并仅在网站自己的消费、显示或发布 Gate 需要调整时修改网站文档/实现。

已发布讲道的批量复核属于网站正文修正流程时，仍须锁定 slug、标题、日期、articleId、作者、分类、经文和 source。新文章通知恢复既有 `normal_first_publish`：首次正式发布新文章，main push 触发 `Email published posts`，等待线上部署确认后自动通知 confirmed 订阅者；修改已发布文章不发送新文章提醒，重复发送由 D1 去重，失败按现有重试机制处理。`suppress` 仅用于明确需要抑制通知的特殊修订；v1.3 新包不得使用 `manual_authorization_required`。邮件通知及其它生产自动化必须保持既有触发与依赖关系：不得擅自取消、跳过、禁用、重跑、补发或改变收件人/触发条件；工作流异常时先保留运行记录、读取日志并报告，只有 Owner 对 exact run / action 明确授权后才可改变状态。发布授权包含该文章既有 notification trigger；不得把“需要 Owner 批准发布”误读成“需要额外批准既有自动通知”，更不得擅自取消通知。frontmatter 的 GEO/tag 规则继续由网站 Owner 维护。

1. 不要依赖账号自身的聊天记忆；先读取仓库文档。
2. 修改前先确认 `STATUS.md` 和 `docs/tasks/current.md`。
3. 不要在不清楚当前任务的情况下大规模改代码。
4. 不要直接在 NAS 上运行 Git、Node、Astro、Codex 或文件监听。
5. 不要删除、移动、覆盖未知文件。
6. 不要覆盖 `data/raw/` 中的原始资料。
7. 不要移动、删除、覆盖 `\\RonnieNAS\share` 中的受保护归档资料。唯一例外是：已发布讲道因漏译或概括性翻译而重译，且用户对当前重译任务明确授予临时覆盖权限时，可以只覆盖 `/Volumes/share/教会讲道/<对应目录>/` 中原有的最终中文 `.txt`；PDF、英文原稿及其他文件仍禁止修改。覆盖前后必须记录 SHA-256，未挂载时记录 `nas_overwrite_status=pending_mount`。
8. 每次任务结束前，更新 `docs/tasks/current.md`，说明完成内容、修改文件、未完成事项和下一步；`current.md` 默认只保留最近 5 条任务记录以及仍未完成的任务，更早的已完成记录按月份归档到 `docs/tasks/archive/`。
9. 影响全局状态时，同时更新 `STATUS.md`。
10. 新增流程或规则时，写入对应文档，而不是只留在聊天记录里。
11. 遇到文档冲突时，以当前仓库状态、`AGENTS.md`、`STATUS.md`、`docs/tasks/current.md` 为优先。
12. 任何本地修改开始前，必须先同步线上最新状态，尤其是用户可能通过 Admin 后台发布过文章时；默认先执行 `git pull --rebase origin main`，确认本地不落后远端后再修改、构建、提交和推送。
13. Logo、favicon、apple-touch-icon、manifest icons 都属于受保护品牌资产；未经用户明确确认，不得 AI 重绘、临时新建、替换或重新设计，只能使用用户已确认的正式 Logo 文件，或从正式 Logo 等比例裁切/缩放生成尺寸版本，不得改变设计。
14. Markdown 文档中的多行命令、路径、日志和文件列表必须使用标准三反引号代码块；代码块开头可以标注 text、shell 或 powershell，结尾单独一行关闭，避免单反引号或转义字符造成格式损坏。
15. 项目文档类修改请求默认直接写入仓库文件；用户说“当前任务文档”时，默认指 `docs/tasks/current.md`。除非用户明确要求“只给我看看，不要改文件”，否则不要只把文档内容留在聊天里。
16. 给 Codex 写执行任务时，任务内容必须明确要求 Codex 在完成构建、提交、push 或其他执行动作后，更新 `docs/tasks/current.md` 的任务完成状态，记录构建结果、提交哈希、push 结果、修改文件、未完成事项和需要用户验证的内容。
17. 任何网站项目总控/阶段总控在每一轮决定下一步或扩大修改范围前，必须对标“当前最终目标 + 当前正式任务 + 当前 Git/生产状态”，并检查 `scope drift` 与 `overbuilding`。网站项目不得因为跨项目调用方便而吸收讲道忠实度、模型 runtime、通用 agent/automation 等其他 Owner 的业务逻辑；若发现职责漂移或存在更小复用路径，先 redecision，再派发任务。检查结论必须写入 `docs/tasks/current.md`、`STATUS.md` 或对应正式 task。
18. 总控分发执行/审计任务时，完整任务必须先写入正式 task/`docs/tasks/current.md` 与项目 handoff；提示词不得膨胀，聊天只保留任务概要和短提示词。提示词只写角色、目标概要、exact workspace（必要时）、正式交接文档路径及关键停止/权限边界，并明确以交接文档为完整任务依据；不得复制完整合同、长分母、详细测试矩阵、长禁止清单、历史证据或实施步骤。任务细节、验收标准、证据要求、允许/禁止写集和操作边界全部写入正式交接文档。默认不输出大进度表，除非用户明确要求。
19. 本项目长期采用 `PUBLICATION_FAST_LANE + CONSTRUCTION_ISOLATION`：`/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目` 应作为 canonical stable business worktree，优先服务成熟文章发布、紧急修文和正常部署。SkillFactory、P4、Agent、SEO/架构大改及大型治理整改等长期/并行建设默认不得长期占用 canonical tree，应在本仓库使用 Owner-local 独立 task branch + bounded-stage worktree；一个 construction worktree 只承载一个可独立闭合 stage，完成 Owner 要求的验证/audit/integration 后 retire。文章发布导致 `main` 前进后，仍在进行的 construction lane 必须 fresh-read 最新 baseline，并按当前 Owner authority 做必要 reconciliation/requalification；历史 PASS 不自动覆盖新 baseline。完整分支/worktree规则见 `docs/branch-workflow.md`。

## Codex 输出控制

```text
Process_narration=false
```

所有 ChatGPT / Codex 账号在本项目执行任务时，默认关闭过程叙述和规划步骤输出。

- 不输出“我正在分析……”“我准备这样做……”等过程性说明。
- 不展示内部推理、长篇计划或逐步思考过程。
- 任务清楚时直接执行，不反复请求确认。
- 完成后只汇报：实际修改内容、涉及文件、验证结果、剩余问题和下一步建议。
- 如任务存在高风险、大范围重构、删除/覆盖文件、部署发布或资料不可逆变更，仍需先明确说明风险并等待确认。

## CodexPro 低噪音模式

所有 ChatGPT 对话中调用 CodexPro 操作本项目时，默认采用低噪音模式：

1. 不要展开完整目录树，除非任务确实需要。
2. 不要输出大段文件内容。
3. 不要输出大段 diff；查看改动时优先使用 `show_changes(include_diff=false)`。
4. 只在必要时调用工具，避免反复读取、扫描或验证。
5. 最后只给用户总结和需要确认的事项。
6. 中间不要要求用户确认无关的 CSP、工具卡片、嵌入 UI 或过程信息，除非真的需要用户做决定。

## Context Engineering（上下文工程）

本项目不把 Codex 对话当作长期记忆。长期事实、长期规则、当前状态、设计决策、内容流程、SEO 规则和部署流程必须写入仓库文档；Codex 对话只作为单次任务工作区。

基本原则：

1. 一个 Codex 对话只处理一个明确任务或一个连续 Feature。
2. 任务完成后，应更新 `STATUS.md` 和 `docs/tasks/current.md`，再结束该对话。
3. 不要在同一个长对话中连续处理 UI、SEO、内容发布、部署、Bug 修复等无关任务。
4. 当任务类型明显切换时，应新开 Codex 对话，而不是继续旧对话。
5. 新对话开始后，必须先读取 `AGENTS.md`、`STATUS.md`、`docs/tasks/current.md`、`docs/context-engineering.md` 和对应专项文档恢复上下文。
6. 如果对话出现重复规划、反复 patch、忘记约定、修改范围扩大或上下文混乱，应先整理交接文档，再开启新对话继续。
7. 临时文件、调试产物、废弃代码和无关日志不得留在仓库中污染后续上下文。

详细规则见 `docs/context-engineering.md`。

## 任务生命周期

任何账号执行任务时，统一遵守 `docs/task-handoff-protocol.md`。本文件定义 Website Owner-local 的任务生命周期入口；MASTER_CONTROL 的完整执行要求见该协议“完整任务收口”章节，并与 RonnieCross 根级 `workspace-control/MASTER_ORCHESTRATION_PROTOCOL.md` 配套执行。根级协议规定角色和跨 Owner 边界，Website 协议补充本 Owner 的任务关闭、权限撤销和 Git 收口步骤。

简化流程：启动检查 → 在同一授权范围内连续执行 → 验证与必要的局部修复 → 完整任务收口 → 向 Owner 报告。用户说“任务收口”或“结束本任务，执行完整收口”时，默认触发 `docs/task-handoff-protocol.md` 中的完整收口程序，不得以总结、状态报告或仅更新任务索引代替。

任务开始前必须确认：

- 已读取 `AGENTS.md`、`STATUS.md`、`docs/tasks/current.md`、`docs/account-switching.md`、`docs/task-handoff-protocol.md`。
- 已根据任务类型读取对应专项文档。
- 已确认当前 Git 状态和允许修改范围。
- 已确认是否存在切换账号带来的新状态、新警告或未完成事项。
- 已识别当前任务的 Root/Workstream Authority、Registry、Index、Selector（若该任务控制面使用这些对象），并记录当前有效 Epoch 与 exact task identity。

任务结束后必须更新：

- `STATUS.md`：记录项目状态、构建结果、已知警告和后续建议。
- `docs/tasks/current.md` 及任务专属交接文档：记录正式关闭状态、修改文件、证据、Git 结果、权限撤销结果、未完成事项和下一步。

如果产生新的长期规则，还要同步更新对应规范文档，例如 `DESIGN.md`、`CONTENT_WORKFLOW.md`、`SEO.md`、`DEPLOY.md` 或 `docs/branch-workflow.md`。

## 内容入口和资料位置

- 分享收件目录：`\\RonnieNAS\tmp\分享`
- 讲道收件目录：`\\RonnieNAS\tmp\讲道`
- 分享原始资料：`data/raw/分享/`
- 讲道原始资料：`data/raw/教会讲道/`
- `data/raw/` 是原始资料留存区，发布后默认保留；归档是复制到受保护归档区，不代表删除本目录。
- 分享中间稿：`data/processed/整理后的分享文章/`
- 讲道中间稿：`data/processed/整理后的讲道文章/`
- 整理后的中间稿 Markdown 文件名默认使用中文，保留 `YYYY-MM-DD-经文-中文标题.md` 或现有中文命名风格；不要把 processed 中间稿批量改成英文 slug。
- 正式网站文章：`src/content/posts/`
- 整理报告：`docs/内容整理报告/`
- 网站正文必须保留 Markdown 段落空行；单换行在前台不会形成独立段落。
- `[WD]`、`[SLIDE]`、`[MAP]`、`[PAGE]` 等讲稿/投影片来源标记不得进入中文原稿、processed 或正式 posts。
- 讲道内容的 frontmatter `date` 一律使用整理发布时的日期，不从原始文件名、讲道内容、历史讲道日期或用户旧日期线索推断；补录旧讲道也按整理发布当天进入网站时间线。普通非讲道文章如用户明确指定发布日期，仍按对应内容流程处理。所有新发布文章还必须在首次进入公开状态时写入带时区的完整 `publishedAt`；后续正文编辑、元数据修订或重新构建不得刷新该值。

## 基本命令

安装依赖：

```shell
npm install
```

本地开发：

```shell
npm run dev
```

构建验证：

```powershell
npm.cmd run build
```

Windows PowerShell 下不要直接使用 `npm run build`，否则可能因 `npm.ps1` 被 Execution Policy 阻止而失败。需要运行 npm 脚本时，优先使用 `npm.cmd ...`，例如 `npm.cmd run build`。

预览构建结果：

```shell
npm run preview
```

同步远端：

```shell
npm run sync
```

## 交接规则

任何账号在结束当前工作前，都必须检查：

- 当前分支和 Git 状态是否清楚。
- 是否更新了 `docs/tasks/current.md`。
- 是否说明了已经完成什么、还没完成什么、下一步是什么。
- 是否说明了修改过哪些文件。
- 是否运行过必要验证；如果没有，写明原因。

`docs/tasks/current.md` 是多个账号之间的接力棒，只保存当前及近期任务。不要只把交接信息留在聊天里；当 `current.md` 超过合理规模时，应继续按月份迁移已完成记录到 `docs/tasks/archive/`。
## 样式入口规则

前台公开页面的样式入口统一维护在：
- `src/styles/tokens.css`
- `src/styles/global.css`

`src/layouts/BaseLayout.astro` 通过 Astro 源码 import 加载这两个文件，顺序必须是先 `tokens.css`，再 `global.css`。不要在前台页面继续使用 `<link rel="stylesheet" href="/styles/global.css" />`。

Admin 后台样式保持独立，入口为：
- `assets/admin/admin.css`

Admin 页面可以加载 `/styles/tokens.css` 共享变量，但不要把 Admin 的布局、表单、表格、编辑器、状态面板等样式合并进 `src/styles/global.css`。

`assets/styles/global.css` 已删除，不再作为前台样式入口维护。前台公开页面样式统一维护在 `src/styles/tokens.css` 与 `src/styles/global.css`。

样式修改前请先确认实际页面加载的 CSS 入口：
- 前台页面检查 `src/layouts/BaseLayout.astro`
- Admin 页面检查对应的 Admin HTML / Astro 文件

明确禁止：
- 不要在 Admin CSS 里修改前台文章卡片、导航、搜索页、书卷页等样式。
- 不要在 `src/styles/global.css` 里加入 Admin 编辑器、表格、图片库、评论管理、数据概览等后台样式。
- 不要同时维护两份前台 `global.css`。

## Git disposition closure（2026-09-09 起）

本项目已采用 ProjectStandard current `GIT_DISPOSITION_CLOSURE`。任何 bounded task/stage 最终 closure 前必须 fresh-read `PROJECTSTANDARD_GIT_DISPOSITION_ADOPTION.md` 并明确 Git/repository disposition；未给出 disposition 不得视为完整收口。该规则只补充 closure completeness，不改变本项目业务 authority，也不自动授权 commit/push。
