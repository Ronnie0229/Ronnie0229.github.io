# Website 本地分支引用处置清单

日期：2026-12-07
Canonical：`main` @ `09ca9d64843fe3453e4750b77f8a991988df8ba6`
目标：15 条 local refs；不包含活动 Read-Aloud branch。

## 删除前置证据与处置

| Local branch | Tip SHA | 相对 main | 远端 | 处置 |
|---|---|---:|---|---|
| `archive/website-pre-v12-p3-dirty-main-20260902` | `a72f499f67be090dc407f0185b8f9946bee80ea4` | 0 unique | 无 | `DELETE_MERGED_ARCHIVE_POINTER`；tip 已在 main |
| `fix/v13-byte-identical-candidate-alias-20261129` | `230b3cf3516bc6721ab231123aa4a0f35407a82c` | 0 unique | 无 | `DELETE_ARCHIVED_SOURCE_REF`；44/44 archive SHA 已核验 |
| `task/article-read-aloud-phase0-20261007` | `94605b5e337bbcfcb395d69d7fc53f0b729a0eca` | 0 unique | 同 SHA | `DELETE_AFTER_MASTER_CLOSURE`；见 Phase 0 MASTER_CLOSURE_ADDENDUM.md；远端保留 |
| `task/how-can-david-fidelity-correction-20260829` | `876745f03b2d8b10561dbfe11c8316632d287041` | 0 unique | 无 | `DELETE_MERGED_TASK_REF`；正文修复 commit 已在 main |
| `task/preserve-governance-dirty-20261115` | `fde9ebed8db69fb3970d8ac6318674685821d8ec` | 1 unique | 无 | `DELETE_SUPERSEDED_AFTER_PATCH_ARCHIVE`；当前 AGENTS/STATUS 已采用统一角色规则；patch SHA `dc330a41ceb8050dafc40f4e9ca46279b29499668fddf754b80a3903eb377940` |
| `task/read-aloud-listening-repairs-isolation-20261108` | `92832dd47466a05205c9c941b3c1d0687d15d939` | 0 unique | 无 | `DELETE_ARCHIVED_SOURCE_REF`；4 个来源文件已归档 |
| `task/realtime-staging-test-isolation-20261108` | `92832dd47466a05205c9c941b3c1d0687d15d939` | 0 unique | 无 | `DELETE_ARCHIVED_SOURCE_REF`；45 个来源文件已归档 |
| `task/scripture-verse-number-display-rule-20260829` | `baf3db5f18144752965c1a2365efe7097b4644f5` | 0 unique | 无 | `DELETE_MERGED_POLICY_REF`；政策修改已在 main |
| `task/share-how-can-david-20260829` | `7aac906f163eb0065c3eb5fa6ebc84a5f40d0f52` | 0 unique | 无 | `DELETE_COMPLETED_PUBLICATION_REF`；task 状态为 COMPLETE |
| `task/stage-f-production-cutover-status` | `a6194ee425810141b447cdcbff2f3f86f6374b5e` | 0 unique | 同 SHA | `DELETE_MERGED_LOCAL_REF`；远端保留 |
| `task/stage-f-release-status` | `e96327b00f9e3424a1ba0fa2f4f215fa5058dc70` | 1 unique | parent `6e3a4dd51d09c6e7300e540fca0037060587162a` | `DELETE_SUPERSEDED_AFTER_PATCH_ARCHIVE`；当前 main 保留 Stage F LIVE VERIFIED 最终状态；patch SHA `b6de82d4aed98ccd14f93480c5ee02b3aceae5c5aa350d3360ae567e118266c0`；远端保留 |
| `task/unified-share-sermon-publication-stage-a-20261116` | `ab1c7d9208f0fc4ee00e83578f19f3a4de4e85ad` | 1 unique | parent `5f8ac4c62e64b1deb7504719a6206c780ff89d75` | `DELETE_SUPERSEDED_AFTER_PATCH_ARCHIVE`；中间 BLOCKED 状态与后续部署 PASS 分开记录；patch SHA `07d8c785bc78ab78c2379cc886dd65ae22d7adcc75648f62ff2d7aa560fd59f5`；远端保留 |
| `task/website-git-v12-p3-local` | `0b7e6bca0fdf27cb8bbae97965496cbfbba935c1` | 4 unique | 无 | `DELETE_SUPERSEDED_AFTER_PATCH_ARCHIVE`；main 仍包含 v1.2 compatibility 与 fixed dry-run surface，当前实现更完整；4 commits patch SHA `a052c93d78d4e758a3ba1cc8810964d2e0ac717bd30a6d72e686f0a112fb4798` |
| `task/website-v13-owner-gate-consumer-20261127` | `88007f5f85b5f1d157728dd8af470d39ad683f1c` | 0 unique | 无 | `DELETE_ARCHIVED_SOURCE_REF`；原工作树已退休，source snapshots 已归档 |
| `task/website-v13-owner-gate-consumer-integration-20261129` | `e33c356c931d154f07fcf70174eb8fafb88b0294` | 0 unique | 无 | `DELETE_ARCHIVED_SOURCE_REF`；45/45 paths 已归属，44/44 archive SHA MATCH |

## 4 个 superseded unique-commit branch patch archive

| Branch | Commits | Patch |
|---|---:|---|
| `task/preserve-governance-dirty-20261115` | 1 | `archive-patches/website-preserve-governance.patch` |
| `task/stage-f-release-status` | 1 | `archive-patches/website-stage-f-release-status.patch` |
| `task/website-git-v12-p3-local` | 4 | `archive-patches/website-git-v12-p3-local.patch` |
| `task/unified-share-sermon-publication-stage-a-20261116` | 1 | `archive-patches/website-unified-share-stage-a.patch` |

所有 patch 均通过 `git apply --stat` 解析验证；SHA-256 与文件字节数在本任务结果中记录。共 7 个 unique commits 已转为可恢复 patch archive。

## 保留

- `task/article-read-aloud-new-post-automation-20261011`：唯一活动 worktree，保持原样。
- 不删除任何 remote refs；Website 远端 heads 保持原样。
