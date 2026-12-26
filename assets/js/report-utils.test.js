const test = require("node:test");
const assert = require("node:assert/strict");
const { filterEvidenceEntries } = require("./report-utils.js");

test("omits undefined, null and empty-string evidence fields", () => {
  assert.deepEqual(
    filterEvidenceEntries({ format: "PNG", width: undefined, exif: null, note: "" }),
    { format: "PNG" }
  );
});

test("preserves valid zero and false observations", () => {
  assert.deepEqual(filterEvidenceEntries({ size: 0, gps_present: false }), {
    size: 0,
    gps_present: false,
  });
});

test("filters empty array entries without altering valid values", () => {
  assert.deepEqual(
    filterEvidenceEntries(["EXIF present", null, "", undefined, "C2PA unavailable"]),
    ["EXIF present", "C2PA unavailable"]
  );
});

test("returns null for absent or entirely empty sections", () => {
  assert.equal(filterEvidenceEntries(undefined), null);
  assert.equal(filterEvidenceEntries({ width: null, format: "" }), null);
  assert.equal(filterEvidenceEntries([null, ""]), null);
});
