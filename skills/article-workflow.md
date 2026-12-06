# Article Workflow

## Purpose

This document is the operating workflow for another Codex account handling RonnieCross content. It covers two related but different tasks:

1. Publishing content to the RonnieCross website.
2. Rewriting or adapting source material into Chinese faith articles suitable for public reading.

When the user says “分享”, “讲道”, “整理发布”, or asks to publish material already placed in the intake folders, follow the unified Share/Sermon governance below. When the user asks for a blog/article draft or a personal reading/sharing adaptation, follow the article adaptation workflow. WeChat Official Account is not a publication channel for this project.

## Unified Share / Sermon governance

Use the same source/fidelity (when translation occurs)/Project Bible/presentation identity/package/Website rendering and import-safety gates for both content types. Share keeps its source article structure and does not inherit sermon-only outline or ending requirements. Sermon keeps Full Sermon Mode and its existing sermon-specific gates. The only business differences are intake path, fallback person (Ronnie author / Patrick speaker; explicit identity wins), and archive (Share `not_applicable` with no NAS archive access; Sermon protected append-only NAS archive).

The current production contract is `content-presentation/v1` + `website-publication-package/v1.3`. Stage F has been Master-accepted, released, deployed, and exercised by real Share and Sermon publications. All new content must use the v1.3 package-bound `publish-contract` route; exact-object Owner authorization and every independent quality gate remain mandatory. Never treat a legacy importer as a bypass or let legacy Ronnie/Patrick fallback override package-bound metadata.

## Required Reading

Before doing any content task, read these files in this repository:

- `AGENTS.md`
- `docs/codex-handoff-memory.md`
- `docs/统一内容整理与发布流程.md`
- `docs/content-style.md`
- `docs/content-publishing-error-prevention.md`

## Sermon Owner Reference And Website Consumption

- `docs/codex-handoff-memory.md` is historical handoff context only; when it differs from current workflow docs, frozen contracts, or actual CLI behavior, it must not override them.
- Sermon fidelity truth is owned by `讲道整理`, not by this website skill. Full Sermon Mode, E1, scripture/ending fidelity, audit/repair rounds, Attempt 3 final repair, and max-audit release semantics must be fresh-read from `../../讲道整理/docs/end-to-end-content-publishing-workflow.md §4.4.1/§4.4.2/§4.4.3`, `../../讲道整理/docs/translation-fidelity-quality-control.md`, and `../../讲道整理/docs/sermon-independent-audit-orchestration.md`.
- The current production route for both Share and Sermon is `website-publication-package/v1.3` + `content-presentation/v1`. New objects must use the package-bound `publish-contract` consumer; v1.0/v1.1/v1.2 and historical `sermon-presentation/v1` are compatibility paths only for identified historical/in-flight objects. Do not re-evaluate sermon fidelity inside the Website workflow.
- Website-owned checks remain local: package/identity/metadata validation, raw/processed/posts consistency, Markdown/rendering, TTS-friendly scripture display, frontmatter/SEO metadata, slug/articleId, build, Git, deploy, SEO, notification, and online verification.
- A website build, mirror check, SHA match, JSON validity, or display check is not a sermon fidelity verdict.
- When Sermon Owner rules change, do not copy the new business rules here. Re-check the Sermon canonical reference and current v1.3 consumer compatibility, plus v1.0/v1.1/v1.2 historical compatibility only where an identified legacy object requires it. Update only Website-owned consumer/display/publishing rules if required.

## Source Of Truth

- Canonical local development repository: `/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目`.
- GitHub is the durable code/content source of truth.
- NAS is for intake, raw material, and protected archive. Do not run Node, Astro, Git, or file watchers on NAS.
- Share intake: `\\RonnieNAS\tmp\分享`; Sermon intake: `\\RonnieNAS\tmp\讲道`.
- Protected Sermon archive: `/Volumes/share/教会讲道` on the Mac when mounted. Before inbox inspection or archive work, follow `../AGENTS.md` and the current NAS mount/entrypoint probe; do not assume an unmounted share is empty or report archive completion without a verified mount and exact receipt.

## Website Publishing Workflow

### Step 1: Inspect

Start with read-only checks:

- Check Git status in the formal local repository.
- Inspect the relevant NAS intake directory.
- Identify file names, sizes, dates, and whether the task is “分享” or “讲道”.

Do not move or edit files before this check.

### Step 2: Ingest Raw Material

Use the unified script when possible:

```shell
python scripts/content_workflow.py inspect share
python scripts/content_workflow.py ingest share
```

For sermons:

```shell
python scripts/content_workflow.py inspect sermon
python scripts/content_workflow.py ingest sermon --date YYYYMMDD --title "经文与标题" --speaker "讲员"
```

Rules:

