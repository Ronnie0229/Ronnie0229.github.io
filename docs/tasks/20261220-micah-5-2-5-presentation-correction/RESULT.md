# 《弥迦书 5:2–5｜君王降生》已发布文章排版修复结果

- 状态：PUBLISHED / DEPLOYMENT_VERIFIED / PASS_WITH_BUILD_WARNING
- 文章：post-dc00b96869497bfc
- URL：https://ronniecross.com/posts/2026-12-20-%E5%BC%A5%E8%BF%A6%E4%B9%A6-5-2-5%E5%90%9B%E7%8E%8B%E9%99%8D%E7%94%9F/
- 修复 commit：c31c588ecb7bb778f077ee3cc08496104f0715f5
- Cloudflare deployment：commit 精确匹配 c31c588ecb7bb778f077ee3cc08496104f0715f5，builtAt=2026-12-20T02:38:41.417Z
- Runtime release receipt：VERIFIED；validate_previous_release 返回 PREVIOUS_RELEASE_PASS。

## 问题与修复

以英文原始 PDF 第 1–7 页的真实段落布局为基准，逐段检查中文发布稿。正文只到“让我们一起祷告。”为止，后续 outline 不纳入文章。

1. 修复 TXT 视觉行宽换行被当成 Markdown 段落内容的问题：同一英文段落内的中文硬换行合并，不在汉字之间插入空格；英文原稿的真实段落边界保留为空行。
2. 重新核对经文引用块与引导语的段落结构，弥迦书 5:2–5、马太福音 2:5–6、马太福音 11:28–30、弥迦书 5:4–5、约翰福音 10:11 的引文/经文编号按原稿段落组织。
3. 三点列表保持为真正的有序列表，第三项之后增加段落分隔，使“当你认识我们的神……”成为独立段落。
4. 修复“普通的村民”被硬换行拆开、句号后“天哪”之前多余空格。
5. 移除弥迦书 5:2–5 经文块不必要的包围引号，以及马太福音 11:28–30 末尾不配对的双引号。其他引语保持原有归属与配对。
6. 保留原发布日期和发布时间；未改变翻译正文 proposition、句意或段落顺序。

## 完整性核验

- Website post 与 processed mirror SHA-256 完全一致：20dd1a0e7800cbc033dfbe49b8a9286286a1f4ef158b774b6bdf35d4e7cd2dff。
- 与原 Git 正文做去空白字符级对照，除明确批准删除的经文包围引号与马太福音 11:28–30 多余结束引号外，正文字符完全一致。
- 构建后 HTML 与线上 HTML 均为 83 个正文段落，最长段落 169 字符；三点列表渲染为 3 个 li，总结段落独立，祷告结尾保留。
- 中文字符间空格、中文标点后多余空格检索均无匹配；“村 民”、错误的弥迦书结束引号、马太福音 11:28–30 多余引号均不存在。
- 线上文章 HTTP 200；标题/身份标记命中；RSS 与 Sitemap 均包含 canonical URL。

## 测试与部署

- npm run check:knowledge：319 posts，0 errors，0 warnings。
- npm run check:tags：27/27 PASS。
- node --test scripts/tests/test_notify_deployed_posts.mjs：5/5 PASS。
- node --test scripts/tests/test_sermon_presentation_gate.mjs：22/22 PASS（其中 FAIL fixture 是预期负例，测试整体通过）。
- git diff --check：PASS。
- npm run build：exit 0，366 pages；但输出 1 条 Astro glob-loader Duplicate id warning，指向本篇 slug。页面正常生成并线上核验。该 warning 尚未查明，不能称为 warning-free build，应另行定位。
- GitHub Actions run 50571381748 / job 156043886949：SUCCESS；日志明确 No changed published posts were found in this push.，邮件发送数 0。此次是既有文章修改，不是新文章发布，没有重复发送通知。
- 本地曾运行 test_email_workflow_protection.mjs 与 notifier 测试组合，出现 10/11，其中 1 项来自工作区内既有未提交的 Share importer / notificationPolicy 断言不一致；这些文件没有纳入本次 commit。推送后的 GitHub workflow 对已提交版本运行 email protection 5/5 PASS。

