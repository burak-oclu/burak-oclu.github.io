const assert = require("node:assert/strict");
const { audit, allocate, presets } = require("./student_tools.js");
let a = audit(
  "Study (Smith, 2022). Jones (2021) highlights trust. Related work (Brown, 2023).",
  "Smith, J. (2022). Example.\nJones, M. (2020). Example.\nWilson, A. (2019). Example."
);
assert.deepEqual(
  a.rows.map((x) => x.status),
  ["matched", "missing", "year"]
);
assert.equal(a.unused.length, 1);
assert.equal(a.disorder.length, 1);
a = audit(
  "Smith and Lee (2024) argue this. (Jones et al., 2020; Öçlü, 2023a).",
  "Smith, J., & Lee, B. (2024). Title.\nJones, J., Brown, A., & Allen, B. (2020). Title.\nÖçlü, B. (2023a). Title."
);
assert.equal(a.rows.length, 3);
assert.ok(a.rows.every((x) => x.status === "matched"));
a = audit("(Smith, 2020a, 2020b).", "Smith, A. (2020a). Title.\nSmith, A. (2020b). Other title.");
assert.equal(a.rows.length, 2);
assert.ok(a.rows.every((x) => x.status === "matched"));
a = audit("(Smith, 2022).", "Smith, J. (2022). Example.\nSmith, J. (2022). Example.");
assert.equal(a.duplicates.length, 1);
assert.equal(a.rows[0].status, "ambiguous");
assert.deepEqual(allocate(2500, [10, 25, 35, 20, 10]), [250, 625, 875, 500, 250]);
assert.equal(
  allocate(101, [33, 33, 34]).reduce((a, b) => a + b, 0),
  101
);
assert.throws(() => allocate(100, [30, 60]));
assert.throws(() => allocate(1.5, [100]));
for (const p of Object.values(presets))
  assert.equal(
    allocate(
      1237,
      p.map((x) => x[2])
    ).reduce((a, b) => a + b, 0),
    1237
  );
console.log("Student tools tests passed");
