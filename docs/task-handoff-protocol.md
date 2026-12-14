# 任务交接协议

## 目标

本文件规定每一次 ChatGPT / Codex 账号执行任务前和任务结束后的固定流程。

目的不是增加流程负担，而是确保不同账号、不同对话、不同电脑在接手 RonnieCross 项目时，都能从仓库文档恢复上下文，不依赖任何单个账号的聊天记忆。

## 一句话流程

每次执行任务时，请先按照 `AGENTS.md` 和 `docs/task-handoff-protocol.md` 完成启动检查，然后执行任务。默认由**一个 Executor 连续推进到下一真实 authority breakpoint**，而不是每个小步骤都交回；在同一 authority/write-set 内，普通实现、测试、局部修复和回归应由同一 Executor 连续完成。只有需要用户明确授权、必须切换独立 Auditor/Reviewer、需要扩大 scope/Owner/write-set、出现无法安全继续的 blocker，或 task 明确 stop condition 时才交接。完成后更新 `STATUS.md` 和 `docs/tasks/current.md`，再进行交接。给 Codex 写任务时，必须把“推进到下一 authority breakpoint”以及“完成后更新 `docs/tasks/current.md` 的任务完成状态”写入执行要求。

### 默认长生命周期 Executor 规则

1. Task 应一次性覆盖同一目标链路内可预见的 implementation、mechanical verification、局部 remediation、regression rerun 和 evidence closure。
2. 普通测试失败、race、边界条件 bug 或同一 write-set 内可安全修复的问题，不构成新的人工断点；Executor 应保留 FAIL chronology 后继续最小修复并重跑。
3. 不得为了流程形式把一个连续目标拆成“implementation task → tiny remediation task → tiny recheck task → another remediation task”。
4. 必须停下交回的典型断点：
   - 需要用户明确授权的真实副作用；
   - 需要新的独立 Auditor/Reviewer 上下文；
   - scope/write-set/Owner 必须扩大；
   - 外部项目 mutation 需要新的 authority；
   - 证据冲突或安全不确定性必须由 PROJECT_OWNER 裁决；
   - task 明确冻结的 stop condition。
5. 独立审核与执行仍保持角色隔离。Auditor 不直接实施修复；但应聚合本轮所有 material findings 后一次性交回，避免逐 finding 制造多个短任务。
6. Master/Coordinator 下一次分发时，应以“让一个 Executor 一直推进到下一个必须授权/独立审核/Owner 决策的断点”为默认设计原则。

### 提示词长度与正式任务文档分工

1. **提示词不膨胀；完整任务写入正式交接文档。** 不得把完整合同、长分母、详细测试矩阵、逐项证据要求、长禁止清单、历史 chronology 或实施步骤重复粘贴到聊天提示词中。
2. 正式 task/handoff 是完整任务的唯一执行依据，应承载背景、目标、范围、角色、authority、允许/禁止写集、具体步骤、验收标准、证据要求、停止条件、报告路径及后续交接要求。
3. 发给 CodexPro 或其他执行/审核 Agent 的提示词只写任务概要：角色、目标概要、exact workspace（必要时）、正式交接文档路径，以及少量不可忽略的权限/停止边界；明确要求先读取并遵循该文档。
4. 如果正式交接文档尚未建立或内容不完整，应先补齐并核验文档，再生成短提示词；不得用不断加长提示词代替正式交接。
5. 提示词应足以准确定位任务，但不应成为第二份任务合同。若提示词与正式交接文档出现差异，以当前正式 authority 指定的交接文档为准，并对冲突 fail-closed。

## 任务开始前：一级必读

任何任务开始前，都必须先阅读以下文件：

```text
AGENTS.md
STATUS.md
docs/tasks/current.md
docs/account-switching.md
docs/task-handoff-protocol.md
docs/context-engineering.md
```

### 每个文件的作用

| 文件 | 作用 |
| --- | --- |
| `AGENTS.md` | 项目总入口、通用规则、禁区和基本命令。 |
| `STATUS.md` | 当前项目状态、最近构建结果、已知警告和后续建议。 |
| `docs/tasks/current.md` | 当前任务接力棒，记录当前及近期任务做到哪里、哪些还没做；更早的已完成记录按月份存放在 `docs/tasks/archive/`。 |
| `docs/account-switching.md` | 多账号切换规则、接手流程和常见风险。 |
| `docs/task-handoff-protocol.md` | 本文件，规定每次任务的启动和结束流程。 |
| `docs/context-engineering.md` | Codex 对话拆分、上下文压缩、会话预算和临时文件管理规则。 |

## 任务开始前：按任务类型继续阅读

### 网站开发、组件、样式、主题

继续阅读：

