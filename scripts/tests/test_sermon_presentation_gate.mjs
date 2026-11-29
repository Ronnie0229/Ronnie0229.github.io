import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import test from "node:test";

const projectRoot = path.resolve(import.meta.dirname, "../..");
const gate = path.join(projectRoot, "scripts/validate_sermon_presentation.mjs");
const fixtures = path.join(import.meta.dirname, "fixtures/sermon_presentation");

function runFixture(name, extraArgs = []) {
  const source = path.join(fixtures, name);
  const result = spawnSync(
    process.execPath,
    [gate, "--source", source, "--candidate-id", `fixture:${name}`, ...extraArgs],
    { cwd: projectRoot, encoding: "utf8" }
  );
  const output = result.stdout.trim() ? JSON.parse(result.stdout) : null;
  return { ...result, output };
}

function failedCheckIds(output) {
  return output.checks.filter((check) => check.status === "FAIL").map((check) => check.id);
}

test("PASS fixture binds source to rendered independent list blocks and mechanical ceiling", () => {
  const tempDir = fs.mkdtempSync(path.join(os.tmpdir(), "ronniecross-sermon-presentation-"));
  const renderedOutput = path.join(tempDir, "pass.html");
  try {
    const result = runFixture("pass.md", ["--rendered-output", renderedOutput]);
    assert.equal(result.status, 0, result.stderr || result.stdout);
    assert.equal(result.output.status, "SERMON_PRESENTATION_STRUCTURE_PASS");
    assert.equal(
      result.output.completion_ceiling,
      "publication_structure_ready"
    );
    assert.match(result.output.source.sha256, /^[a-f0-9]{64}$/);
    assert.match(result.output.rendered_html.sha256, /^[a-f0-9]{64}$/);
    assert.ok(result.output.checks.every((check) => check.status === "PASS"));

    const sections = Object.fromEntries(
      result.output.rendered_section_evidence.map((section) => [section.heading, section])
    );
    assert.equal(sections["三个重点"].renderedListItemCount, 3);
    assert.equal(sections["三个重点"].hasListBlock, true);
    assert.equal(sections["小组讨论"].renderedListItemCount, 2);
    assert.equal(sections["小组讨论"].hasListBlock, true);

    const html = fs.readFileSync(renderedOutput, "utf8");
    assert.match(html, /<ol>[\s\S]*<li>第一项：属于基督。<\/li>[\s\S]*<\/ol>/);
    assert.match(html, /<ul>[\s\S]*<li>我们如何理解“属于基督”？<\/li>[\s\S]*<\/ul>/);
  } finally {
    fs.rmSync(tempDir, { recursive: true, force: true });
  }
});


test("three-point outline requires matching visible H2 headings before publication", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "ronnie-outline-h2-"));
  const outline = "今天有三个值得注意的方面：\n\n1. 思考为什么（第1至2节）：为什么？\n2. 思考怎样做（第2至4节）：怎样做？\n3. 思考合一出于谁（第5节）：是谁？\n\n";
  try {
    const source = path.join(dir, "candidate.md");
    fs.writeFileSync(source, outline + "正文段落。\n", "utf8");
    const run = () => {
      const p = spawnSync(process.execPath,
        [gate, "--source", source, "--candidate-id", "outline-check"],
        {cwd: projectRoot, encoding: "utf8"});
      return {code:p.status, report:JSON.parse(p.stdout)};
    };
    const missing = run();
    assert.equal(missing.code, 1);
    assert.ok(failedCheckIds(missing.report).includes("three_point_outline_h2_presence"));
    assert.equal(missing.report.checks.find(x => x.id === "three_point_outline_h2_presence").failures.length, 3);
    fs.writeFileSync(source, outline +
      "## 思考为什么（第1至2节）：为什么？\n\n正文一。\n\n" +
      "## 思考怎样做（第2至4节）：怎样做？\n\n正文二。\n\n" +
      "## 思考合一出于谁（第5节）：是谁？\n\n正文三。\n", "utf8");
    const pass = run();
    assert.equal(pass.code, 0);
    assert.equal(pass.report.checks.find(x => x.id === "three_point_outline_h2_presence").status, "PASS");
  } finally {
    fs.rmSync(dir,{recursive:true,force:true});
  }
});

test("FAIL fixture blocks slide/page production residue", () => {
  const result = runFixture("fail-production-residue.md");
  assert.equal(result.status, 1);
  assert.equal(result.output.status, "SERMON_PRESENTATION_STRUCTURE_FAIL");
  assert.ok(failedCheckIds(result.output).includes("production_residue"));
});

