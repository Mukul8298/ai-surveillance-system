import test from "node:test";
import assert from "node:assert/strict";
import { percent, query, timestamp } from "../src/utils/format.js";
test("motion has no confidence", () => {
  assert.equal(percent(null), "—");
  assert.equal(percent(0.851), "85%");
});
test("encode filters for table and CSV", () =>
  assert.equal(query({ q: "a&b", type: "", page: 2 }), "q=a%26b&page=2"));
test("UTC dates parse", () =>
  assert.doesNotMatch(timestamp("2026-01-01 10:00:00"), /Invalid/));
