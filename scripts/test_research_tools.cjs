const assert = require("node:assert/strict");
const t = require("./research_tools.js");
assert.equal(t.sample(null, 1.95996398454, 0.05, 0.5, 1).n, 385);
assert.equal(t.sample(1000, 1.95996398454, 0.05, 0.5, 0.8).n, 278);
assert.equal(t.sample(1000, 1.95996398454, 0.05, 0.5, 0.8).invite, 348);
assert.equal(
  t.alpha([
    [1, 1],
    [2, 2],
    [3, 3],
  ]),
  1
);
assert.throws(() =>
  t.alpha([
    [1, 2],
    [2, 1],
  ])
);
assert.throws(() => t.parse("1,2\n3,", ",", false));
assert.equal(t.recommend("compare", "num", 2, true, true)[0], "Paired t-test");
assert.equal(t.recommend("predict", "ord", 2, false, true)[0], "Ordinal logistic regression");
assert.equal(t.invitationPresets.unsure, 50);
assert.equal(t.invitationPresets["cold-email"], 10);
assert.equal(t.sample(null, 1.95996398454, 0.05, 0.5, 0.5).invite, 770);
assert.equal(t.sample(null, 1.95996398454, 0.05, 0.5, 0.1).invite, 3850);
assert.equal(t.sample(null, 1.95996398454, 0.05, 0.5, 0.7).invite, 550);
assert.equal(t.sample(null, 1.95996398454, 0.05, 0.5, 1).invite, 385);
const a = t.descriptive([1, 2, 3, 4, 5]);
assert.equal(a.mean, 3);
assert.equal(a.median, 3);
assert.equal(a.variance, 2.5);
assert.equal(a.range, 4);
assert.equal(t.descriptive([1, 4]).median, 2.5);
assert.throws(() => t.descriptive([1]));
assert.ok(
  Math.abs(
    t.pearson([
      [1, 2],
      [2, 4],
      [3, 6],
    ]) - 1
  ) < 1e-12
);
assert.ok(
  Math.abs(
    t.pearson([
      [1, 6],
      [2, 4],
      [3, 2],
    ]) + 1
  ) < 1e-12
);
assert.throws(() =>
  t.pearson([
    [1, 2],
    [1, 3],
  ])
);
assert.throws(() =>
  t.pearson([
    [1, 2, 3],
    [2, 3, 4],
  ])
);
assert.equal(t.cohen(75, 10, 30, 70, 10, 30).d, 0.5);
assert.equal(t.cohen(70, 10, 30, 75, 10, 30).d, -0.5);
assert.throws(() => t.cohen(1, 0, 10, 2, 0, 10));
assert.throws(() => t.cohen(1, 1, 1, 2, 1, 10));
console.log("28 research tool checks passed.");

const life = require("./everyday_tools.js");
const near = (a, b) => assert.ok(Math.abs(a - b) < 0.01, a + " != " + b);
near(life.salaryTR(33030)[0].net, 28075.5);
near(life.salaryTR(33030)[11].net, 28075.5);
assert.ok(life.salaryTR(100000)[11].net < life.salaryTR(100000)[0].net);
near(life.salaryIE(12000, 0, 44000, 4000).net, 12000);
near(life.loan(12000, 0, 12).pay, 1000);
assert.ok(life.loan(100000, 0.003, 240, 100).interest < life.loan(100000, 0.003, 240).interest);
near(life.deposit(100000, 0.365, 100, 1, 0.175, 0).net, 8250);
near(life.ev(60, 0.2, 0.8, 4, 0.9, 0.3, 0.1, 1).cost, 4);
console.log("8 everyday calculator checks passed.");