```text
PROJECT.md
PROJECT_DECISIONS.md
RUNBOOK.md
DESIGN.md
docs/branch-workflow.md
```

如果涉及现有主题重设计素材，还要阅读：

```text
风格重新设计素材/ronniecross_astro_design_spec.md
```

### 文章整理、讲道整理、分享资料发布

继续阅读：

```text
CONTENT_WORKFLOW.md
SEO.md
docs/统一内容整理与发布流程.md
docs/content-style.md
skills/article-workflow.md
```

### SEO、文章元信息、站点地图、RSS、搜索索引

继续阅读：

```text
SEO.md
src/content/config.ts
src/pages/sitemap.xml.ts
src/pages/rss.xml.ts
src/pages/search-index.json.ts
```

### 部署、上线、后台配置

继续阅读：

```text
DEPLOY.md
RUNBOOK.md
docs/网站后台使用与配置.md
wrangler.jsonc
functions/
```

### Git、worktree、跨账号协作

继续阅读：

```text
docs/branch-workflow.md
docs/account-switching.md
```

## 启动检查清单

开始任何任务前，先确认：

1. 当前目录是正式仓库：`C:\Users\caoyi\Projects\个人网页项目`。
2. 已读取一级必读文件。
3. 已根据任务类型读取对应专项文档。
4. 已查看 `docs/tasks/current.md`，确认上一轮交接事项。
5. 已查看 `STATUS.md`，确认最近构建状态和已知警告。
6. 已检查 Git 状态，不能误以为工作区干净。
7. 已同步线上最新状态：开始任何本地修改前，默认先执行 `git pull --rebase origin main`，尤其是用户可能通过 Admin 后台发布过文章时，必须先把远端最新文章和代码同步到本地。
8. 已明确本次任务允许修改哪些文件。
9. 已明确本次任务禁止修改哪些文件。
10. 如果任务涉及部署、推送、删除、覆盖、移动资料，必须先得到用户明确许可。

## 默认受保护范围

除非任务明确要求，否则不要修改：

```text
src/
functions/
assets/
scripts/
src/content/posts/
data/raw/
data/processed/
wrangler.jsonc
```

如果确实需要修改这些范围，必须在执行前说明原因、影响和验证方式。

## 何时新开对话

建议新开对话的情况：

1. 当前任务已经完成，准备开始另一个不同类型任务。
2. 对话已经很长，出现重复规划、忘记约定、反复修改、修改范围扩大的迹象。
3. 任务从一个领域切换到另一个领域，例如从 UI 切换到内容发布、从 SEO 切换到部署。
4. 上一个任务产生大量 diff、日志、构建错误或调试过程，可能污染后续上下文。
5. 需要另一个账号接手同一项目的新任务。

可以继续同一个对话的情况：

1. 仍在处理同一个任务的连续步骤。
2. 正在修复刚才同一任务产生的构建错误。
3. 当前对话上下文仍然清晰，且没有切换任务类型。
4. 修改范围仍然保持在本次任务允许范围内。

原则：一个对话对应一个任务，不把整个项目塞进一个长对话。

## 任务执行中规则

1. 不要依赖账号记忆，以仓库文档为准。
2. 不要扩大任务范围。
3. 不要删除未知文件。
4. 不要覆盖原始资料。
5. 不要在 NAS 路径运行 Git、Node、Astro、Codex 或文件监听。
6. 文档中多行命令、路径、日志和文件列表必须使用标准三反引号代码块。
7. PowerShell 环境下构建优先使用 `npm.cmd run build`。
8. 如果发现新警告、新风险或文档冲突，先记录到 `STATUS.md` 和 `docs/tasks/current.md`。
9. 项目文档类请求默认直接写入项目文件；用户说“当前任务文档”时，默认指 `docs/tasks/current.md`。除非用户明确要求“只给我看看，不要改文件”，否则不要只在聊天里生成 Markdown。当前会话具备写入能力时，不需要用户每次显式指定 CodexPro。

## Conversation Budget（会话预算）

如果出现以下任意情况，应考虑结束当前对话，先完成交接记录，再开启新对话继续：

1. 已完成一个完整 Feature、PR 或阶段性任务。
2. 已进行了大量 Debug 或多轮修改。
3. 已明显开始讨论新的主题。
4. 对话中包含大量已经无关的日志、diff 或临时方案。
5. Codex 开始重复规划、忘记前提或扩大修改范围。

## Context Compression（上下文压缩）

结束一个对话前，不要把重要信息只留在聊天中。必须把可复用信息压缩回仓库文档：

