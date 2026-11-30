# Website 三棵已吸收来源工作树退休审批记录

日期：2026-11-29
Owner：Website
Canonical：`/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目`
Canonical branch：`main`
Canonical HEAD（审批时）：`c17b09d1bd31edec61287dde33e7bd0f4053786a`

## 审批结论

`RETIREMENT_REVIEW_PASS / EVIDENCE_RETAINED / NO_UNIQUE_COMMITS`

本记录记录三棵已吸收实现来源工作树的逐棵退休审批与后续实际执行。退休删除本地工作树目录及其未提交工作副本；Owner 已另行明确授权 exact-path 删除。来源分支不删除。

## 逐棵核验

| 工作树 exact path | branch | source HEAD | dirty paths | canonical 相对 source ahead/behind | 裁决 |
|---|---|---|---:|---:|---|
| `/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目-consumer-alias-fix-20261129` | `fix/v13-byte-identical-candidate-alias-20261129` | `230b3cf3516bc6721ab231123aa4a0f35407a82c` | 5 | 6 / 0 | PASS |
| `/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目-v13-owner-gate-consumer-20261127` | `task/website-v13-owner-gate-consumer-20261127` | `88007f5f85b5f1d157728dd8af470d39ad683f1c` | 12 | 10 / 0 | PASS |
| `/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目-v13-owner-gate-consumer-integration-20261129` | `task/website-v13-owner-gate-consumer-integration-20261129` | `e33c356c931d154f07fcf70174eb8fafb88b0294` | 45 | 8 / 0 | PASS |

- 三棵工作树全部重新打开，确认 exact root、branch 与 dirty path 清单。
- 5/5、12/12、45/45 路径已在此前的 Website reconciliation 记录中完成逐项归属；其中重复实现与 canonical 字节一致，唯一历史 task/audit/package 内容均已归档。
- Website 归档清单 `docs/tasks/20261129-worktree-evidence-reconciliation/ARCHIVE_SHA256_MANIFEST.txt` 本轮重新执行 `shasum -a 256 -c`：44/44 MATCH，0 mismatch。
- 三个 source branch 相对 canonical main 均为 0 unique commits；branch refs 将保留，不删除。

## 保留对象与停止边界

- 保留 Website canonical `main`，其当前 dirty state 不属于本次退休对象。
- 保留 Website Read-Aloud 活动 worktree：`个人网页项目-read-aloud-new-post-automation-20261011`。
- 不删除上述三个 source branch。
- 不执行 commit、push、merge、reset、clean、stash、部署、发布、邮件或 NAS 操作。
- 本次审批不包含 Sermon Owner 工作树。

## 最终执行状态

`RETIREMENT_EXECUTED / POSTCHECK_PASS`

## 实际退休执行与验证（2026-11-29）

Owner 已明确批准实际退休执行。通过 Website canonical `main` 执行三次独立 `git worktree remove --force <exact-path>`，每次 exit code 0：

- `个人网页项目-consumer-alias-fix-20261129` — removed。
- `个人网页项目-v13-owner-gate-consumer-20261127` — removed。
- `个人网页项目-v13-owner-gate-consumer-integration-20261129` — removed。

Post-check：
- `git worktree list --porcelain` 只剩 Website canonical 与 Read-Aloud 活动 worktree；两者均保留。
- 三个来源目录逐一检查均为 ABSENT。
- 三个来源 branch refs 仍存在，未删除。
- 归档清单本轮此前复验 44/44 SHA-256 MATCH。
- 未执行 commit、push、merge、部署、发布、邮件或 NAS 操作。

裁决：`WEBSITE_SOURCE_WORKTREES_RETIRED_3_OF_3 / ACTIVE_WORKTREE_PRESERVED / BRANCHES_RETAINED`。

最终状态以本文件“实际退休执行与验证”及 post-check 记录为准；三棵来源 worktree 已移除，三个来源 branch 保留。
