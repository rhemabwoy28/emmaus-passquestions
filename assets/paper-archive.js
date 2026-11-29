(() => {
  const form = document.querySelector('[data-paper-filters]');
  if (!form) return;
  const subject = document.getElementById('paper-subject');
  const year = document.getElementById('paper-year');
  const items = Array.from(document.querySelectorAll('[data-paper-group]'));
  const params = new URLSearchParams(location.search);
  if (Array.from(subject.options).some(o => o.value === params.get('subject'))) subject.value = params.get('subject');
  if (Array.from(year.options).some(o => o.value === params.get('year'))) year.value = params.get('year');
  const apply = () => {
    items.forEach(group => {
      group.hidden = Boolean(subject.value && subject.value !== group.id);
      group.querySelectorAll('[data-archive-year]').forEach(row => {
        row.hidden = Boolean(year.value && row.dataset.archiveYear !== year.value);
      });
      if (!group.hidden && (subject.value || year.value)) group.open = true;
    });
  };
  form.hidden = false;
  form.addEventListener('submit', e => e.preventDefault());
  form.addEventListener('change', apply);
  apply();
})();
