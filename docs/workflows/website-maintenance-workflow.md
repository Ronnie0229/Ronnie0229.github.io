# 网站维护工作流

整理日期：2026-07-06  
资料来源：`C:\Users\caoyi\Desktop\codex++` 导出的 Codex Markdown 会话备份，以及当前仓库已有 `AGENTS.md`、`STATUS.md`、`PROJECT_DECISIONS.md`、`DESIGN.md` 等文档。本文只沉淀长期规则，不保存隐藏 reasoning、系统/开发者提示、token 或 auth 信息。

## 项目定位

RonnieCross 是 `ronniecross.com` 的 Astro 内容站，主要承载信仰随笔、圣经学习、分享文章、教会讲道整理和后续邮件提醒 / 后台管理能力。正式代码和正式文章内容以 GitHub 仓库与本机正式目录为准：

```text
C:\Users\caoyi\Projects\个人网页项目
```

NAS 目录用于资料收件、归档和历史材料，不作为日常 Git、Node、Astro 或文件监听工作区。

## 日常维护入口

接手网站任务时先读：

```text
AGENTS.md
STATUS.md
docs/tasks/current.md
PROJECT_DECISIONS.md
DESIGN.md
CONTENT_WORKFLOW.md
DEPLOY.md
```

按任务类型继续读：

```text
内容发布：docs/content-publishing-error-prevention.md、docs/统一内容整理与发布流程.md
设计样式：DESIGN.md、docs/ui-spec.md、docs/tasks/style-structure-refactor-plan.md
后台/邮件：docs/网站后台使用与配置.md、functions/、wrangler.jsonc
Git/账号/迁移：docs/branch-workflow.md、docs/account-switching.md
```

## 标准维护流程

1. 确认任务范围：前端、内容、后台、SEO、部署、文档，还是迁移。
2. 读取 `STATUS.md` 和 `docs/tasks/current.md`，确认当前状态和未完成事项。
3. 检查本地 Git 状态。普通维护任务仍不得擅自提交、push 或部署；但 exact-object Publication Fast Lane 生效时，用户对冻结发布对象明确要求“推进到发布收口结束/授权发布”，即一次性授权该对象的 Website import、rendered-structure/build、独立 staging 与核验、commit、push、既有部署触发和线上验收，不得把链路拆成重复授权断点。
4. 修改前确认是否涉及受保护路径，例如 Logo、favicon、文章正文、`data/raw/`、Admin、D1 migration。
5. 小范围修改后运行对应验证。Windows PowerShell 下优先使用 `npm.cmd`，例如：

```powershell
npm.cmd run build
npm.cmd run check:admin-save
npm.cmd run check:knowledge
```

6. 发布前检查生成物、关键页面、sitemap、RSS、搜索索引、文章数量和路由。
7. 完成后更新 `STATUS.md` 与 `docs/tasks/current.md`，记录修改文件、验证结果、提交/推送状态和待确认事项。

本次继承文档整理没有运行 build/test，因为只创建和更新 Markdown 文档。

## Exact-object Publication Fast Lane（2026-12-19）

当用户明确要求某一篇已冻结 publication package“推进到发布收口结束”，或对该 exact object 明确授权发布时，视为该对象的完整标准发布授权，不再把 Website import/build 单独列为待授权阶段。授权范围包括：

1. 将 Owner package 及其 SHA 绑定的 prepublish/presentation 输入导入 Website 正式仓库；
2. 执行 Website package consumer、source/metadata/presentation/rendered-structure hard gates 与完整 build；
3. 更新该对象的发布登记、任务状态和必要索引；
4. 对本次精确文件清单执行独立 Git staging，核验 staged file list 与授权 write-set 完全一致，审查 staged diff 后 commit；
5. push 到正式分支，触发项目既有 Cloudflare Pages 自动部署；
6. 等待部署完成，核对 production deployment commit identity，并验证文章正文、canonical、首页/分类入口、RSS、sitemap 等发布结果；
7. 按 package 声明的既有 `notification_policy` 触发正常通知流程。`normal_first_publish` 使用既有自动化，不额外要求人工批准，也不得改成手工补发或改变收件人/策略。

此授权仅绑定用户指定的 exact publication object 与其必要的 Website content/registry/status evidence 文件，不授权无关代码改造、其他文章、历史重写、force-push、Cloudflare 配置变更、手工邮件、Share NAS archive（`archive_status=not_applicable` 时严禁访问）或其他非标准外部副作用。普通任务、文档维护和未获发布授权的对象仍遵循原有 Git/deploy 边界。若出现真实冲突、package identity 不匹配、owner gate 失败、构建/线上验证无法安全修复，才暂停并报告；同一授权范围内的普通局部问题先修复并重验。

