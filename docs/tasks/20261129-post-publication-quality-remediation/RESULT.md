# 2026-11-29 两篇文章发布质量复盘与 Psalm 77 正文整改

## 状态

`PRODUCTION_CORRECTION_PUBLISHED_ONLINE_VERIFIED / EMAIL_NOTIFICATION_SENT`

本记录是 2026-11-29 两篇文章发布任务的发布后质量补充，不覆盖此前的发布成功记录；同时保留本次从本地整改、生产发布到线上验收的独立 chronology。

## 覆盖对象

1. Share：《众人以为美的事要留心去做》
2. Sermon：诗篇 77:10–15《记念神的信实（教会五周年）》

## 今日问题与处理结论

### A. Share 95

- Owner Gate 首轮固定分母 A01–A13 为 12 PASS / 1 FAIL；A04 修复后独立复审 PASS_WITH_FINDINGS。原 FAIL、修复与后续 PASS chronology 保留。
- canonical Consumer 对 Owner Gate v1.3 字段的兼容问题已通过限定整合修复；A01–A10 独立审核 10/10 PASS、20/20 SHA MATCH。
- Python 349/349、Knowledge Layer 312/0/0、Tag Pipeline 27/27、Astro 356 pages PASS；线上发布与 RSS/Sitemap 验证成功。
- 本文通知策略为 `manual_authorization_required`，未发送；这是该 Share 任务既定通知策略，不是工作流取消。

### B. Psalm 77 Sermon

此前发布过程中的问题及处理 chronology：
- Translation fidelity Attempt 1 FAIL；Attempt 2 3/3 complete PASS。两次结果均保留。
- Presentation Validator fix Attempt 1 独立审核 FAIL（8 PASS / 2 FAIL）；Attempt 2 10/10 PASS。失败报告保留。
- R3 呈现结构 Gate 因两行编号未形成预期 Markdown 列表而 FAIL；R4 通过最小标记修正后 PASS。
- Prepublish Generator、Publication Package Builder、Website Consumer 三处 candidate/official alias 路径假设依次修复；各自独立审核 10/10 PASS。
- Importer 对“诗篇77篇10节到15节”标题格式识别不足，导致辅助经文被误判冲突；parser 修复后 focused 11/11、Python 353/353 PASS。
- Canonical consumer dry-run/publish PASS，导入 1 篇；Knowledge Layer 313/0/0、Tag Pipeline 27/27、Astro 357 pages PASS。
- 首次发布 commit `c2424f502adb3f0674fe4ea2eec4a7eb074974de`、Cloudflare deployment `22a559f2-e58f-4fe8-b9a5-63ea1dab355d` 已成功；线上文章、首页、RSS、Sitemap 均已验证。
- 邮件 workflow run `46238688691` 在等待 Cloudflare deployment 时被执行者主动取消；日志表明未进入发送阶段。Owner 未授权取消。此项记录为生产权限违规，不能用文章上线成功覆盖。

### C. 发布后截图发现的正文/编辑质量缺陷

截图证明公开文章将讲员的 1/2/3 记忆提纲错误显示为不一致的标题/列表层级，并泄漏投影片和讲员提示。

已对照冻结英文源稿，执行 Website-local 的 bounded display correction：
- 将三个动作融入连贯正文，保留“承认自己的惧怕、记念神所做的事、因神本来的所是而尊崇祂”的含义。
- 保留 ARM 记忆说明，但不再展示 1/2/3 讲员标签或将其变成 H2/列表。
- 删除已确认的舞台/制作标记：投影片提示、讲员提示、照片/洗礼照片占位、照片投影片、十字架投影片、圣餐环节提示；只删除标记，保留相邻正文。
- Website post 与 processed mirror 已同步，二者 SHA-256 均为 `bc1ad674bfe1edcd71d4a9abff0f9f5eb76ceeb1230668a330d075bedc39f5b3`（12,750 bytes）。
- articleId、title、description、date、tags、category、scripture、author、source、slug 均未改变。
- 原始 PDF、英文源稿、冻结中文 candidate、Project Bible、NAS append-only archive 均未修改。

## 防复发整改

