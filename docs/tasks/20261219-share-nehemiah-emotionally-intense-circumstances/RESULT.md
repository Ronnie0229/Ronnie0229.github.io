# Share《尼希米如何教导我们应对令人情绪激荡的处境》发布结果

Task ID: `20261219-share-nehemiah-emotionally-intense-circumstances`

## 最终发布状态

- Website 内容发布：`PUBLISHED`
- Production deployment：`DEPLOYMENT_VERIFIED`
- 标准首次发布通知：`NOTIFICATION_SENT`
- Article content commit：`15318545ae6dd185a53e52d91fac3bb64b54588c`
- Article ID：`post-e82635a984c56118`
- Canonical URL：<https://ronniecross.com/posts/2026-12-19-%E5%B0%BC%E5%B8%8C%E7%B1%B3%E5%A6%82%E4%BD%95%E6%95%99%E5%AF%BC%E6%88%91%E4%BB%AC%E5%BA%94%E5%AF%B9%E4%BB%A4%E4%BA%BA%E6%83%85%E7%BB%AA%E6%BF%80%E8%8D%A1%E7%9A%84%E5%A4%84%E5%A2%83/>

## Owner package / 翻译忠实度

- Current v1.3 package：Owner `tasks/current/20261219-share-nehemiah-emotionally-intense-circumstances/publication/website-publication-package.v1.3.publication-r3.json`
- Package SHA-256：`543c0adc272f26da0e1504633398211d878452fa54da11b625132a66f5766fe6`
- Package validator、schema、source identity、fidelity pair、archive semantics、Owner Gate binding：PASS。
- Fidelity disposition：`pass_by_max_audit_policy`。Attempt 1 / 2 / 3 的 FAIL chronology 全部保留；Attempt 3 的两项 findings（Record 9、26）按 max-audit policy 完成唯一 final repair；没有 Attempt 4，修复后未进行独立审核。因此不能表述为 `independently_verified`。
- Share archive：`not_applicable`。没有访问或写入 Sermon NAS archive。

## Website 导入与构建

- v1.3 formal consumer dry-run：PASS。
- Website formal import：PASS；source file SHA 与冻结中文候选一致。
- Presentation rendered-structure：PASS；51 paragraphs。导入后的 post 再次通过同一 profile validator。
- Astro build：PASS，生成 364 pages。
- Website Python tests：364/364 PASS。
- Owner/Sermon Python tests：227/227 PASS。
- 修复的两个 consumer blockers：
  1. Owner prepublish source path 原先使用项目内 `中文原稿/...`，与 Website canonical Share source selector 的 `data/raw/分享/<filename>` 契约不兼容。已修正 prepublish metadata、重建 package；export helper 现在从 Owner 中文原稿别名解析并强制核对 package-bound official Chinese SHA。
  2. 通用标签 `分享`、`灵命成长` 被 Website tag pipeline 拒绝。最终标签收敛为 `尼希米`、`情绪与信仰`、`祷告`。
- Export helper 增加 3 项回归测试；full suites 均通过。原始 dry-run findings 保留在 Owner task chronology。

## Git 与生产部署

- Article content commit `15318545...` 的精确 staging write-set：8 个文件（Website AGENTS、STATUS、current task index、maintenance workflow、Share 审计摘录、Share 目录 CSV、processed article、post）。Staged file list 与授权范围一致。
- 随后的 docs-only closure write-set：4 个文件（统一内容整理与发布流程、STATUS、docs/tasks/current、task RESULT）；commit `6432aa9f50829bf5c999ff0048cdb2a520c7b12d` 已 push，只更新工作流和结果文档、不修改文章正文。后续 chronology 修正 commit `0541668e091e67b98ff83a9bea96e5e6c58c38bf`、closure commits `32e99add70cac2ffe9c222c1c0ce1b3c5ab7c023` 与 `acb03b4786e4facf8cd8c2bfd26450b6a1406907` 也只修改文档，且触发 Cloudflare deployment。上述 docs-only pushes 均未触发 email workflow，未重复发送文章通知；文章内容保持不变。最后的 status-only commit `0044620200794290f84d407d1acc695976650be7` 未触发新 deployment；最新生产身份仍为 `acb03b4`，runtime receipt 已与其对齐。
- `git diff --cached --check`：PASS。
- Commit：`15318545ae6dd185a53e52d91fac3bb64b54588c`，message `publish: add Nehemiah emotional response share article`。
- Push：`origin/main` 成功。
- 首轮文章 production deployment 的 `/deployment.json` 精确匹配 `15318545ae6dd185a53e52d91fac3bb64b54588c`；builtAt `2026-12-19T14:35:31.397Z`。后续 docs-only closure、chronology 修正与状态更新 commits 触发过 Cloudflare deployment但未改变文章内容；最新 deployment 精确匹配 `acb03b4786e4facf8cd8c2bfd26450b6a1406907`，builtAt `2026-12-19T14:51:21.904Z`。最后 status-only commit `0044620200794290f84d407d1acc695976650be7` 未触发新 deployment。

