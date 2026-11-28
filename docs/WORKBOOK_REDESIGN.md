# Emmaus Past Questions: revision workbook redesign

## What changed

- **Home:** Mobile-first dashboard. Students can start a set or choose from ten clear subject cards without going through a menu. Each card shows its actual question count. The daily warm-up is a real question, not a mock activity.
- **Library:** The subject and topic catalogues share consistent layouts. The Maths archive distinguishes interactive questions from paper listings. Sample questions open the exact item. Paper 2 is labelled as multiple-choice revision rather than written-answer marking.
- **Practice:** Clear filter labels and a count of matching questions before starting. Settings collapse when a set begins. Each screen presents one question, touch-friendly choices and a visible progress bar. Selected and correct options have text markers as well as colour. Feedback moves keyboard focus to the answer check. The student can review what they chose and compare with the key, retry, or choose a new set.
- **Search:** A dedicated search page with examples, type labels on results, direct question links, and useful guidance when nothing matches.
- **Progress:** Actual best scores saved in this browser, without demo peers or sign-in. The existing progress URL is retained.
- **Data and accessibility:** No externally hosted fonts, large photos, animations or new dependencies. The homepage uses a 366-question rotation drawn from the real bank instead of downloading the entire bank. Its compressed question download is about 46 KB rather than 580 KB. Search and practice still load the cached full bank. The site retains dark mode, visible keyboard focus and skip navigation.

## Verification

- Rebuilt all 177 pages deterministically; zero broken local links in the normal and public builds. Local archival PDF links are intentionally skipped in the normal build; the public build contains no PDF links.
- All 25 Node tests passed. Browser smoke checks passed at 320, 390, 768 and 1,440 pixels, including search to the exact question, set scoring, filter changes, answer review, retries, mobile menu, stored scores and dark mode.
- Axe found no automated WCAG A/AA rule violations on the tested home, practice setup/review, and topic catalogue states. This is not a compliance certification.
- Checked the phone homepage, answer feedback and review, and desktop homepage visually in Chromium. No sideways page scrolling in the exercised views. Actual low-end phones and assistive technology have not been tested.

## What remains

The redesign does not change the source question text or answer keys. Some entries still need subject-teacher checks for OCR, missing diagrams or full worked explanations. The archive is not a complete set of interactive past papers for every year, and browser storage does not sync across devices. Practice is untimed and does not mark essays. No change was deployed to GitHub Pages.
