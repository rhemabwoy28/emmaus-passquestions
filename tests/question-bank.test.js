const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const bank = require('../assets/questions.js');
const papers = require('../assets/data/papers.json');

test('question bank has enough questions for a practice run', () => {
  assert.ok(bank.length >= 20, `expected at least 20 questions, got ${bank.length}`);
});

test('every question is well formed', () => {
  const ids = new Set();
  for (const q of bank) {
    assert.ok(q.id, 'question needs an id');
    assert.ok(!ids.has(q.id), `duplicate id ${q.id}`);
    ids.add(q.id);
    assert.ok(q.prompt && q.prompt.length > 10, `${q.id} needs a prompt`);
    assert.ok([4,5].includes(q.options.length), `${q.id} needs four or five options`);
    assert.ok(Number.isInteger(q.answerIndex) && q.answerIndex >= 0 && q.answerIndex < q.options.length,
      `${q.id} needs an answerIndex between 0 and 3`);
    assert.ok(q.explanation && q.explanation.length > 10, `${q.id} needs an explanation`);
  }
});

test('question topics exist in the topic index', () => {
  const slugs = new Set(papers.topics.map(t => t.slug));
  for (const q of bank) {
    assert.ok(slugs.has(q.topic), `${q.id} has unknown topic ${q.topic}`);
  }
});

test('every question belongs to a known subject and its own subject topic', () => {
  const bySubject = new Map(papers.subjects.map(s => [s.slug, s]));
  for (const q of bank) {
    assert.ok(q.subject, `${q.id} needs a subject`);
    const subject = bySubject.get(q.subject);
    assert.ok(subject, `${q.id} has unknown subject ${q.subject}`);
    assert.ok(subject.topics.some(t => t.slug === q.topic),
      `${q.id}: topic ${q.topic} is not in subject ${q.subject}`);
  }
});

test('every subject topic has at least one practice question', () => {
  for (const t of papers.topics) {
    assert.ok(bank.some(q => q.topic === t.slug), `no question for topic ${t.slug}`);
  }
});

test('question years are within the archive range', () => {
  for (const q of bank) {
    assert.ok(q.year >= 1990 && q.year <= 2026, `${q.id} has invalid year ${q.year}`);
  }
});

test('mathematics bank covers the archive and every maths topic', () => {
  const maths = bank.filter(q => q.subject === 'mathematics');
  assert.ok(maths.length >= 500, `expected a broad maths bank, got ${maths.length}`);
  const years = new Set(maths.map(q => q.year));
  // The source bank has no 2002 paper (that year exists only as a separate resit).
  for (let year = 1990; year <= 2025; year++) {
    if (year === 2002) continue;
    assert.ok(years.has(year), `no mathematics question for ${year}`);
  }
  const mathsTopics = papers.subjects.find(s => s.slug === 'mathematics').topics;
  for (const t of mathsTopics) {
    assert.ok(maths.filter(q => q.topic === t.slug).length >= 3, `thin coverage for ${t.slug}`);
  }
});

test('the lightweight daily bank contains real, usable questions and covers the topics', () => {
  const full = require('../assets/questions.js').filter(question => !question.needsReview);
  const daily = require('../assets/daily-questions.js');
  const byId = new Map(full.map(question => [question.id, question]));
  assert.equal(daily.length, 366);
  assert.equal(new Set(daily.map(question => question.id)).size, daily.length);
  assert.deepEqual(new Set(daily.map(question => question.topic)), new Set(full.map(question => question.topic)));
  for (const question of daily) assert.deepEqual(question, byId.get(question.id));
});

test('redrawn question figures have a local asset and a neutral description', () => {
  const illustrated = bank.filter(q => q.figure);
  assert.ok(illustrated.length >= 13);
  for (const q of illustrated) {
    assert.match(q.figure.file, /^[a-z0-9-]+\.svg$/);
    assert.ok(q.figure.alt.length >= 20, q.id);
    const asset = fs.readFileSync(path.resolve(__dirname, '../assets/figures', q.figure.file), 'utf8');
    assert.match(asset, /^<svg\b/);
    assert.doesNotMatch(asset, /<script|<foreignObject|https?:[^/]/i);
  }
});

test('playable choices are non-empty and not duplicates', () => {
  for (const q of bank.filter(q => !q.needsReview)) {
    const items = q.options.map(option => option.trim());
    assert.ok(items.every(Boolean), q.id);
    assert.equal(new Set(items).size, items.length, q.id);
  }
});