- `AGENTS.md`：明确既有生产自动化必须保持原触发与依赖；禁止执行者擅自取消、跳过、禁用、重跑、补发或改变收件人/触发条件。只有 Owner 对 exact run/action 明确授权后才能改变状态。
- `docs/content-publishing-error-prevention.md`：新增 §18（讲员提纲/舞台提示）与 §19（生产邮件/通知工作流不得擅自取消），并明确手动取消是 Owner-only。
- `scripts/validate_sermon_presentation.mjs`：扩展 production-residue 检查，覆盖已确认的中文讲员提示、投影片、照片和环节标记。
- `scripts/tests/fixtures/sermon_presentation/fail-production-residue.md`：增加中文提示/照片标记负向样本。
- `scripts/tests/test_sermon_presentation_gate.mjs`：新增 Psalm 77 文章专项回归，验证 post/processed 字节一致、三个动作仍在正文、ARM 说明保留、编号标题和内部标记不再出现。
- `.github/workflows/email-published-posts.yml`：保留 `cancel-in-progress: false`，在发送步骤前执行通知保护测试；该测试锁定自动触发/不自动取消配置，但不声称能够阻止 GitHub UI/API 手动取消。
- `scripts/tests/test_email_workflow_protection.mjs`：4 项回归检查邮件 workflow 的 concurrency、push trigger、Owner-only 取消规则与 check-only 选项。

## 验证

- `node --test scripts/tests/test_sermon_presentation_gate.mjs`：22/22 PASS。
- `node --test scripts/tests/test_email_workflow_protection.mjs`：4/4 PASS；两组测试合计 26/26 PASS。
- 实际文章执行 `sermon-publication-presentation-structure/v2`：14 项全部 PASS，状态 `SERMON_PRESENTATION_STRUCTURE_PASS`，`publication_structure_ready`。
- 实际 Markdown 渲染指标：70 paragraphs、2 source/rendered headings、0 list items，未发现生产提示残留。
- `npm run build`：357 pages PASS，构建日志未发现 warning/error/duplicate；`git diff --check` PASS。
- Post/processed 两份文件 SHA-256 exact match。
- 本地回归与 357 页构建全部通过。生产修正提交 `e768301ecb8549c4c3fe036f5dd19123a1b8d00a` 已 push 至 `main`；Cloudflare Pages Production deployment `c5517472-ff02-4b73-b920-69a4445c629f` 已列为 Active。线上 `/deployment.json` 回读 commit 与本次提交完全一致，builtAt=`2026-11-29T13:02:32.363Z`。
- 线上文章页 HTTP 200；标题、Patrick、三个动作、ARM 说明均存在；1/2/3 编号提纲、讲员提示、投影片、照片/洗礼照片占位、圣餐提示均未出现。首页 HTTP 200 且文章仍列出；RSS 与 Sitemap HTTP 200，文章条目各恰好 1 次。
- 原 push workflow run `46265199704` `completed / success`，保护测试 4/4 PASS；因本次仅修改既有文章，自动新增文章检测未触发通知，未发送邮件。旧 run `46238688691` 的 `CANCELLED / 未发送` 事实永久保留。
- Owner 随后明确批准对 exact slug `2026-11-29-诗篇-77-10-15记念神的信实-教会五周年` 手动发送。发送前 check-only workflow run `46266342625` `completed / success`：slug resolved，`existingSends=[]`，`hasSentOrSuccess=false`。
- 正式发送 workflow run `46267118084` `completed / success`：`postCount=1`、`recipientCount=2`、`successCount=2`、`failedCount=0`、`skippedSlugs=[]`；D1 发送记录 ID `44`，状态 `sent`，时间 `2026-11-29T13:22:40.894Z`。
- 发送后 check-only run `46267153900` 命中预期去重保护：D1 已有同 slug `sent` 记录，2/2 成功，因此脚本以 `D1 already contains a sent/success record for the target slug.` 拒绝重复发送。该 run 的失败结论是预期 duplicate guard 行为，不是发送失败。整个过程未取消任何 workflow、未更改自动触发条件或收件人。

## 未完成项 / 后续授权边界

1. Website-local 正文整改已正式上线并完成线上验证；Owner 授权的手动邮件通知已发送，2/2 成功，D1 记录与去重保护回读通过。内容整改与通知任务均关闭。
2. Sermon canonical 的正式中文原稿/冻结候选未修改；如需回写讲道整理 Owner 的正式中文原稿，属于跨项目写入，需独立明确授权。
3. 既有邮件 run `46238688691` 的 CANCELLED 事实永久保留；本次手动通知通过独立 workflow dispatch 完成，没有重跑或改变该历史 run。
