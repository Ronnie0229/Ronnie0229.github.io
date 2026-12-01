import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

const workflow = readFileSync(
  new URL("../../.github/workflows/email-published-posts.yml", import.meta.url),
  "utf8",
);
const agents = readFileSync(new URL("../../AGENTS.md", import.meta.url), "utf8");
const policy = readFileSync(
  new URL("../../docs/content-publishing-error-prevention.md", import.meta.url),
  "utf8",
);
const packageSchema = readFileSync(
  new URL("../../contracts/website-publication-package-v1.3.schema.json", import.meta.url),
  "utf8",
);
const packageValidator = readFileSync(
  new URL("../validate_publication_package.py", import.meta.url),
  "utf8",
);

test("published-post email workflow never auto-cancels an in-progress run", () => {
  assert.match(
    workflow,
    /concurrency:\s*\n\s*group:\s*email-published-posts\s*\n\s*cancel-in-progress:\s*false/m,
  );
  assert.doesNotMatch(workflow, /cancel-in-progress:\s*true/i);
});

test("published-post email trigger remains attached to article pushes on main", () => {
  assert.match(
    workflow,
    /push:\s*\n\s*branches:\s*\n\s*- main\s*\n\s*paths:\s*\n\s*- "src\/content\/posts\/\*\*\.md"/m,
  );
  assert.match(workflow, /run: node scripts\/notify-deployed-posts\.mjs/);
});

test("manual cancellation or notification changes require explicit Owner authorization", () => {
  assert.match(agents, /不得(?:擅自)?取消/);
  assert.match(agents, /Owner[^\n]*明确授权/);
  assert.match(policy, /不得因等待[\s\S]*?擅自取消/);
  assert.match(policy, /只有 Owner 对 exact run 和 exact action 明确授权后/);
});

test("v1.3 package policy defaults to automatic first-publication notice and rejects manual authorization mode", () => {
  const schema = JSON.parse(packageSchema);
  assert.equal(schema.properties.notification_policy.default, "normal_first_publish");
  assert.deepEqual(schema.properties.notification_policy.enum, ["normal_first_publish", "suppress"]);
  assert.match(packageValidator, /"normal_first_publish",\s*"suppress",?\s*\n?\s*}/);
  assert.doesNotMatch(packageValidator, /manual_authorization_required/);
});

test("manual workflow dispatch keeps explicit slugs and a non-sending check-only option", () => {
  assert.match(workflow, /slugs:\s*\n\s*description:.*\n\s*required: true/m);
  assert.match(workflow, /check_only:\s*\n[\s\S]*?default: "false"/m);
});
