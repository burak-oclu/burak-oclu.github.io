const assert = require("node:assert/strict");
const { format } = require("./apa7.js");
const j = format({
  type: "journal",
  authors: "Smith, Alex\nLee, Jordan",
  year: "2024",
  title: "Digital habits",
  source: "Example Journal",
  volume: "12",
  issue: "2",
  pages: "34-49",
  doi: "10.1234/abc",
});
assert.equal(j.html, "Smith, A., &amp; Lee, J. (2024). Digital habits. <i>Example Journal</i>, <i>12</i>(2), 34–49. https://doi.org/10.1234/abc");
assert.equal(j.parenthetical, "(Smith &amp; Lee, 2024)");
assert.equal(j.narrative, "Smith and Lee (2024)");
assert.match(
  format({ type: "book", authors: "Doe, Jane", title: "A book", year: "2020", publisher: "Press", edition: "2nd" }).html,
  /<i>A book<\/i> \(2nd ed\.\)\. Press\./
);
assert.match(
  format({
    type: "chapter",
    authors: "Doe, Jane",
    title: "A chapter",
    year: "2020",
    source: "A book",
    editors: "Lee, Jordan",
    publisher: "Press",
    pages: "1-12",
  }).html,
  /In J\. Lee \(Ed\.\), <i>A book<\/i> \(pp\. 1–12\)\. Press\./
);
assert.match(
  format({
    type: "web",
    authors: "Example Organisation",
    title: "A page",
    year: "2024",
    month: "2",
    day: "29",
    source: "Example Organisation",
    url: "https://example.com",
  }).html,
  /Example Organisation\. \(2024, February 29\)\. <i>A page<\/i>\. https:\/\/example.com/
);
assert.match(format({ type: "report", title: "A report", publisher: "Press" }).html, /<i>A report<\/i>\. \(n\.d\.\)\. Press\./);
assert.match(
  format({ type: "thesis", authors: "Doe, Jane", title: "A thesis", year: "2020", publisher: "University", source: "Repository" }).html,
  /\[Doctoral dissertation, University\]\. Repository\./
);
assert.match(format({ type: "journal", authors: "A, X\nB, Y\nC, Z", title: "T", source: "S", year: "2020" }).parenthetical, /A et al\./);
assert.throws(() => format({ type: "web", title: "T", url: "javascript:alert(1)" }), /URL/);
assert.throws(() => format({ type: "web", title: "T", year: "2023", month: "2", day: "29", url: "https://example.com" }), /DATE/);
console.log("APA 7 reference tests passed");
