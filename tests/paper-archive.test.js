const test = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const data = JSON.parse(readFileSync('assets/data/paper-sources.json', 'utf8'));
const html = readFileSync('bece/archive.html', 'utf8');
test('the subject archive indexes every year without claiming full coverage', () => {
  const groups = (html.match(/data-paper-group/g) || []).length;
  assert.ok(groups >= 13);
  for(let year=1990; year<=2026; year++)
    assert.equal((html.match(new RegExp('data-archive-year="'+year+'"','g')) || []).length,groups);
  assert.match(html, /Coverage is incomplete/);
  assert.match(html, /No original paper copy confirmed yet/);
  assert.match(html, /No online practice yet/);
});
test('original papers, listing pages and marking schemes keep different labels', () => {
  for (const row of data) {
    assert.ok(row.url.startsWith('https://'));
    assert.ok(['paper','marking','listing','reference'].includes(row.kind));
  }
  assert.match(html, /Original paper copy/);
  assert.match(html, /Marking scheme/);
  assert.match(html, /practice items/);
  assert.match(readFileSync('index.html','utf8'), /bece\/archive\.html/);
});
