# Website 本地历史分支引用清理

日期：2026-12-07
Owner：Website
ROLE：MASTER_CONTROL
target root：`/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目`
canonical branch：`main`

## 最初需求与目标
用户要求完成 RonnieCross 五仓库工作树盘点，并清理已无当前用途的历史本地分支引用，避免历史引用长期堆积。

## 本计划如何直接服务最初目标
Website 现有 16 条非主分支。经 fresh-read，除活动 Read-Aloud worktree 外，其余 15 条均不再被 worktree checkout；其中 11 条已合并无独有提交，另 4 条的独有提交已由 canonical 当前内容取代。清理这些本地 refs 可将 Website 留存引用收敛到唯一活动 worktree 分支。

## 本轮目标价值 Gate
- FINAL_GOAL：完成五仓库 worktree / local branch-ref inventory cleanup。
- CURRENT_UNIQUE_BLOCKER：Website 15 条非主分支引用仍保留，部分已有明确 archive/closure 或被后续版本取代。
- WORTH_CONTINUING：是；逐条验证后退休无当前依赖的 local refs，直接完成用户要求的历史清理。
- SCOPE_DRIFT_CHECK：PASS；只处理本地 Git branch refs 和对应 Owner 文档，不改业务实现。
- OVERBUILDING_CHECK：PASS；不新增管理工具、daemon、registry 或自动清理机制。
- OWNER_BOUNDARY_CHECK：PASS；仅操作 Website Owner canonical repo。
- MINIMAL_REUSE_CHECK：PASS；使用现有 task/archive、Git branch/worktree 与 Owner 状态文件。
- DECISION：CONTINUE
- 过度建设检查：PASS_MINIMAL_AND_ALIGNED

## 精确授权绑定
- target root：本文件顶部 exact path。
- task/role：`20261207-local-branch-ref-cleanup / MASTER_CONTROL`。
- bounded write-set：
  - `docs/tasks/20261207-local-branch-ref-cleanup/**`
  - `docs/tasks/article-read-aloud-phase0-20261007/MASTER_CLOSURE_ADDENDUM.md`
  - `docs/tasks/current.md`
  - `STATUS.md`
  - 以下 15 条本地 `refs/heads/*`：
    1. `archive/website-pre-v12-p3-dirty-main-20260902`
    2. `fix/v13-byte-identical-candidate-alias-20261129`
    3. `task/article-read-aloud-phase0-20261007`
    4. `task/how-can-david-fidelity-correction-20260829`
    5. `task/preserve-governance-dirty-20261115`
    6. `task/read-aloud-listening-repairs-isolation-20261108`
    7. `task/realtime-staging-test-isolation-20261108`
    8. `task/scripture-verse-number-display-rule-20260829`
    9. `task/share-how-can-david-20260829`
    10. `task/stage-f-production-cutover-status`
    11. `task/stage-f-release-status`
    12. `task/unified-share-sermon-publication-stage-a-20261116`
    13. `task/website-git-v12-p3-local`
    14. `task/website-v13-owner-gate-consumer-20261127`
    15. `task/website-v13-owner-gate-consumer-integration-20261129`
- operation class：Owner-local documentation write + exact local branch-ref retirement。
- 用户于 2026-12-07 批准继续完成本次盘点与清理；本轮仅清理本地 refs，不删除远端 refs。

## 最小必要范围
1. Master-accept Phase 0 已通过的 intake/handoff，并将其旧 `REPOSITORY_CLOSURE=OPEN` 作为原执行时点历史保留。
2. 对 15 条目标 refs 重新核对 SHA、canonical ancestry、worktree checkout、远端同名 refs、现存任务/归档证据。
3. 对 4 条 superseded unique-commit 分支，将 exact commit series 以 `git format-patch` 保存到本任务 `archive-patches/`，记录 SHA-256 后退休 local refs。
4. 对 11 条已合并、无 unique commits 的 refs 使用 `git branch -d --` 退休。
5. 删除后验证 refs 不存在、canonical HEAD 不变、worktree list 不变、远端 refs 未变。

## 明确非目标
- 不删除任何远端 branch refs。
- 不触碰活动 worktree `个人网页项目-read-aloud-new-post-automation-20261011`。
- 不执行 fetch、prune、merge、rebase、reset、clean、stash。
- 不修改业务代码、文章、部署、邮件、NAS 或 TTS。
- COMMIT 与 PUSH 为独立 Gate；用户于 2026-12-07 后续明确授权对本任务精确文档 write-set 分别执行 commit 与 push。不得扩大到其他文件、远端 refs 或业务内容。

## 停止条件
若 exact SHA、ancestor、worktree 绑定、patch archive SHA 或远端 baseline 任一不匹配，立即停止该 ref，不扩大删除范围。
