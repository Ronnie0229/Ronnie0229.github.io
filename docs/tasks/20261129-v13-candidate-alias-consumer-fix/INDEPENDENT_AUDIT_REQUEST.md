# INDEPENDENT AUDIT REQUEST — v1.3 frozen-candidate alias consumer compatibility

角色：`INDEPENDENT_AUDITOR`，不是 MASTER_CONTROL，不是修复者。

## 唯一审核对象

Worktree：
`/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目-consumer-alias-fix-20261129`

Branch：`fix/v13-byte-identical-candidate-alias-20261129`

Base HEAD：`230b3cf3516bc6721ab231123aa4a0f35407a82c`

只审核以下两个文件及本次增量行为：

1. `scripts/publication_contract_invariants.py`
   - 冻结 SHA-256：`a4dbd1533c6feb3730a57789c18ea3301ca40b77b6323c528594d2bce2ea3ee5`
2. `scripts/tests/test_unified_publication_contract_stage_a.py`
   - 冻结 SHA-256：`0e4a0817b7360200e6acb3a54c7438aabb4b8d89c9277949349b74e8034c4ba7`

实际消费测试 package（只读）：
`/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目/data/publication-packages/20261129-sermon-psalm77-5year-anniversary-canonical-r1/website-publication-package.v1.3.json`

Package SHA-256：
`e91c4a4badf08415f146bcbcd4850803c05e53f77fdfdd25a113169e06e77a6b`

Website official Chinese SHA-256：
`c7f3ac26325fdd4f6d5325bd0932029cf8b6ec8ffb6527e9a38b57cd33add056`

Presentation manifest SHA-256：
`f818599a8441216f235fef6a43bfb43ab72f3bdd49d8525c691d9f5be5ecd5a0`

## 固定审核分母：10 项

1. **Scope**：工作区 root、branch、base HEAD 正确；变更严格限于两个指定文件。
2. **Alias semantics**：Owner manifest candidate path 与 Website official copy path 可不同；二者必须是非空字符串。
3. **SHA identity**：manifest candidate SHA、package official_chinese SHA、package presentation candidate SHA 三者仍必须相等；任一不一致都必须拒绝。
4. **Path boundary**：Website package official_chinese 路径仍由 consumer validator 的 content-root containment 规则解析；不能允许路径逃逸 content root。
5. **No Owner-path read**：Website consumer 不解析、不读取 manifest candidate path 指向的 Owner-local 文件；该字段只保留来源定位。
6. **Other invariants**：artifact path/SHA、content_type、profile、record_count、record_order_sha256、pair_set_sha256 的现有绑定检查不变。
7. **Positive regression**：新增 byte-identical alias 测试确实覆盖 candidate/official 两条不同路径且 SHA 相同的场景。
8. **Negative regression**：空 candidate path 拒绝；SHA mismatch 和已有其他负向测试继续拒绝。
9. **Test evidence**：focused Stage A 12/12 PASS；全套 `scripts/tests` 351/351 PASS；`git diff --check` PASS。可在该 worktree 只读复跑。Node dependencies 已通过 `npm ci` 安装；不执行依赖升级。
10. **Actual package validation**：用此 worktree validator 对上述 canonical Website package 只读验证；应得到 `pass=true`、所有六个检查为 true、errors 为空。不要执行 consumer publish 或任何写操作。

## 禁止事项

- 不修改代码、测试、任务文件、package、manifest、候选稿、raw source 或 Website canonical。
- 不运行 `consume_publication_package.py --mode publish`。
- 不执行导入、部署、Git staging/commit/push/merge、NAS、邮件或通知。
- 不读取/修改 NAS。
- 不将 npm audit findings 当作本次代码回归，也不修复依赖。
- 审核结果只写入本目录指定的 `INDEPENDENT_AUDIT_RESULT.md`。

## 结果格式

- 固定分母 10 项逐项 PASS / FAIL / BLOCKED。
- 明确总体结论与任何偏差。
- 报告完整 readback、SHA-256。
- 若任一项 FAIL/BLOCKED，停止并交回 OWNER；不得自行修复。
- 10/10 PASS 后停止，交回 MASTER_CONTROL 继续 canonical integration 与 publication。