## 内容发布维护流程

内容进入网站前要保留来源链路：

```text
原始资料 / NAS 收件
→ data/raw/ 或讲道整理项目原始资料
→ data/processed/ 或讲道整理项目发布前 MD
→ src/content/posts/
→ build / 线上验证
→ STATUS.md 与 current.md 回写
```

讲道和分享类内容要特别检查：

- `description` 是否完整，不要只写一句空泛摘要。
- `scripture` 是否是完整经文范围，不要丢掉章、节或跨段。
- `title`、`slug`、`author/speaker`、`category` 是否与内容一致。
- `articleId` 是否唯一。
- `source` 是否指向真实来源；不要伪造不存在的 raw 文件。
- 导入脚本是否意外重写旧文章；发布前必须看 diff。

文章页的长期移动端交互规则：

- TOC 如果把 H2/H3 放在同一套连续编号中，必须统一左对齐；不得使用“连续平级编号 + 仅 H3 额外缩进”的混合视觉层级。
- 如果未来确实需要嵌套目录，应使用真正的父子结构和对应编号，而不是只靠 CSS margin 伪造层级。
- 文章 H2/H3 锚点必须为 sticky header 预留滚动偏移；header 高度、移动端导航或 safe-area 变化后必须重新验证 offset。
- TOC/锚点问题属于全局文章渲染层，不得通过单篇 Markdown 增加空行、假标题或局部 margin 绕过。
- 发布文章、修改文章模板/CSS/TOC/header 后，必须执行 `docs/content-publishing-error-prevention.md` 的“文章移动端视觉检查清单”；`npm run build` PASS 不能替代该视觉 smoke check。

## Codex / CodexPro 接手流程

未来 Codex、CodexPro、本地模型或 Mac mini 接手时，默认按照仓库文档恢复上下文，不依赖旧聊天。

推荐分工：

```text
ChatGPT：整理规则、澄清任务、制定小范围计划。
Codex / CodexPro：按明确文档执行文件修改、批量检查、构建验证、Git 操作。
本地模型：只在用户明确授权和配置后使用；Windows 当前不要配置 provider/API Key。
```

任何账号都必须遵守：

- 不读取或处理 `.codex/auth.json`。
- 不配置 CC Switch、本地模型、provider 或 API Key，除非用户另开任务明确要求。
- 不把导出的 Codex Markdown 直接提交到网站仓库。
- 不把聊天记录当作长期事实来源，重要规则要写入项目文档。

## Windows 到 Mac 迁移接手说明

迁移时以 GitHub 为代码事实来源，在 Mac 上重新 clone 本仓库。Windows 本机目录和 NAS 路径只作为历史路径和资料入口参考。

Mac 端当前项目根目录：

```text
/Volumes/DevSSD/RonnieWork/RonnieCross
```

个人网页项目路径：

```text
/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目
```

Mac 端 NAS 采用最小 scoped symlink 方案，只把 RonnieNAS `tmp` share 下两个收件目录暴露到项目父目录：

```text
/Volumes/DevSSD/RonnieWork/RonnieCross/NAS/分享收件 -> /Volumes/tmp/分享
/Volumes/DevSSD/RonnieWork/RonnieCross/NAS/讲道收件 -> /Volumes/tmp/讲道
```

维护边界：

```text
1. 不把整个 RonnieNAS 软链接进 RonnieCross/NAS。
2. 不链接 share/教会讲道 归档区；需要归档任务时另行授权。
3. 不在 NAS 上运行 Git、Node、Astro、Codex 或文件监听。
4. 内容整理脚本、导出脚本和发布脚本必须等用户明确授权后再运行。
```

Mac 端网站环境状态：

```text
Node v26.4.0 / npm 11.17.0。
npm install 成功。
npm run build 成功，213 pages，build 后没有文件变化。
npm audit 当前为 astro/esbuild 相关 1 high / 1 low；暂不运行 npm audit fix 或 npm approve-builds，Astro 7 升级另开任务规划。
```

后续需要路径时，不要把 Windows 的绝对路径硬编码进脚本或文档示例；需要列路径时写明 Windows/Mac 两套示例或使用“当前项目根目录”。