test("FAIL fixture blocks scripture label without full-width colon", () => {
  const result = runFixture("fail-scripture-colon.md");
  assert.equal(result.status, 1);
  assert.ok(failedCheckIds(result.output).includes("scripture_label_fullwidth_colon"));
});

test("FAIL fixture blocks heading text that duplicates current ordered TOC numbering", () => {
  const result = runFixture("fail-toc-double-number.md");
  assert.equal(result.status, 1);
  assert.ok(failedCheckIds(result.output).includes("toc_heading_duplicate_numbering_risk"));
});

test("FAIL fixture proves plain source newlines do not establish itemized rendered blocks", () => {
  const result = runFixture("fail-source-newline-blocks.md");
  assert.equal(result.status, 1);
  assert.ok(failedCheckIds(result.output).includes("itemized_section_source_structure"));
  const section = result.output.rendered_section_evidence.find(
    (entry) => entry.heading === "三个重点"
  );
  assert.equal(section.sourceListItemCount, 0);
  assert.equal(section.hasListBlock, false);
  assert.equal(section.renderedListItemCount, 0);
});

test("FAIL fixture closes F-01 mixed list plus adjacent plain-text tail false-positive", () => {
  const result = runFixture("fail-mixed-list-plain-tail.md");
  assert.equal(result.status, 1);
  assert.equal(result.output.status, "SERMON_PRESENTATION_STRUCTURE_FAIL");
  assert.ok(failedCheckIds(result.output).includes("itemized_section_source_structure"));
  const section = result.output.rendered_section_evidence.find(
    (entry) => entry.heading === "三个重点"
  );
  assert.equal(section.sourceListItemCount, 2);
  assert.equal(section.nonBlankLineCount, 3);
  assert.equal(section.renderedListItemCount, 2);
  assert.equal(section.unstructuredInlineTails.length, 1);
  assert.equal(section.unstructuredInlineTails[0].text, "第三项");
});

test("FAIL fixture blocks consecutive Chinese visual numbering that is not Markdown list syntax", () => {
  const result = runFixture("fail-pseudo-ordered-list-lines.md");
  assert.equal(result.status, 1);
  assert.equal(result.output.status, "SERMON_PRESENTATION_STRUCTURE_FAIL");
  assert.ok(failedCheckIds(result.output).includes("pseudo_ordered_list_requires_markdown_list"));
});

test("FAIL fixture blocks multiple Chinese visual-number items collapsed on one source line", () => {
  const result = runFixture("fail-pseudo-ordered-list-inline.md");
  assert.equal(result.status, 1);
  assert.equal(result.output.status, "SERMON_PRESENTATION_STRUCTURE_FAIL");
  assert.ok(failedCheckIds(result.output).includes("pseudo_ordered_list_requires_markdown_list"));
});

test("FAIL fixture blocks Chinese dunhao numbering that is not CommonMark ordered-list syntax", () => {
  const result = runFixture("fail-pseudo-ordered-list-dunhao.md");
  assert.equal(result.status, 1);
  assert.equal(result.output.status, "SERMON_PRESENTATION_STRUCTURE_FAIL");
  assert.ok(failedCheckIds(result.output).includes("pseudo_ordered_list_requires_markdown_list"));
});

test("FAIL fixture blocks WAKACHIAI helper text in the public small-group heading", () => {
  const result = runFixture("fail-wakachiai-heading.md");
  assert.equal(result.status, 1);
  assert.equal(result.output.status, "SERMON_PRESENTATION_STRUCTURE_FAIL");
  assert.ok(failedCheckIds(result.output).includes("small_group_heading_public_label"));
});

test("PASS incident fixture renders the three questions as li blocks and keeps exact Chinese small-group heading", () => {
  const tempDir = fs.mkdtempSync(path.join(os.tmpdir(), "ronniecross-sermon-incident-"));
  const renderedOutput = path.join(tempDir, "incident.html");
  try {
    const result = runFixture("pass-incident-list-and-small-group.md", [
      "--rendered-output",
      renderedOutput
    ]);
    assert.equal(result.status, 0, result.stderr || result.stdout);
    assert.equal(result.output.status, "SERMON_PRESENTATION_STRUCTURE_PASS");
    const html = fs.readFileSync(renderedOutput, "utf8");
    assert.match(
      html,
      /<ol>[\s\S]*<li>什么是真正的爱？<\/li>[\s\S]*<li>我们怎样分辨？<\/li>[\s\S]*<li>结果是什么？——纯洁。<\/li>[\s\S]*<\/ol>/
    );
    assert.match(html, /<h2[^>]*>小组分享<\/h2>/);
    assert.doesNotMatch(html, /WAKACHIAI/i);
  } finally {
    fs.rmSync(tempDir, { recursive: true, force: true });
  }
});

