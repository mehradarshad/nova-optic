const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

for (const prefix of ["", "en/"]) {
  const page = { window: {}, document: {querySelector: () => null} };
  vm.runInNewContext(fs.readFileSync("dist/" + prefix + "search.js", "utf8"), page);
  const {fold, search, all} = page.window.NOVA;
  assert.equal(fold("كیف‌ ۱۲٣"), fold("کيف123"));
  assert.equal(search("  ").length, 0);
  const products = all.filter(x => x.t === "product");
  assert.ok(products.length);
  for (const product of products) {
    assert.ok(search(product.m).some(x => x.s === product.s), product.m);
    assert.ok(product.s.startsWith("/" + prefix + "product/"));
  }
  for (const query of ["PV-16", "pv۱۶", "PV١٦"]) {
    assert.equal(search(query)[0].m, "PV-16", query);
  }
  for (const query of ["slit lamp", "اسلیت لمپ", "اسليت‌لمپ"]) {
    assert.ok(search(query).some(x => x.m === "PV-16"), query);
  }
  console.log(prefix || "fa/", products.length, "models and bilingual search OK");
}
