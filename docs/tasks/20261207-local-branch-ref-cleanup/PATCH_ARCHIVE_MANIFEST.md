# Website Unique Commit Patch Archive Manifest

所有 patch 在对应 branch ref 删除前生成；逐个通过 `git apply --stat` 语法解析验证。文件未应用到工作树。SHA-256 为写入后的现场 readback。

| Source branch | Unique commits | Archive file | Bytes | SHA-256 |
|---|---:|---|---:|---|
| `task/preserve-governance-dirty-20261115` | 1 | `archive-patches/website-preserve-governance.patch` | 6,808 | `dc330a41ceb8050dafc40f4e9ca46279b29499668fddf754b80a3903eb377940` |
| `task/stage-f-release-status` | 1 | `archive-patches/website-stage-f-release-status.patch` | 15,290 | `b6de82d4aed98ccd14f93480c5ee02b3aceae5c5aa350d3360ae567e118266c0` |
| `task/website-git-v12-p3-local` | 4 | `archive-patches/website-git-v12-p3-local.patch` | 157,023 | `a052c93d78d4e758a3ba1cc8810964d2e0ac717bd30a6d72e686f0a112fb4798` |
| `task/unified-share-sermon-publication-stage-a-20261116` | 1 | `archive-patches/website-unified-share-stage-a.patch` | 15,230 | `07d8c785bc78ab78c2379cc886dd65ae22d7adcc75648f62ff2d7aa560fd59f5` |

共 4 个 branch、7 个 commits、194,351 bytes。Patch 的 `From <commit>` 行保留原始 commit identity、author、date、subject 与完整 diff。
