/* Emmaus revision workbook · browser-only interactions. */
(() => {
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const esc = s => String(s).replace(/[&<>\"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const mathText = (q, text) => q.subject === 'mathematics' && window.MathNotation ? MathNotation.render(text) : esc(text);
  const isPastPaper = q => /^(?:m-|engp-|sstp-|n(?:sci|rme|sst|ict|eng|home|ghc|bdt|fre)-)/.test(q.id);
  const questionOrigin = q => isPastPaper(q) ? `Past-paper collection · ${q.year}` : 'Original revision item';
  const figureMarkup = q => {
    const figure = q.figure;
    if (!figure || !/^[a-z0-9-]+\.svg$/.test(figure.file) || typeof figure.alt !== 'string') return '';
    return `<figure class="question-figure"><img src="assets/figures/${figure.file}" alt="${esc(figure.alt)}"></figure>`;
  };

  /* Theme: pre-paint script in <head> applies the stored class; this keeps UI in sync. */
  const syncThemeButton = () => {
    const btn = $('[data-theme-toggle]');
    if (!btn) return;
    const dark = document.documentElement.classList.contains('dark');
    btn.setAttribute('aria-pressed', String(dark));
    btn.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
    const label = $('[data-theme-label]', btn);
    if (label) label.textContent = dark ? 'Light mode' : 'Dark mode';
  };
  document.addEventListener('DOMContentLoaded', () => {
    syncThemeButton();
    $('[data-theme-toggle]')?.addEventListener('click', () => {
      const dark = document.documentElement.classList.toggle('dark');
      try { localStorage.setItem('emmaus:theme', dark ? 'dark' : 'light'); } catch (_) {}
      syncThemeButton();
    });
  });

  /* Mobile menu */
  document.addEventListener('DOMContentLoaded', () => {
    const toggle = $('[data-menu-toggle]');
    const menu = $('[data-mobile-nav]');
    toggle?.addEventListener('click', () => {
      const open = menu.classList.toggle('open');
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    });
    menu?.addEventListener('keydown', e => {
      if (e.key === 'Escape') { toggle.click(); toggle.focus(); }
    });
    $$('[data-mobile-nav] a').forEach(a => a.addEventListener('click', () => {
      menu.classList.remove('open');
      toggle?.setAttribute('aria-expanded', 'false');
    }));
  });

  /* Question of the day: client-side grading, explanation first, then gate. */
  document.addEventListener('DOMContentLoaded', () => {
    const quiz = $('[data-quiz]');
    if (!quiz) return;
    /* Question of the day rotates from the bank, keyed to the UTC date. */
    if (quiz.hasAttribute('data-qotd') && window.QUESTION_BANK && window.QuizCore?.dailyQuestion) {
      const q = QuizCore.dailyQuestion(QUESTION_BANK);
      if (q) {
        const text = $('.q-text', quiz);
        if (text) text.innerHTML = mathText(q, q.prompt);
        if (text && q.figure) text.insertAdjacentHTML('afterend', figureMarkup(q));
        const optionsBox = $('.options', quiz);
        if (optionsBox) optionsBox.innerHTML = q.options.map((option, i) =>
          `<button class="option" type="button" data-correct="${QuizCore.scoreAnswer(q, i)}">`
          + `<span class="letter">${String.fromCharCode(65 + i)}</span><span>${mathText(q, option)}</span></button>`).join('');
        const explanation = $('[data-explanation]', quiz);
        if (explanation) explanation.innerHTML = `<strong>Explanation:</strong> ${mathText(q, q.explanation)}`;
        const meta = $('.q-head .muted', quiz);
        if (meta) meta.textContent = `${q.subject.replace(/-/g, ' ')} · ${questionOrigin(q)}`;
        const practise = $('[data-qotd-practice]', quiz);
        if (practise) {
          practise.href = 'practice.html?' + new URLSearchParams({ subject: q.subject, year: q.year, paper: q.paper });
          practise.textContent = 'Practise this set';
        }
        delete quiz.dataset.done;
      }
    }
    if (!$('[data-correct]', quiz)) $('.q-text', quiz).textContent = 'Today’s question could not load. Try reloading the page.';
    const options = $$('[data-correct]', quiz);
    const verdict = $('[data-verdict]', quiz);
    const explanation = $('[data-explanation]', quiz);
    const gate = $('[data-gate]', quiz);
    options.forEach(btn => btn.addEventListener('click', () => {
      if (quiz.dataset.done === '1') return;
      quiz.dataset.done = '1';
      const right = btn.dataset.correct === 'true';
      options.forEach(o => {
        o.disabled = true;
        o.setAttribute('aria-disabled', 'true');
        const correct = o.dataset.correct === 'true';
        o.classList.toggle('correct', correct);
        o.classList.toggle('wrong', !correct && o === btn);
        o.classList.toggle('dim', !correct && o !== btn);
      });
      if (verdict) {
        verdict.textContent = right ? 'Correct — well done.' : "Not quite. Check the explanation.";
        verdict.classList.remove('hidden');
        verdict.classList.add(right ? 'correct' : 'wrong');
        verdict.tabIndex = -1;
        verdict.focus();
      }
      explanation?.classList.remove('hidden');
      gate?.classList.remove('hidden');
    }));
  });

  /* Local search. The question bank is reused instead of embedding a second copy in the HTML. */
  document.addEventListener('DOMContentLoaded', () => {
    const form = $('[data-search-form]');
    if (!form) return;
    const input = $('[data-search-input]', form);
    const results = $('[data-search-results]');
    if (!input || !results) return;
    const clean = value => String(value).normalize('NFC').toLowerCase();
    const records = $$('[data-searchable]').map(a => ({
      href: a.getAttribute('href'), label: a.textContent.trim(), kind: a.dataset.kind,
      text: clean(a.dataset.searchable || a.textContent),
    }));
    const questionRecords = (window.QUESTION_BANK || []).filter(q => !q.needsReview).map(q => {
      const subject = q.subject.replace(/-/g, ' ');
      const topic = q.topic.replace(/-/g, ' ');
      return {
        href: `practice.html?question=${encodeURIComponent(q.id)}`,
        label: `${subject} · ${q.year} · ${q.prompt}`, kind: 'practice question',
        text: clean([subject, topic, q.year, q.prompt, ...q.options].join(' ')),
      };
    });
    const index = records.concat(questionRecords);
    let visible = 30;
    function render() {
      const query = clean(input.value.trim());
      if (!query) {
        results.innerHTML = '<div class="empty-state"><h2>What are you looking for?</h2><p>Search above or pick an example.</p></div>';
        return;
      }
      const words = query.split(/\s+/);
      const hits = index.filter(entry => words.every(word => entry.text.includes(word)));
      const page = hits.slice(0, visible);
      results.innerHTML = `<p class="muted" role="status">${hits.length} result${hits.length === 1 ? '' : 's'}${hits.length > page.length ? ` · showing ${page.length}` : ''}.</p>`;
      if (!hits.length) {
        results.insertAdjacentHTML('beforeend', '<div class="empty-state"><h2>No matches yet</h2><p>Try fewer words, check the spelling, or <a href="bece/index.html">browse subjects</a>.</p></div>');
        return;
      }
      const list = document.createElement('ul');
      list.className = 'search-results-list';
      for (const entry of page) {
        const item = document.createElement('li');
        const link = document.createElement('a');
        link.href = entry.href;
        link.className = 'search-result';
        const kind = document.createElement('span');
        kind.className = 'eyebrow';
        kind.textContent = entry.kind;
        const title = document.createElement('strong');
        title.textContent = entry.label;
        link.append(kind, title);
        item.append(link);
        list.append(item);
      }
      results.append(list);
      if (hits.length > page.length) {
        const more = document.createElement('button');
        more.type = 'button';
        more.className = 'btn btn-quiet btn-sm';
        more.textContent = 'Show more results';
        more.addEventListener('click', () => {
          const previousCount = page.length;
          visible += 30;
          render();
          $$('.search-result', results)[previousCount]?.focus();
        });
        results.append(more);
      }
    }
    const qParam = new URLSearchParams(location.search).get('q');
    if (qParam) input.value = qParam;
    const reset = () => { visible = 30; render(); };
    form.addEventListener('submit', e => {
      e.preventDefault();
      const query = input.value.trim();
      const url = new URL(location.href);
      if (query) url.searchParams.set('q', query);
      else url.searchParams.delete('q');
      history.replaceState(null, '', url);
      reset();
      results.focus();
    });
    input.addEventListener('input', reset);
    render();
  });

  /* My progress: only scores saved by this browser. */
  document.addEventListener('DOMContentLoaded', () => {
    const box = $('[data-local-bests]');
    if (!box) return;
    const entries = [];
    try {
      for (let i = 0; i < localStorage.length; i++) {
        const key = localStorage.key(i);
        if (!key || !key.startsWith('emmaus:best:')) continue;
        const score = Number(localStorage.getItem(key));
        if (!Number.isFinite(score)) continue;
        const parts = key.slice('emmaus:best:'.length).split(':');
        const [year, paper] = parts;
        const rest = parts.slice(2);
        const subject = rest.length > 1 ? rest[0] : '';
        const topic = rest.length ? rest[rest.length - 1] : '';
        const label = `${year === 'all' ? 'All years' : year} · ${paper === 'all' ? 'All papers' : `Paper ${paper}`}`
          + `${subject ? ` · ${subject.replace(/-/g, ' ')}` : ''}${topic ? ` · ${topic.replace(/-/g, ' ')}` : ''}`;
        entries.push({ label, score });
      }
    } catch (_) {}
    entries.sort((a, b) => b.score - a.score);
    box.innerHTML = entries.length
      ? `<div class="table-wrap"><table><thead><tr><th>Set</th><th>Best</th></tr></thead><tbody>${entries.map(e =>
          `<tr><td>${esc(e.label)}</td><td><strong>${e.score}%</strong></td></tr>`).join('')}</tbody></table></div>`
        : '<p class="muted">No scores saved yet. <a href="practice.html">Answer a practice set</a> and your best will appear here.</p>';
  });

  /* Practice runner: filter, answer, explain, score, retry. */
  document.addEventListener('DOMContentLoaded', () => {
    const runner = $('[data-quiz-runner]');
    if (!runner) return;
    if (!window.QuizCore || !window.QUESTION_BANK) {
      runner.innerHTML = '<p class="notice" role="status">The question bank could not load. Reload this page and try again.</p>';
      return;
    }
    const form = $('[data-practice-controls]');
    const subjectSel = $('[data-practice-subject]');
    const yearSel = $('[data-practice-year]');
    const paperSel = $('[data-practice-paper]');
    const topicSel = $('[data-practice-topic]');
    const countSel = $('[data-practice-count]');
    const settings = $('[data-practice-settings]');
    const summary = $('[data-set-summary]');
    const countStatus = $('[data-practice-count-status]');
    const startButton = $('button[type=submit]', form);
    const selectLabel = element => element.selectedOptions[0]?.textContent || '';
    function showSetLabel() {
      summary.textContent = [subjectSel.value && selectLabel(subjectSel), topicSel.value && selectLabel(topicSel), yearSel.value]
        .filter(Boolean).join(' · ') || 'Mixed practice';
    }
    const params = new URLSearchParams(location.search);
    const controls = { subject: subjectSel, year: yearSel, paper: paperSel, topic: topicSel };
    const filters = () => Object.fromEntries(Object.entries(controls).map(([key, element]) => [key, element.value]));
    function syncFilters() {
      const selected = filters();
      showSetLabel();
      const count = QuizCore.selectQuestions(QUESTION_BANK, selected).length;
      countStatus.textContent = count ? `${count.toLocaleString()} matching question${count === 1 ? '' : 's'}` : 'No matching questions. Try changing a filter.';
      startButton.disabled = count === 0;
      for (const [key, element] of Object.entries(controls)) {
        const matches = QuizCore.selectQuestions(QUESTION_BANK, { ...selected, [key]: '' });
        const possible = new Set(matches.map(q => String(q[key])));
        for (const option of element.options) {
          const available = !option.value || possible.has(option.value) || option.selected;
          option.disabled = !available;
          option.hidden = !available;
        }
      }
    }
    const questionId = params.get('question');
    const linkedQuestion = questionId ? QuizCore.selectQuestions(QUESTION_BANK, { questionId })[0] : null;
    const invalidParams = [];
    for (const [key, element] of Object.entries(controls)) {
      const value = linkedQuestion ? String(linkedQuestion[key]) : (params.get(key) || '');
      if (value && !Array.from(element.options).some(opt => opt.value === value)) invalidParams.push(key);
      else element.value = value;
      element.addEventListener('change', syncFilters);
    }
    syncFilters();
    let state = null;

    function start({ exact = '', focus = false } = {}) {
      const chosen = { ...filters(), limit: Number(countSel.value) || 0 };
      const questions = QuizCore.selectQuestions(QUESTION_BANK, exact ? { questionId: exact } : chosen);
      if (!questions.length) {
        runner.innerHTML = '<p class="notice" role="status">No questions match those filters. Change a filter and try again.</p>';
        state = null;
        return;
      }
      state = { questions, filters: chosen, exact, index: 0, answers: Object.create(null), locked: false };
      settings.open = false;
      render(focus);
    }

    function selectText(filter, value) {
      return Array.from(controls[filter].options).find(option => option.value === String(value))?.textContent || value;
    }

    function render(focus = false) {
      if (state.index >= state.questions.length) return finish();
      const q = state.questions[state.index];
      const pct = Math.round((state.index / state.questions.length) * 100);
      const opts = q.options.map((text, i) =>
        `<button class="option" type="button" data-practice-option="${i}"><span class="letter">${String.fromCharCode(65 + i)}</span><span>${mathText(q, text)}</span></button>`
      ).join('');
      runner.innerHTML = `
<div class="quiz-shell" data-quiz-shell>
  <div class="quiz-topline"><strong>Question ${state.index + 1} of ${state.questions.length}</strong><span>${esc(selectText('subject', q.subject))} · ${esc(questionOrigin(q))}</span></div>
  <div class="progress" role="progressbar" aria-label="Quiz progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${pct}"><span style="width:${pct}%"></span></div>
  <h1 class="quiz-question" tabindex="-1">${mathText(q, q.prompt)}</h1>
  ${figureMarkup(q)}
  <p class="small option-instruction">${esc(selectText('topic', q.topic))} · Choose one answer.</p>
  <div class="options">${opts}</div>
  <div class="verdict hidden" data-practice-verdict></div>
  <div class="explanation hidden" data-practice-explanation></div>
  <button class="btn btn-primary btn-sm quiz-next hidden" type="button" data-practice-next>${state.index + 1 === state.questions.length ? 'See results' : 'Next question →'}</button>
</div>`;
      if (focus) $('.quiz-question', runner).focus();
    }

    function choose(i) {
      if (!state || state.locked || state.index >= state.questions.length) return;
      state.locked = true;
      const q = state.questions[state.index];
      const right = QuizCore.scoreAnswer(q, i);
      state.answers[q.id] = i;
      const completed = Math.round(((state.index + 1) / state.questions.length) * 100);
      const progress = $('.progress', runner);
      progress.setAttribute('aria-valuenow', completed);
      $('span', progress).style.width = `${completed}%`;
      runner.querySelectorAll('[data-practice-option]').forEach(btn => {
        const n = Number(btn.dataset.practiceOption);
        btn.disabled = true;
        btn.classList.toggle('correct', QuizCore.scoreAnswer(q, n));
        btn.classList.toggle('wrong', !right && n === i);
        btn.classList.toggle('dim', !QuizCore.scoreAnswer(q, n) && n !== i);
        if (n === i || QuizCore.scoreAnswer(q, n)) {
          const marker = document.createElement('span');
          marker.className = 'answer-marker';
          marker.textContent = n === i ? (right ? '✓ You chose' : '× You chose') : '✓ Correct';
          btn.append(marker);
        }
      });
      const verdict = $('[data-practice-verdict]', runner);
      verdict.textContent = right ? 'Correct. Well done!' : 'Not quite. Check the correct answer below.';
      verdict.classList.add(right ? 'correct' : 'wrong');
      verdict.classList.remove('hidden');
      const box = $('[data-practice-explanation]', runner);
      box.innerHTML = `<strong>Explanation:</strong> ${mathText(q, q.explanation)}`;
      box.classList.remove('hidden');
      const next = $('[data-practice-next]', runner);
      next.classList.remove('hidden');
      verdict.tabIndex = -1;
      verdict.focus();
    }

    function finish() {
      const result = QuizCore.gradeAttempt(state.questions, state.answers);
      const { subject, year, paper, topic } = state.filters;
      const label = subject ? `${subject}${topic ? `:${topic}` : ''}` : topic;
      const key = QuizCore.quizKey(year || 'all', paper || 'all', label);
      let best = result.percentage;
      let saved = false;
      if (!state.exact) {
        try {
          const stored = Number(localStorage.getItem(key));
          if (stored > best) best = stored;
          else localStorage.setItem(key, String(best));
          saved = true;
        } catch (_) {}
      }
      const review = state.questions.map((q, i) => {
        const d = result.details[i];
        const correctText = mathText(q, q.options[q.answerIndex]);
        const selectedText = d.chosen;
        const picked = Number.isInteger(selectedText) ? mathText(q, q.options[selectedText]) : 'No answer';
        return `<details class="review-item"><summary><span class="badge ${d.correct ? 'ok' : 'no'}">${d.correct ? 'Correct' : 'Incorrect'}</span><span>${i + 1}. ${mathText(q, q.prompt)}</span></summary>
          ${figureMarkup(q)}<p><strong>Your answer:</strong> ${picked}</p><p><strong>Correct answer:</strong> ${correctText}</p><p>${mathText(q, q.explanation)}</p></details>`;
      }).join('');
      runner.innerHTML = `<div class="quiz-shell" data-quiz-shell>
        <div class="result-box"><span class="eyebrow">Set complete</span><h1 tabindex="-1" data-results-heading>${result.percentage}%</h1><span>${result.correct} of ${result.total} correct</span><p class="small muted" style="margin-top:8px">${state.exact ? 'Individual question · not saved to your bests' : saved ? `Best on this device: ${best}%` : 'Best score could not be saved on this device.'}</p></div>
        <div class="card-actions"><button class="btn btn-primary btn-sm" type="button" data-practice-retry>Try again</button><button type="button" class="btn btn-outline" data-change-set>Choose another set</button></div>
        <div class="review-wrap"><h2>Review your answers</h2><p class="muted small">Open a question to compare your answer with the key.</p>${review}</div>
      </div>`;
      $('[data-results-heading]', runner).focus();
    }

    form?.addEventListener('submit', e => { e.preventDefault(); start({ focus: true }); });
    runner.addEventListener('click', e => {
      const opt = e.target.closest('[data-practice-option]');
      if (opt) return choose(Number(opt.dataset.practiceOption));
      if (e.target.closest('[data-practice-next]') && state?.locked) {
        state.index++;
        state.locked = false;
        render(true);
      }
      if (e.target.closest('[data-change-set]')) {
        settings.open = true;
        subjectSel.focus();
      }
      if (e.target.closest('[data-practice-retry]')) {
        if (!state) return;
        for (const [key, control] of Object.entries(controls)) control.value = state.filters[key];
        countSel.value = String(state.filters.limit);
        syncFilters();
        start({ exact: state.exact, focus: true });
      }
    });
    if (questionId && !linkedQuestion) {
      runner.innerHTML = '<p class="notice" role="status">This question is unavailable. Choose a practice set to continue.</p>';
    } else if (questionId) start({ exact: questionId });
    else if (invalidParams.length) {
      runner.innerHTML = '<p class="notice" role="status">This practice link contains an unknown filter. Check the filters and start a new practice set.</p>';
    } else if (Object.keys(controls).some(key => params.get(key))) start();
  });
})();
