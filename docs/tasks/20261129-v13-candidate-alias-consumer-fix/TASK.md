# v1.3 frozen-candidate alias consumer compatibility

状态：`IMPLEMENTED / READY_FOR_INDEPENDENT_AUDIT`

## 目标

修复 Website v1.3 package consumer 将 Owner manifest 中 task-local frozen candidate 路径与 Website 内 byte-identical official Chinese publication copy 路径强制要求字符串相等的问题。

## Owner 授权与边界

用户已明确要求解决该问题并完成 Psalm 77 五周年讲道发布。此次代码修复仅限：

1. `scripts/publication_contract_invariants.py`
2. `scripts/tests/test_unified_publication_contract_stage_a.py`

不修改 v1.3 JSON Schema、package producer、manifest、paired package、候选稿、Owner Gate receipts 或 Website importer。Website consumer 不读取 Owner-local candidate 路径；仍由 Website 的 package validator 将 package official_chinese path 解析并限制在 content root 内，读取该 Website 文件并校验 SHA-256。manifest candidate path 仅要求为非空字符串，作为 Owner-side provenance locator 保留；身份一致性通过 manifest candidate SHA、package official_chinese SHA、package presentation candidate SHA 三者相等来约束。

## 实施

- 删除错误的 candidate path 与 official_chinese path 字符串相等检查。
- 新增 candidate path / official path 非空字符串检查。
- 保留所有 candidate SHA、presentation SHA、artifact、content_type、profile、record identity 的既有绑定检查。
- 新增正向测试：Owner task-local candidate path 与 Website in-root official copy path 不同，但 SHA 相同时通过。
- 新增负向测试：manifest candidate path 缺失/空白时拒绝。

## 验证 chronology

- 初次全套测试在 worktree 尚未安装 Node dependencies 时失败：12 个测试受缺失 `@astrojs/markdown-remark` 影响；该结果是环境缺依赖，不是代码行为回归，保留记录。
- 在隔离 worktree 执行 `npm ci` 后，`python3 -m unittest discover -s scripts/tests`：351/351 PASS。
- focused Stage A：12/12 PASS。
- `git diff --check`：PASS。
- 使用修复后的 worktree validator 对 canonical Website 中的实际 Psalm 77 v1.3 package 执行只读验证：PASS；schema、five identity paths、translation fidelity pair、archive semantics、Owner Gate binding 均 PASS。
- 初次 consumer dry-run 在隔离 worktree 执行时，因 consumer 的 source-folder resolver 将 relative folder 锚定到 worktree 自身，而实际 raw folder 位于 canonical Website，返回 source-folder-not-found。该结果不是 package validation failure；正式 consumer dry-run 必须在 canonical Website 集成修复后执行。
- `npm ci` 报告 13 项现有依赖审计风险（1 low、11 high、1 critical）；本任务未执行 npm audit fix，也未修改依赖版本。

## 冻结身份

- Worktree：`/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目-consumer-alias-fix-20261129`
- Branch：`fix/v13-byte-identical-candidate-alias-20261129`
- Base HEAD：`230b3cf3516bc6721ab231123aa4a0f35407a82c`
- `scripts/publication_contract_invariants.py` SHA-256：`a4dbd1533c6feb3730a57789c18ea3301ca40b77b6323c528594d2bce2ea3ee5`
- `scripts/tests/test_unified_publication_contract_stage_a.py` SHA-256：`0e4a0817b7360200e6acb3a54c7438aabb4b8d89c9277949349b74e8034c4ba7`
- 实际 package SHA-256：`e91c4a4badf08415f146bcbcd4850803c05e53f77fdfdd25a113169e06e77a6b`
- 实际 official Chinese SHA-256：`c7f3ac26325fdd4f6d5325bd0932029cf8b6ec8ffb6527e9a38b57cd33add056`
- 实际 presentation manifest SHA-256：`f818599a8441216f235fef6a43bfb43ab72f3bdd49d8525c691d9f5be5ecd5a0`

## 副作用边界

尚未修改 Website canonical；尚未执行 package import、publish、Git commit/push、Cloudflare deploy、NAS archive、邮件通知。邮件保持关闭。下一步必须先完成独立只读审核，PASS 后才将两项代码修改整合至 Website canonical，执行 canonical package dry-run 和 publish gate。