## 2026-12-20 后续复核：Duplicate ID 与通知策略遗留改动

### Astro Duplicate ID warning

- 保留首次发布构建出现 1 条 `glob-loader Duplicate id` warning 的历史记录，不追溯改写首次结果。
- 对当前源码目录进行核对，`src/content/posts/` 中《弥迦书 5:2–5｜君王降生》只有一个 Markdown 源文件；未发现第二份同 slug 源文件。
- 随后连续执行两次 `npm run build`，均 exit 0、生成 366 pages，均未再出现 Duplicate ID warning。
- 当前结论：`PASS / WARNING_NOT_REPRODUCED`。现有证据支持 warning 属于一次性/缓存状态异常的可能性，但未能还原当时的重复索引，因此不把推测写成已证实根因；如果未来复现，按 §7 检查 `.astro` 内容缓存并保留首次日志。

### Share importer / notificationPolicy 遗留改动

- 逐项复核了 package consumer → content workflow → Sermon/Share importer → frontmatter → notifier 的策略传递。当前实现已把 v1.3 package 的 `notification_policy` 传到两类 importer；Share importer 实际会写入 `notificationPolicy`。
- 原 10/11 测试失败不是 importer 漏写字段，而是保护测试的正则仍按 `args.notification_policy` 旧写法匹配；实际实现使用 `getattr(args, "notification_policy", "normal_first_publish")`。修正断言，并在 Share importer 写入测试中增加对生成 frontmatter 的真实检查。
- notifier 在等待部署/调用邮件服务前读取 frontmatter：`suppress` 会被排除；未知策略或缺少 frontmatter fail closed；历史文章未设置字段时按 `normal_first_publish` 兼容。
- 本轮未触发真实邮件、未执行 workflow dispatch，也未更改现有文章 frontmatter。

### 本轮验证

- `node --test scripts/tests/test_email_workflow_protection.mjs scripts/tests/test_notify_deployed_posts.mjs`：11/11 PASS。
- `python3 -m unittest scripts.tests.test_import_share_presentation`：44/44 PASS。
- `python3 -m unittest scripts.tests.test_content_workflow_v13_share`：13/13 PASS。
- `python3 -m unittest scripts.tests.test_consume_publication_package_v13 scripts.tests.test_validate_publication_package_v13`：40/40 PASS。
- `python3 -m unittest scripts.tests.test_tag_pipeline`：15/15 PASS。
- `node --test scripts/test-notify-email-retries.mjs`：1/1 PASS。
- `python3 -m unittest scripts.tests.test_consume_publication_package scripts.tests.test_content_workflow_share_ingest scripts.tests.test_write_publication_result`：12/12 PASS。
- `python3 -m unittest scripts.tests.test_import_sermons_scripture_parser`：11/11 PASS。
- `python3 -m unittest discover -s scripts/tests` 曾尝试执行，但整体命令超过当前执行时限，未取得完整套件结果；以上列出的定向回归均单独完成并通过。
- `npm run check:knowledge`：319 posts，0 errors，0 warnings；`npm run check:tags`：27/27 PASS；`git diff --check`：PASS。
- 两次后续 build 均 366 pages、无 Duplicate ID warning。
- 以上均为本地验证；未 commit、未 push、未部署。原有 Share importer / notification 工作区改动全部保留，未做清理或重置。

## 边界与后续

- 本次只提交 Website post 与 processed mirror 两个文件；未修改 Sermon Owner 的冻结候选稿、独立审核结果、原始 PDF、NAS、R2、音频或邮件执行器。
- 工作区其他已有未提交改动保持原样，未混入本次 commit。
- 根因显示 Presentation 产物的行级记录不足以表达原 PDF 段落边界。后续若修复上游 Presentation 生成器，应另立任务并在 Owner 工作区按其 authority 处理；本次 Website 修复不冒充上游治理已完成。
- 未解决项：Astro duplicate-id warning 的来源需独立定位；它不影响本次页面已部署与线上正文核验，但当前 build 不属于零警告 PASS。
