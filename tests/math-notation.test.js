const test = require('node:test');
const assert = require('node:assert/strict');
const { render } = require('../assets/math-notation.js');
const bank = require('../assets/data/questions.json');

test('plain, mixed and vulgar fractions use stacked native MathML', () => {
  const html = render('Compare 2/3 and 1 ½.');
  assert.equal((html.match(/<mfrac>/g) || []).length, 2);
  assert.match(html, /<mfrac><mrow><mn>2<\/mn><\/mrow><mrow><mn>3<\/mn>/);
  assert.match(html, /and 1 <math /);
});

test('do not interpret minus or collapsed OCR as a fraction', () => {
  assert.equal(render('2 - 3, 2 – 3 or 2 3'), '2 - 3, 2 – 3 or 2 3');
  assert.equal(render('2024/09/30'), '2024/09/30');
});

test('expressions, nested fractions, vector rows, and variable indices render', () => {
  assert.equal((render('⟦1 + ⟦2⁄3⟧⁄5⟧').match(/<mfrac>/g) || []).length, 2);
  assert.match(render('m = ⟦3q⁄h⟧ − n'), /<mfrac>.*<mtext>3q<\/mtext>.*<mtext>h<\/mtext>/);
  assert.match(render('⟨−2;3⟩'), /<mtable.*<mn>−2<\/mn>.*<mn>3<\/mn>/);
  assert.equal((render('2^(x) = 2^3').match(/<msup>/g) || []).length, 2);
});

test('plain text and math components remain inert', () => {
  assert.equal(render('<img src=x onerror=alert(1)>'), '&lt;img src=x onerror=alert(1)&gt;');
  assert.match(render('⟦<a>⁄2⟧'), /&lt;a&gt;/);
});

test('repaired exam questions supply the actual values and agreed answer', () => {
  const order = bank.find(q => q.id === 'm-numb-2008-03');
  const algebra = bank.find(q => q.id === 'm-alge-2018-02');
  assert.equal((render(order.prompt).match(/<mfrac>/g) || []).length, 2);
  assert.equal(order.options[order.answerIndex], '⟦2⁄5⟧, ⟦1⁄3⟧, 0.32, 27%');
  assert.match(render(algebra.prompt), /<mfrac>/);
  assert.match(render(algebra.options[algebra.answerIndex]), /<mfrac>/);
  assert.equal(bank.find(q => q.id === 'm-frac-1993-01').needsReview, true);
});
