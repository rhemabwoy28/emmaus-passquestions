/* Pure quiz logic shared by the browser and Node tests. */
(function (root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.QuizCore = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  function scoreAnswer(question, choice) {
    if (!Number.isInteger(choice) || choice < 0 || choice >= question.options.length) return false;
    return choice === question.answerIndex ||
      question.options[choice].trim() === question.options[question.answerIndex].trim();
  }

  function selectQuestions(bank, filters) {
    filters = filters || {};
    let out = bank.filter(q => !q.needsReview);
    if (filters.questionId) return out.filter(q => q.id === filters.questionId);
    if (filters.year != null && filters.year !== '') {
      const year = Number(filters.year);
      out = out.filter(q => Number(q.year) === year);
    }
    if (filters.topic) {
      out = out.filter(q => q.topic === filters.topic);
    }
    if (filters.subject) {
      out = out.filter(q => q.subject === filters.subject);
    }
    if (filters.paper != null && filters.paper !== '') {
      const paper = Number(filters.paper);
      out = out.filter(q => Number(q.paper) === paper);
    }
    const limit = Number(filters.limit);
    if (Number.isInteger(limit) && limit > 0) out = out.slice(0, limit);
    return out;
  }

  function gradeAttempt(questions, answers) {
    answers = answers || {};
    const details = questions.map(q => {
      const chosen = Object.prototype.hasOwnProperty.call(answers, q.id) && answers[q.id] != null
        ? Number(answers[q.id]) : null;
      return { id: q.id, correct: scoreAnswer(q, chosen), chosen, answerIndex: q.answerIndex };
    });
    const correct = details.filter(d => d.correct).length;
    const total = questions.length;
    return { total, correct, percentage: total ? Math.round((correct / total) * 100) : 0, details };
  }

  function quizKey(year, paper, topic) {
    const base = `emmaus:best:${year}:${paper}`;
    return topic ? `${base}:${topic}` : base;
  }

  function dailyQuestion(bank, date) {
    bank = (bank || []).filter(q => !q.needsReview);
    if (!bank.length) return null;
    const day = Math.floor((date ? date.getTime() : Date.now()) / 86400000);
    return bank[((day % bank.length) + bank.length) % bank.length];
  }

  return { scoreAnswer, selectQuestions, gradeAttempt, quizKey, dailyQuestion };
});