1. 当前状态、验证结果、已知警告写入 `STATUS.md`。
2. 本轮目标、修改文件、未完成事项和下一步写入 `docs/tasks/current.md`。
3. 长期技术或流程决策写入 `PROJECT_DECISIONS.md`。
4. 设计变化写入 `DESIGN.md`。
5. SEO / GEO 变化写入 `SEO.md` 或对应新增规范文档。
6. 内容整理流程变化写入 `CONTENT_WORKFLOW.md`、`docs/content-style.md` 或 `skills/article-workflow.md`。
7. 部署流程变化写入 `DEPLOY.md` 或 `RUNBOOK.md`。

## 任务结束后：必须更新的文件

每次任务结束前，至少更新：

```text
STATUS.md
docs/tasks/current.md
```

如果任务产生新的长期规则，还要更新对应文档：

| 新增内容 | 应更新文件 |
| --- | --- |
| 通用入口规则 | `AGENTS.md` |
| 项目状态、构建结果、已知风险 | `STATUS.md` |
| 当前任务进度、下一步、修改文件 | `docs/tasks/current.md` |
| 多账号切换规则 | `docs/account-switching.md` |
| 任务启动/结束规则 | `docs/task-handoff-protocol.md` |
| 设计规则 | `DESIGN.md` |
| 内容整理规则 | `CONTENT_WORKFLOW.md` |
| SEO 规则 | `SEO.md` |
| 部署规则 | `DEPLOY.md` |
| Git / worktree 规则 | `docs/branch-workflow.md` |
| 长期技术和流程决策 | `PROJECT_DECISIONS.md` |

## STATUS.md 更新要求

任务结束时，`STATUS.md` 至少记录：

1. 本次完成了什么。
2. 是否运行构建或其他验证。
3. 验证结果是否成功。
4. 新增或仍存在的警告。
5. 未处理事项和原因。
6. 是否有需要用户确认的事项。

## docs/tasks/current.md 更新要求

给 Codex 写执行任务时，必须在任务中明确要求 Codex 完成后更新 `docs/tasks/current.md` 的任务完成状态。不能只让 Codex 构建、提交、push 后结束；它还应把完成情况回写到当前任务文档。

任务结束时，`docs/tasks/current.md` 至少记录：

1. 任务名称。
2. 当前目标。
3. 本次允许和禁止修改范围。
4. 已完成事项。
5. 构建或验证结果。
6. 修改文件列表。
7. 未完成事项。
8. 下一个账号应该做什么。
9. 需要人工确认的事项。
10. 如果任务由 Codex 执行，还要记录 Codex 是否已完成任务、构建结果、提交哈希、push 结果，以及线上验证是否仍需用户手动确认。

`docs/tasks/current.md` 默认只保留最近 5 条任务记录以及仍未完成的任务。更早的已完成任务应按月份迁移到 `docs/tasks/archive/`，并在 `current.md` 顶部保留归档链接；当 `current.md` 超过合理规模时，应继续归档。

## 构建验证要求

涉及文档以外的代码、样式、内容或配置时，默认需要运行：

```powershell
npm.cmd run build
```

纯文档任务也建议运行构建，但如果当前工具无法执行，可以记录原因，并由用户本地运行后把结果补回 `STATUS.md` 和 `docs/tasks/current.md`。

## 完整任务收口（MASTER_CONTROL 必须执行）

### 触发语义

用户说“任务收口”“结束本任务，执行完整收口”或表达等价的完整关闭意图时，MASTER_CONTROL 必须执行本节全部步骤。**收口不是总结或状态报告**；不得在仅更新 `STATUS.md` / `docs/tasks/current.md` 后停止。该规则是 Website Owner-local 对 RonnieCross 根级 `workspace-control/MASTER_ORCHESTRATION_PROTOCOL.md` 的执行补充，不改变根级角色模型、Owner 边界或跨项目权限。

### 固定步骤

1. **正式关闭任务与交接**
   - 核对任务目标、验收条件、所有子项和遗留事项；将任务状态更新为准确终态（例如 CLOSED / PASS / PASS_WITH_FINDINGS / BLOCKED / PARTIAL，按本任务既有状态词汇，不强行统一状态常量）。
   - 更新任务自身的 TASK/RESULT/CLOSURE/NEXT_HANDOFF（按该任务实际文档结构）、`docs/tasks/current.md` 和 `STATUS.md`；明确完成项、未完成项、验证、证据位置、Git 结果、阻断及后续动作。
   - `current.md` 的活动任务接力棒应清晰；已完成记录按现有归档规则整理，不得丢失历史记录。

