# Emmaus Methodist Pass Questions

A static BECE revision site with search, multiple-choice practice, and best scores stored on each device. No backend, accounts, or analytics scripts. The responsive workbook uses system fonts and inline SVG, and home loads only a small daily-question bank.

## Live site

Public GitHub Pages build: https://rhemabwoy28.github.io/emmaus-passquestions/

The `main` branch is the local/source build (with PDF links). The `gh-pages` branch is generated with `EMMAUS_PUBLIC=1`, which replaces PDF links with a “PDF available locally” notice. To refresh it:

```bash
git checkout gh-pages
EMMAUS_PUBLIC=1 python3 tools/build_pages.py
git add -A && git commit -m 'Refresh Pages build'
git push origin gh-pages
```

## Run locally

```bash
cd emmaus-passquestions
python3 -m http.server 8765 --bind 127.0.0.1
# open http://127.0.0.1:8765/
```

## Rebuild pages after editing the template, CSS, JS or data

```bash
python3 tools/build_pages.py --inventory   # regenerate assets/data/papers.json
python3 tools/build_pages.py               # emit all HTML pages
```

## What is here

- 177 generated HTML pages, including the BECE hub, 10 subject pages, 80 topic pages, 74 Mathematics paper listings, and search and practice. The former sign-in link explains that no account is required.
- Shared `assets/site.css` and `assets/site.js`, plus `assets/quiz-core.js` (pure scoring logic) and generated `assets/questions.js`.
- `assets/data/questions.json` holds original BECE-style practice questions with explanations across 10 subjects; `assets/data/papers.json` is the subject/topic/paper index.
- Subjects: Mathematics, English Language, Integrated Science, Social Studies, Religious & Moral Education, Basic Design & Technology, Home Economics, Ghanaian Language & Culture, French and ICT & Computing.
- Question of the day rotates automatically from the question bank, keyed to the UTC date.
- Topic pages link straight into filtered practice; practice can filter by subject, year, paper and topic.
- Search covers papers, subjects, topics, question prompts and answer options, and honours `?q=` search links, and opens each individual practice question directly.
- The bank currently contains 6,940 multiple-choice records spanning 10 subjects. One item with a missing diagram is retained in the source but withheld from practice. The bank mixes sourced questions and original revision items; subject and year coverage vary.
- My progress, at the legacy `leaderboard.html` URL, shows only best scores saved in that browser.
- The English Paper 1 questions came from a compiled 1990–2026 book; re-extract with `python3 tools/english_pdf/extract.py --pdf <book.pdf> --out <questions.json>` (needs poppler's `pdftotext`). The parser cross-checks each question against the book's answer key and skips passage-dependent items.
- `papers/` holds the local archive: the 1990–2026 merged BECE Mathematics PDF plus verified 2024/2025 Paper 1 and Paper 2 files.
- Design spec: `docs/superpowers/specs/2026-11-25-emmaus-static-replica-design.md`
- Implementation plan: `docs/plans/2026-11-25-emmaus-static-replica.md`

## Interactions verified in a browser

- Question-of-the-day grading, explanation reveal and signup gate.
- Desktop/mobile navigation and theme toggle.
- Activity marquee pause/play.
- Local search across papers, subjects, topics and practice questions.
- Direct practice links; the old sign-in page no longer asks for a phone number.
- 390px and 1280px layouts with no horizontal overflow.
- Zero broken internal links.
- Quiz engine: 10-question run scored 100%, explanations shown, best score saved locally, URL filters auto-start.
- Daily question rotation, topic-page practice links, year/paper/topic filters, `?q=` search results, local bests under My progress and the 404 page. Browser checks cover narrow phone through desktop widths.

## Tests and CI

```bash
python3 tools/build_pages.py   # generate assets/questions.js first
node --test tests/*.test.js
python3 tools/check_links.py   # verifies local href/src targets
# Optional: install Playwright and Chromium, then run:
python3 tools/smoke_browser.py
```

`.github/workflows/ci.yml` rebuilds the pages, asserts the generated files are committed, runs the Node tests and checks local links on every push and pull request to `main`.

The BECE PDFs are intentionally **not committed**. They stay in the local `papers/` folder (gitignored) because they are third-party study reproductions and this repository is public. After cloning on another machine, copy the archive into `papers/` manually; the generated paper pages link to those files.

## Rights caveat

The BECE PDFs in `papers/` are third-party study reproductions from a local archive, not official WAEC publications. The public build keeps archived PDFs offline. Confirm redistribution rights for both the PDFs and sourced question text before expanding public distribution.

## Not included

Accounts/OTP, cross-device progress sync, essay marking, a shared leaderboard, and WASSCE content are not implemented.

See [the system review](docs/PASTQUESTIONS_REVIEW.md) for verified fixes and remaining content and product work.
