import assert from "node:assert/strict";
import test from "node:test";
import {
  parseNotificationPolicy,
  partitionNotificationSlugs,
} from "../notify-deployed-posts.mjs";

test("legacy posts without an explicit policy retain first-publication notification", () => {
  assert.equal(parseNotificationPolicy("---\ntitle: Legacy\n---\nbody\n"), "normal_first_publish");
});

test("explicit suppress policy is parsed from post frontmatter", () => {
  assert.equal(parseNotificationPolicy('---\ntitle: Special revision\nnotificationPolicy: "suppress"\n---\nbody\n'), "suppress");
});

test("notification partition excludes suppressed posts before email automation", async () => {
  const markdown = {
    normal: '---\ntitle: Normal\nnotificationPolicy: "normal_first_publish"\n---\n',
    suppressed: '---\ntitle: Suppressed\nnotificationPolicy: "suppress"\n---\n',
  };
  const result = await partitionNotificationSlugs(["normal", "suppressed"], {
    readMarkdown: async (slug) => markdown[slug],
  });
  assert.deepEqual(result, {
    eligibleSlugs: ["normal"],
    suppressedSlugs: ["suppressed"],
  });
});

test("unknown policy fails closed rather than sending", () => {
  assert.throws(
    () => parseNotificationPolicy('---\ntitle: Bad\nnotificationPolicy: "maybe"\n---\n'),
    /INVALID_NOTIFICATION_POLICY/,
  );
});

test("missing frontmatter fails closed rather than assuming a send", () => {
  assert.throws(() => parseNotificationPolicy("plain markdown without frontmatter"), /POST_FRONTMATTER_REQUIRED/);
});