- Move new sources into `data/raw/分享/` or `data/raw/教会讲道/`.
- Verify moves with SHA-256.
- After verified ingest, the intake folder should no longer contain processed files.
- Do not overwrite an existing raw file or folder.

### Step 3: Prepare Content

For share articles:

- Preserve the source’s main scripture anchor when clear.
- Clean OCR or formatting problems.
- Keep the article category normally as `灵命成长` unless the project has an explicit mapping.

For sermon material:

- Confirm date, scripture, title, and speaker.
- Extract PDF text into `*.extracted.txt`.
- Produce a final Chinese TXT.
- Preserve Markdown paragraph blank lines in the final Chinese TXT; do not compact the whole sermon into single-newline paragraphs.
- Remove production-only markers such as `[WD]`, `[SLIDE]`, `[slide]`, `[SLIDE - ...]`, `[TIMELINE SLIDE - ...]`, `[MAP]`, and `[PAGE ...]`. If the marker line has no正文, delete the line; if it prefixes real正文, keep the正文.
- Exclude `*.extracted.txt` from publishing; it is only a machine extraction aid.
- For translated Sermons, follow the current Sermon Owner fidelity authority and its release gate; `docs/content-style.md` is not a substitute for that authority. Use Website style rules only for Website-owned presentation/editorial concerns.

### Step 4: Archive Sermons

For Sermons only, verify the exact-object append-only archive required by the current Sermon publication task/package. Sermon archive ownership and execution follow the Sermon Owner's current authority; do not manually copy a second archive or duplicate an already completed transaction.

- The protected archive is append-only: never move, delete, overwrite, rename, or clean up existing files.
- Verify the exact archive receipt, file list/count, total bytes, and per-file SHA-256.
- If the archive is pending or its identity cannot be verified, do not mark the publication fully closed.

### Step 5: Publish

Stage F is enabled and the real v1.3 production path has been exercised. All new Share and Sermon objects must use the same package-bound command shape with the exact package and content root supplied by the current task. Before freezing the presentation artifact/package, execute the targeted preflight in `docs/content-publishing-error-prevention.md` §21 (source identity, Owner primary scripture, public scripture label, TOC/H2 numbering, rendered structure, metadata alignment). Attempt 05–08 are retained as historical FAIL chronology; their prevention rules are mandatory for the next publication:

```shell
python3 scripts/content_workflow.py publish-contract --contract <website-publication-package-v1.3.json> --schema contracts/website-publication-package-v1.3.schema.json --content-root <package-content-root> --mode plan
python3 scripts/content_workflow.py publish-contract --contract <website-publication-package-v1.3.json> --schema contracts/website-publication-package-v1.3.schema.json --content-root <package-content-root> --mode dry-run
```

Only after the exact frozen publication object has Owner authorization and every independent gate passes:

```shell
python3 scripts/content_workflow.py publish-contract --contract <website-publication-package-v1.3.json> --schema contracts/website-publication-package-v1.3.schema.json --content-root <package-content-root> --mode publish --allow-write
```

`--allow-write` is not Owner authorization. Never publish an unspecified or multi-object batch. Legacy `publish share|sermon` and direct importer commands are retained only for identified historical/in-flight compatibility; they are not the new-content route. The Website consumer validates the package, source/metadata identity, profile-specific presentation artifact, rendered structure, and archive boundary; it does not reissue Sermon fidelity or Project Bible approval.

For every object, inspect the generated `data/processed/` and `src/content/posts/` results, the article ID, import/report records, and the exact diff. Share must remain `archive_status=not_applicable` and must not touch the Sermon NAS archive. Sermon must have the exact append-only archive receipt required by its package/task.

### Step 6: Verify Locally

Run:

```shell
npm run build
```

If Astro shows a stale duplicate-content warning after deleted or renamed content, clear `.astro/data-store.json` and rebuild. This cache is local build state, not source content.

### Step 7: Commit, Push, Verify Online

Before commit:

- Use CodexPro `show_changes` (or the current authorized repository review interface) to inspect exact changed paths and diffs; do not use shell `git status` / `git diff` as a substitute for the controlled workspace review.
- Ensure only the intended category changed.
- Ensure import scripts did not delete unrelated posts or reports.
- Ensure the exact frozen v1.3 package and content root are bound to the intended single publication object; new content must use `publish-contract`, not legacy `--source-file` / `--folder` commands. Check `notification_policy`: first publication defaults to `normal_first_publish`; `suppress` requires an explicit task-local reason; `manual_authorization_required` is invalid for new v1.3 packages.
- Ensure `description` is a manual summary, not a body excerpt, template, or placeholder.
- Ensure Markdown paragraph blank lines are preserved in processed and posts, so the public article page renders separate paragraphs.
- Ensure `[WD]`, `[SLIDE]`, `[MAP]`, `[PAGE]`, and similar source-only markers are absent from the final body.
- Sermon frontmatter `date` always uses the current organization/publication date; never infer it from the historical sermon date, source filename, or PDF. For non-Sermon Share articles, preserve a publication date explicitly specified by the user according to the applicable Share rules.
- For sermons imported from the sermon-prep project, do not treat direct posts export as complete publishing until raw/source handoff, processed copy, articleId, build, online verification, and NAS archive status are all checked. NAS archive contents must be limited to the original source file, English source text, and final Chinese source text; do not archive prepublish MD, audit folders, website posts, or processed copies.
- For Sermon updates, verify the exact existing article identity and stable slug/path against the current Sermon registry and v1.3 package. Do not use legacy `--update-existing` commands for new v1.3 publication objects.
- Preserve and classify unrelated dirty/untracked paths; do not stage, modify, delete, stash, or clean them as part of this article's publication.