## 线上验收

- Article page：HTTP 200。
- Canonical URL 与 Open Graph URL 指向本篇正式 URL。
- 正文检查：51 个 paragraph tags、4,481 rendered text characters；「他表达情绪，而不是压抑情绪」「尼希米的心与神相契」「惧怕之中的顺服」等中段内容均存在。
- Homepage、灵命成长分类、RSS、`sitemap.xml`、`search-index.json`：HTTP 200。
- Homepage / category / RSS / search index 均可找到文章标题；RSS 与 sitemap 包含本篇 canonical URL。
- 首次发布通知 workflow：GitHub Actions run `50499645220`，SUCCESS；1 post、2 recipients、2 success、0 failed、0 skipped。
- 本机 `verify_publication_release.py` 曾因 Python 3.13 本地 CA trust 缺失报 SSL certificate verify error。该工具失败作为环境 chronology 保留；随后使用系统 `curl` 对相同生产 URL、deployment.json、feeds 进行独立核验，均通过。

## Runtime successor receipt

- Article commit `15318545ae6dd185a53e52d91fac3bb64b54588c` 的 runtime receipt 按 publication lock 记录为 `ARTICLE / VERIFIED`，并绑定通知 run `50499645220` 的终态证据；该 ARTICLE receipt 已 byte-identical 归档至 `runtime/read-aloud/website-publication/history/last_website_release-ARTICLE-1531854-VERIFIED-pre-SITE_MAINTENANCE-acb03b4.json`，SHA-256 `e56cbe235ac2c04fee3b4a0fd4d985465de02fbd4bcedd3513f51e6f1d7faf0d`。
- 前一份 `SITE_MAINTENANCE / VERIFIED` receipt 已 byte-identical 归档至 `runtime/read-aloud/website-publication/history/last_website_release-SITE_MAINTENANCE-cbf3abb-pre-ARTICLE-1531854.json`，SHA-256 `f0df50234bf5cb2ebffa669ff01b64918b985b7ca04b8cae97f91cb71f8e929f`。Current runtime receipt 为 `SITE_MAINTENANCE / VERIFIED / NO_EMAIL / 0`，commit 精确绑定当前最新 production deployment；Article 与两份历史 successor receipts 均保留 byte-identical history。最新 commit SHA 以 runtime receipt 为准，避免在后续 docs-only deployment 后形成过期副本。
- 本机 `verify_previous_article` 的 GitHub CLI 查询报 `GITHUB_MAIL_QUERY_FAILED`（本机 gh 认证不可用）；已用 GitHub Actions connector 对最终 docs-only commit 查询，确认无 email workflow run，再按 lock protocol 完成相同的 NO_EMAIL/0 验证。
- 下一任务仍须 fresh-read 最新 deployment、canonical identity 与通知终态并执行 previous-release gate；当前轮自检不替代下一轮 preflight。

## Authorization / scope

- 用户于 2026-12-19 明确要求撤销 Website import/build 的单独授权边界，并指示本篇直接推进到发布收口结束。
- Exact-object Publication Fast Lane 已落盘到 Website `AGENTS.md`、`docs/workflows/website-maintenance-workflow.md` 与 `docs/统一内容整理与发布流程.md`。
- 该授权只覆盖本篇冻结 package 的标准发布链路；不覆盖无关文章、force-push、Cloudflare 配置变更、非标准手工邮件或 Share NAS archive。
