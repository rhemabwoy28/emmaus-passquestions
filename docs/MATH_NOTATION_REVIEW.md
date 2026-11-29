# Mathematics question-bank review

The item-level register is [MATH_NOTATION_AUDIT.csv](MATH_NOTATION_AUDIT.csv). It covers all 975 mathematics records in the input bank. This is **not** a claim that all records are original or have been checked against official exam scans.

- 753 records had a unique exact or high-confidence candidate in the user-provided 1990–2026 working Word master; not every candidate's full question, choices and key could be confirmed. The master is a compiled study document, not an official exam facsimile, and itself has transcription differences.
- 244 records had student-facing repairs: 103 prompts, 194 choice sets and seven explanations, with overlap. Examples include restoring numeric values omitted from the 2008 ordering question, restoring an algebra formula missing from the 2018 prompt, rebuilding 2025 indices, and showing stacked fractions in questions, choices, explanations and results.
- Five unresolved records were withheld: the 1993 percentage disagreement and four option sets with choices indistinguishable under the bank comparison. No answer indexes were changed in this pass. Five diagram/context records are tracked separately.
- 102 prompts, 70 option sets and 706 explanations still matched possible flattening patterns after the patch. These are leads for human checking rather than confirmed defects; the pattern can also match legitimate spacing. Treat unmatched and remaining candidate records as unverified until the exam facsimile can be checked.
- The supplied 27-page scan is a topical textbook, not a year-by-year series of official originals. The [1990–2012 public reproduction](https://mickinetsystems.com/wp-content/uploads/2022/09/BECE-MATHEMATICS-1990-2013.pdf) corroborated selected restoration work (1991 Q3, 2008 Q6) but is also an edition, not the official WAEC facsimile. The bank separately includes 2026 practice examples, not verified 2026 exam questions.

## Adding notation

The static app uses native MathML for known fractions, column vectors and explicit scripts. Ordinary `2/3` or `⅔` is rendered as a stacked fraction. Use `⟦3q⁄h⟧` to mark an expression as a stacked fraction, `⟨−2;3⟩` for a column vector and `2^(x)` for a variable exponent. Plain text is escaped; a dash and digit adjacency are never interpreted as fractions.

For a new evidence-based correction, retain the question ID, verify the original wording and distractors in their displayed order, verify the answer by solving independently, and record the exact page/number in the item audit. If the original cannot be recovered and the question is malformed or its answer is in doubt, set `needsReview` so it is omitted from scored student practice and can be restored once confirmed.