2. **撤销本任务已过期权限**
   - 找出本任务曾建立或引用的所有执行授权、临时 capability、write-set、allowlist、token/grant、Root Authority、Workstream Authority、Registry、Index 和 Selector（只处理该任务实际使用的控制面对象）。
   - 对已不再需要的权限执行撤销/失效，并同步所有当前控制面引用，避免只撤销单一文件而 Registry/Index/Selector 仍显示可执行。
   - 保留原始授权、签发记录、旧 Selector、审计与执行证据；不得删除、覆盖或追溯改写旧 Epoch。新状态必须通过当前有效 Epoch/新记录表达，旧 Epoch chronology 原样保留。
   - 逐项验证旧任务身份与旧授权已不能继续通过当前 Gate；若控制面没有可撤销对象，记录 `NOT_APPLICABLE` 及核验依据，不得虚构撤销。

3. **完整检查 Git 工作区并分类**
   - 对 exact Owner repository/worktree 检查 branch、HEAD、upstream、ahead/behind、staged、unstaged、untracked、ignored（在必要时）及 worktree 状态；检查范围不得只限于本任务文件。
   - 将所有变化逐项分类为：本任务修改、其他任务/其他 Owner 修改、历史遗留或来源不明修改、临时文件/临时产物。结合 diff、文件来源和任务记录确认归属；不能确认归属的标记 UNKNOWN 并保留。
   - 不得将其他任务修改、用户后台同步内容、活动 worktree 内容或来源不明文件混入本任务提交；不得用 reset、checkout、clean、stash、rebase、amend、force-push 等操作掩盖或丢弃未知变化。

4. **清理本任务允许清理的临时产物**
   - 仅清理本任务明确允许清理、且已确认不再需要的临时文件、缓存、调试产物和中间文件。
   - 必要证据、失败/成功 chronology、日志、receipt、hash、复现材料、审计输入输出和可恢复 patch 必须保留。
   - 对不明确归属、可能属于其他任务或可能构成证据的产物，不得删除；记录为保留项及原因。

5. **执行本地 Git 收口**
   - 仅将本任务明确归属且在授权 write-set 内的文件精确 stage；stage 前后检查文件清单和 staged diff，确认没有混入其他任务内容。
   - 仅在当前任务已有明确 COMMIT 授权且 exact repository identity 已核验时 commit。没有 commit 授权时不得推断授权；保留未提交状态并报告最小授权动作。
   - 没有明确 PUSH 授权时绝不 push。COMMIT 与 PUSH 是两个独立 Gate；历史授权、默认发布习惯或“任务收口”本身不自动构成新的 Git 授权。

6. **已明确授权 commit 与 push 时完成远端收口**
   - 当 Owner 已对本任务 exact repository/write-set 明确授权 COMMIT 和 PUSH 时，MASTER_CONTROL 应完成精确 stage、staged readback、commit、正常 push；不得只报告“建议提交”或停在本地 commit。
   - push 前重新核验 remote、branch、upstream、目标远端当前 SHA 与提交范围；若 push 会携带任务外已有 commits，或远端发生非预期变化，必须停止并报告具体差异，不得擅自改写历史。
   - push 后通过独立远端读取（例如 `git ls-remote` 或等价只读远端查询）核对目标 ref SHA，并与本地 HEAD 比较；记录 commit SHA、remote SHA、branch、ahead/behind 和结果。不得仅以 push 命令 exit 0 作为远端验证。

7. **最终权限与工作区验证**
   - 重新读取当前 Authority/Workstream Authority/Registry/Index/Selector，确认旧任务权限失效、当前任务状态已关闭、没有旧 Selector 继续授权执行。
   - 重新检查 Git 状态，确认本任务文件已按授权提交/推送，其他任务修改仍原样保留，工作区状态符合本任务预期；如有未提交内容，逐项说明归属与处置。
   - 形成最终结果记录：任务终态、权限撤销核验、证据保留/清理清单、Git 分类、commit/push/远端 SHA、验证结果、未解决 blocker 和最小必要 Owner 动作。

### 阻断处理

只有真实授权边界、安全不确定性、外部 Owner 决策或无法安全解决的技术阻断可以停止完整收口。遇到阻断时：

- 明确指出具体对象、当前状态、为何不能继续，以及继续会越过哪条权限/安全边界；
- 已在原授权范围内可完成的步骤仍须先完成，不得因为一个后续 Gate 阻断就放弃前置收口工作；
- 给出唯一、最小、可执行的必要动作（例如只需对 exact repo + exact commit 范围补充 PUSH 授权）；
- 记录已完成项、阻断项和安全保留状态。不得把 BLOCKED 伪装成 CLOSED/PASS，也不得以“已报告”代替可继续执行的收口步骤。

## 交接成功标准

一个新账号不看旧聊天记录，只阅读仓库文档后，应能说清楚：

1. 项目正式目录在哪里。
2. 当前任务做到哪一步。
3. 最近一次构建是否成功。
4. 当前有哪些已知警告。
5. 哪些目录是默认禁止修改的。
6. 本次任务下一步是什么。
7. 完成后要更新哪些交接文件。

如果做不到，说明交接文档还需要补充。