After push/deployment:

- Verify the final canonical article URL returns `200` (follow canonical redirects).
- Confirm `/deployment.json` identifies the exact release commit.
- Confirm the live page contains expected title, category, scripture, author/speaker, summary, and representative body text; check that internal speaker notes/slide prompts are absent.
- Confirm RSS and Sitemap return `200` and contain the new article exactly once.
- Verify notification as a separate release dimension. First publication of a new article uses `normal_first_publish`; exact-object publication authorization includes the existing notification trigger, which runs after the main push and waits for the matching Cloudflare deployment. Edits to already-published articles do not send a new-article email; important edits require separate exact Owner authorization. `suppress` is only for explicit special revisions. Never use `manual_authorization_required` in a new v1.3 package. Never cancel, skip, disable, rerun, resend, or alter recipients/triggers/retry/D1 behavior without Owner authorization for the exact run/action. If a run is pending or abnormal, preserve its ID/logs and report; distinguish workflow state from provider-confirmed delivery.

## Article Adaptation Workflow

Use this when the user asks for a blog/article draft or a personal reading/sharing adaptation rather than direct website publishing. WeChat Official Account is not a publication channel for this project.

### Default Output

Produce one best-fit version by default. Provide multiple versions only when the user explicitly requests alternatives or different tones.

### Step 1: Understand The Source

Identify:

- Main topic
- Scripture anchor
- Core argument
- Important examples
- Intended application
- Sensitive or easily misunderstood wording

### Step 2: Structure

Default structure:

1. 引言
2. 经文背景
3. 核心观察
4. 生命反思
5. 结尾呼应

### Step 3: Language

Shape the writing to be:

- Warm
- Clear
- Sincere
- Companionable
- Suitable for Chinese public reading
- Less argumentative unless the source itself requires direct confrontation

### Step 4: Safer Expression

When publishing context requires softer wording, consider replacements such as:

- “教会” -> “群体 / 信仰群体”
- “讲道” -> “分享 / 信息”
- “罪” -> “偏离 / 破碎 / 深处的问题”
- “悔改” -> “转向 / 重新回到正确方向”

Do not use these replacements mechanically. Preserve the theological meaning and scripture logic.

### Step 5: Output Format

Default output:

- Title
- Short summary if needed
- Body
- Subheadings
- Closing reflection

For a draft-only request, do not run build, commit, or push unless the user explicitly asks to publish.

## Non-Negotiable Rules

- Do not summarize when the user asks for translation.
- Do not convert sermon translation into a shorter sermon outline.
- Do not invent missing metadata.
- Do not assemble frontmatter tags outside the shared Tag Pipeline or bypass its fail-closed result.
- Do not change scripture meaning to make the text smoother.
- Do not delete, move, or overwrite NAS protected archive files.
- Do not touch unrelated untracked files.

## Publishing Error Prevention

Before any end-to-end website publishing task, read and follow:

```text
docs/content-publishing-error-prevention.md
```

Non-negotiable checks added after the 2026-06-21 sermon workflow:

- Do not publish from `*.extracted.txt`; create and inspect a final source-based Chinese TXT.
- For bilingual PDFs, state which source language is being followed and verify that the source-language extraction did not lose page-end lines.
- Manually check `description`, `scripture`, slug, `articleId`, `author`, `category`, `tags`, and `source` before build.
- Check paragraph blank lines, source-only marker cleanup, and user-specified `date` preservation before build.
- Check sermon NAS archive status and archive scope before commit; if it is pending, state that explicitly and do not mark the publishing workflow fully complete. Confirm the archive does not include prepublish MD, audit folders, website posts, or processed copies.
- If the importer rewrites older posts, restore unrelated old-post changes before commit.
- If a new post is missing from `dist` or Astro reports duplicate IDs after renames, clear `.astro` and rebuild.
- Verify live pages on `https://ronniecross.com/` and require title, category, scripture, author/speaker, summary, and body text to be present.