test("PASS fixture does not misclassify blank-line-separated transition or ordinary prose", () => {
  const result = runFixture("pass-itemized-with-transition.md");
  assert.equal(result.status, 0, result.stderr || result.stdout);
  assert.equal(result.output.status, "SERMON_PRESENTATION_STRUCTURE_PASS");
  const section = result.output.rendered_section_evidence.find(
    (entry) => entry.heading === "三个重点"
  );
  assert.equal(section.sourceListItemCount, 3);
  assert.equal(section.renderedListItemCount, 3);
  assert.deepEqual(section.unstructuredInlineTails, []);
});

test("FAIL incident fixture blocks long sermon collapsed to one paragraph", () => {
  const result = runFixture("fail-paragraph-collapse.md");
  assert.equal(result.status, 1);
  assert.equal(result.output.status, "SERMON_PRESENTATION_STRUCTURE_FAIL");
  assert.ok(failedCheckIds(result.output).includes("paragraph_collapse_guard"));
  assert.ok(failedCheckIds(result.output).includes("rendered_block_density"));
  assert.equal(result.output.rendered_structure_metrics.rendered_paragraph_count, 1);
});

test("PASS structural fixture keeps long-form content as multiple rendered blocks and headings", () => {
  const result = runFixture("pass-long-structured.md");
  assert.equal(result.status, 0, result.stderr || result.stdout);
  assert.equal(result.output.status, "SERMON_PRESENTATION_STRUCTURE_PASS");
  assert.equal(result.output.completion_ceiling, "publication_structure_ready");
  assert.ok(result.output.rendered_structure_metrics.rendered_paragraph_count >= 12);
  assert.equal(result.output.rendered_structure_metrics.source_heading_count, 3);
  assert.equal(result.output.rendered_structure_metrics.rendered_heading_count, 3);
});

test("FAIL regression: Patrick three-point outline must not mix H2 with plain-text siblings", () => {
  const result = runFixture("fail-chinese-outline-heading-mix.md");
  assert.equal(result.status, 1);
  assert.ok(failedCheckIds(result.output).includes("chinese_parallel_outline_structure"));
});
test("FAIL regression: Chinese parenthesized parallel points must not become one paragraph", () => {
  const result = runFixture("fail-chinese-outline-parentheses.md");
  assert.equal(result.status, 1);
  assert.ok(failedCheckIds(result.output).includes("chinese_parallel_outline_structure"));
});
test("FAIL regression: 第一第二第三 plain text needs real Markdown list structure", () => {
  const result = runFixture("fail-chinese-outline-first-second.md");
  assert.equal(result.status, 1);
  assert.ok(failedCheckIds(result.output).includes("chinese_parallel_outline_structure"));
});
test("PASS regression: Patrick corrected outline renders exactly three list items", () => {
  const result = runFixture("pass-chinese-outline-list.md");
  assert.equal(result.status, 0, result.stderr || result.stdout);
  assert.equal(result.output.rendered_structure_metrics.rendered_list_item_count, 3);
});
test("PASS separate Chinese section headings are not mistaken for one outline", () => {
  const result = runFixture("pass-chinese-isolated-headings.md");
  assert.equal(result.status, 0, result.stderr || result.stdout);
});

test("FAIL regression: three declared points must not render as just two structured list items", () => {
  const result = runFixture("fail-chinese-declared-count.md");
  assert.equal(result.status, 1);
  const check = result.output.checks.find((c) => c.id === "chinese_parallel_outline_structure");
  assert.ok(check.failures.some((f) => f.kind === "declared_outline_count_mismatch"));
});

test("Psalm 77 five-year public article keeps the three actions in prose and excludes internal outline/slide cues", () => {
  const postPath = path.join(projectRoot, "src/content/posts/2026-11-29-诗篇-77-10-15｜记念神的信实-教会五周年.md");
  const processedPath = path.join(projectRoot, "data/processed/整理后的讲道文章/2026-11-29-诗篇-77-10-15｜记念神的信实-教会五周年.md");
  const post = fs.readFileSync(postPath, "utf8");
  const processed = fs.readFileSync(processedPath, "utf8");
  assert.equal(post, processed);
  assert.match(post, /向神承认自己的惧怕，记念神所做的事，并因祂本来的所是而尊崇祂/);
  assert.match(post, /ARM（手臂）/);
  assert.doesNotMatch(post, /^#{1,3}\s*[123][）)]/m);
  assert.doesNotMatch(post, /\[(?:讲员提示|投影片|照片|洗礼照片|照片投影片|十字架投影片|接下来进入)[^\]]*\]/);
});
