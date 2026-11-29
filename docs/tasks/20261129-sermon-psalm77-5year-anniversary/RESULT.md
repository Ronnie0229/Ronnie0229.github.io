# Psalm 77:10–15 — 5 周年讲道发布结果

状态：Website 内容已正式导入并完成本地构建；NAS append-only 归档已完成。等待 Git 发布与 Cloudflare 线上验收，尚不宣称线上已发布。

## 内容身份

- 标题：诗篇 77:10-15｜记念神的信实（教会五周年）
- 主经文：诗篇 77:10–15
- 讲员：Patrick（项目默认值；原稿未自我介绍）
- 讲道日期：原文未明示，保留 unknown / needs_confirmation；不以 PDF 创建日期推断。
- 网站发布日期：2026-11-29
- articleId：`post-6535b6fa308faeb8`
- Website build route slug：`2026-11-29-诗篇-77-10-15记念神的信实-教会五周年`
- Website canonical URL：`https://ronniecross.com/posts/2026-11-29-诗篇-77-10-15记念神的信实-教会五周年/`
- Package slug identity：`2026-11-29-诗篇-77-10-15｜记念神的信实-教会五周年`
- Source PDF SHA-256：`466e00df97c491cb39c2c5c6dee9e88bd01e706e590cb38f65f0ba72ecbc0c6`
- Frozen Chinese candidate / official Chinese SHA-256：`c7f3ac26325fdd4f6d5325bd0932029cf8b6ec8ffb6527e9a38b57cd33add056`
- English source SHA-256：`ddfd5b499cfc9ad807571719053df90dc8644b088c794323599e2e90fc280eaf`
- Presentation artifact SHA-256：`20d42ec56d3f29b2c26246c360d83ff9783e192b32eede8dcb3bfec81525280b`
- Website publication package SHA-256：`e91c4a4badf08415f146bcbcd4850803c05e53f77fdfdd25a113169e06e77a6b`

## Fidelity / producer gates

- Source extraction：PDF 8/8 pages source-integrity PASS；英文来源边界审核 PASS。
- Project Bible：11/11 引文出现 PASS；18 条经文记录。
- Translation fidelity Attempt 1：FAIL，永久保留历史；Attempt 2：3/3 配对记录 Complete，PASS。
- Source Coverage E1：3/3 records PASS。
- Presentation validator fix Attempt 1：FAIL，永久保留；Attempt 2：10/10 PASS。
- Presentation R3：PASS；R4 因 Markdown rendered list 结构修复后，prepublish 与 presentation 两道结构 Gate 均 PASS。
- Prepublish generator alias fix 独立审核：10/10 PASS，报告 SHA-256 `98361bc0c5ece3bea3f3efb9c8bdaa810ab95d554d8b32c7fa1668978fba0041`。
- Publication package builder alias fix 独立审核：10/10 PASS，报告 SHA-256 `a31d948deaf67e6a8a6b15e0daf1d25265db467165c486d3e32e3d12083dcfa5`。
- Website consumer candidate alias fix 独立审核：10/10 PASS、0 FAIL、0 BLOCKED；报告 SHA-256 `f27a25f8b837ac342c37cb6c82b8f94b950df1ec2ba3251f6312c0d405a729f9`。

## Website consumer remediation 与实际发布

- Consumer alias 修复整合到 Website canonical；只允许 Owner task-local candidate path 与 Website official copy path 不同，SHA-256 identity 约束保持不变；Website 不读取 Owner candidate path。
- 后续 dry-run 发现 importer 未识别标题格式“诗篇77篇10节到15节”，导致正文辅助经文被误判为主经文冲突。已在 `scripts/import_sermons.py` 增加该格式解析，并在 `scripts/tests/test_import_sermons_scripture_parser.py` 增加正向及冲突回归测试。真正经文冲突仍 fail-closed。
- 实际 v1.3 package validator：6/6 checks PASS，errors=[]。
- Canonical consumer dry-run：PASS；目标单一 source folder、标题、主经文、speaker、slug、presentation Gate 全部正确。
- Canonical consumer publish：PASS，导入 1 篇，Skipped 0。
- 正式文件：
  - `src/content/posts/2026-11-29-诗篇-77-10-15｜记念神的信实-教会五周年.md`
  - `data/processed/整理后的讲道文章/2026-11-29-诗篇-77-10-15｜记念神的信实-教会五周年.md`
- articleId 工具回读：313 篇文章，0 篇需要补充 ID，0 个 processed mirror 需要同步。
- Python 全套：353/353 PASS；parser focused：11/11 PASS。
- `py_compile`、`git diff --check`：PASS。
- Knowledge Layer：313 posts，0 errors，0 warnings。
- Tag Pipeline：27/27 PASS。
- Astro build：357 pages PASS。

## NAS append-only archive

- 已先执行 RonnieCross NAS entrypoint probe：archive symlink target 精确匹配 `/Volumes/share/教会讲道`，挂载存在且可访问。
- 归档目录：`/Volumes/share/教会讲道/20261129_诗篇77:10-15_记念神的信实（教会五周年）_Patrick`
- append-only archive 完成：3 个文件，726,053 bytes；归档脚本逐文件 SHA-256 和总字节数校验均 PASS。
- 原始 `data/raw/` 保留，不移动、不覆盖。
- v1.3 package 内的 `archive_status=pending` 是冻结 package 原值，不回写破坏 package identity；实际归档完成事实由本结果记录证明。

## 通知

- `notification_policy=manual_authorization_required`。
- 未发送邮件或订阅通知；本轮邮件保持关闭。

## 尚待闭合

- Website canonical changes / article / package / processed copy / task evidence 精确 Git commit。
- Push 到 GitHub main。
- Cloudflare Pages 自动部署。
- 线上 `/deployment.json`、文章正文、RSS、Sitemap 验收。
- 完成后更新本文件与 Website STATUS/current task 的线上发布提交和 deployment ID，最终状态改为 `PUBLISHED_ONLINE_VERIFIED / RELEASE_CLOSED`。
