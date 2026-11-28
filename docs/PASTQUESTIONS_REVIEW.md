# Emmaus Past Questions: system review

**28 November 2026.** Reviewed source at `39ffa5e` and compared the published `gh-pages` source at `ff6d4bb`. This branch is not deployed. The published site remains unchanged.

## How the system works

Python generates the website from a shared template, a paper and topic index, and the question bank. GitHub Pages serves static assets. The JavaScript runner filters questions, marks each choice immediately, shows explanations and a review, and optionally stores a best score in the device browser. There is no database, account registration, shared progress, or automated essay marking. The public build intentionally does not publish the archived Mathematics PDFs.

## Fixed in this branch

| Finding | Fix |
| --- | --- |
| Search returned practice questions but opened the first item in a broad set, not the result selected. | Each question result opens that exact question. Search supports multiple words and a “Show more” control rather than hiding all results after the first 30. |
| Changing filters during an attempt could classify the completed score under the wrong year or subject. | Capture filters when the attempt starts and use them at finish and retry. A one-question search result does not inflate full-set best scores. |
| Some filter options and Mathematics paper links led to empty practice sets. | Available filters now follow the bank. Paper pages distinguish available online questions from unavailable sets and link to other practice when needed. Old or invalid links display an explicit notice. |
| The main “Start free” button led to a mock phone sign-in. | It now starts practice; the old sign-in page explains that no account or phone number is needed. Unusable example contacts have been removed. |
| Browsing a topic or information page loaded a roughly 3 MB question bank unnecessarily. | Only home, practice, and search need the bank. Search uses that shared asset rather than duplicating it in 2.8 MB of HTML. |
| Identical options could penalize a learner even when the selected text matched the recorded answer. One item referred to a missing diagram. | Exact text duplicates share the recorded grade without ignoring meaningful differences in letter case. The missing-diagram item remains in the source but is withheld from practice and search. No published keys were changed. |
| Keyboard focus was lost when an answer or new question replaced markup. A hosted 404 under a nested URL could send visitors to the wrong relative links. | Focus moves to feedback, the next prompt, and the results summary. Question progress is labelled. The hosted 404 uses the project root as its base. |

## Verification

- 24 Node tests, syntax checks, reproducible source build and all 177 HTML pages passed the local-link checker. Local archive PDFs are excluded from this check because they are not committed.
- Chromium smoke checks passed at 390 px and 1,280 px: direct practice, exact search links, result/retry, filter-scoped score saving, no-match states, daily-question feedback, and no horizontal overflow in the tested pages. This is not a physical-device or screen-reader audit.
- The public-mode build was generated separately and tested without deploying it.

## Remaining priorities

1. **Question quality:** 6,940 records cover ten subjects unevenly. About 5,400 explanations refer only to an answer key. Check samples against the original papers, resolve OCR damage (especially mathematical notation), verify keys and illustrations, and mark each source explicitly. Do not treat the bank size as proof that every year or Paper 2 is complete. Review redistribution rights before adding public copies or sourced material.
2. **Learning workflows:** Paper 2 practice is a small set of multiple-choice revision items, not worked essay practice. If essay support is needed, add it with a separate structure and mark scheme. Consider shuffled sets, saving an in-progress attempt, and a real contact route after these requirements are decided.
3. **Release and devices:** Stage the source branch, rebuild the public version, and repeat a smoke check on a real Android handset before replacing the current deployment. No accounts or shared leaderboard were added.
