#!/usr/bin/env python3
"""Build the Emmaus static replica from a shared template + local BECE inventory."""
from __future__ import annotations
import json, os, re, sys
from pathlib import Path
from urllib.parse import quote
from archive_index import archive_index

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = (ROOT / "templates/base.html").read_text()
DATA = ROOT / "assets/data/papers.json"

YEARS = list(range(1990, 2027))
SUBJECTS = [
    {"slug": "mathematics", "name": "Mathematics", "topics": [
        ("numbers", "Numbers and numeration"), ("number-bases", "Number bases"),
        ("fractions-decimals", "Fractions and decimals"),
        ("indices", "Indices and standard form"), ("algebra", "Algebra"),
        ("equations", "Equations and inequalities"), ("geometry", "Geometry"),
        ("mensuration", "Mensuration"), ("trigonometry", "Trigonometry"),
        ("statistics", "Statistics and probability"), ("sets", "Sets"),
    ]},
    {"slug": "english", "name": "English Language", "topics": [
        ("eng-comprehension", "Comprehension"), ("eng-vocabulary", "Vocabulary"),
        ("eng-grammar", "Grammar and structure"), ("eng-spelling", "Spelling and dictation"),
        ("eng-summary", "Summary writing"), ("eng-composition", "Composition"),
        ("eng-oral", "Oral English"),
    ]},
    {"slug": "integrated-science", "name": "Integrated Science", "topics": [
        ("sci-matter", "Matter"), ("sci-energy", "Energy"), ("sci-living-things", "Living things"),
        ("sci-environment", "Environment"), ("sci-health", "Health and safety"),
        ("sci-electricity", "Electricity"), ("sci-forces", "Forces and machines"),
        ("sci-chemical-changes", "Chemical changes"),
    ]},
    {"slug": "social-studies", "name": "Social Studies", "topics": [
        ("sst-citizenship", "Citizenship"), ("sst-physical-environment", "Physical environment"),
        ("sst-human-environment", "Human environment"), ("sst-history-of-ghana", "History of Ghana"),
        ("sst-government", "Government"), ("sst-economics", "Economics"),
        ("sst-social-issues", "Social issues"),
    ]},
    {"slug": "rme", "name": "Religious & Moral Education", "topics": [
        ("rme-christianity", "Christianity"), ("rme-islam", "Islam"),
        ("rme-traditional-religion", "Traditional religion"), ("rme-moral-values", "Moral values"),
        ("rme-worship", "Worship"), ("rme-festivals", "Religious festivals"),
    ]},
    {"slug": "bdt", "name": "Basic Design & Technology", "topics": [
        ("bdt-woodwork", "Woodwork"), ("bdt-metalwork", "Metalwork"),
        ("bdt-technical-drawing", "Technical drawing"), ("bdt-electronics", "Electronics"),
        ("bdt-design", "Design and graphics"), ("bdt-tools-safety", "Tools and safety"),
        ("bdt-enterprise", "Business and entrepreneurship"), ("bdt-materials", "Material properties"),
        ("bdt-construction", "Building and construction"),
    ]},
    {"slug": "home-economics", "name": "Home Economics", "topics": [
        ("home-food-and-nutrition", "Food and nutrition"),
        ("home-clothing-and-textiles", "Clothing and textiles"),
        ("home-management", "Home management"), ("home-child-care", "Child care"),
        ("home-hygiene", "Hygiene and sanitation"), ("home-cooking", "Cooking and baking"),
    ]},
    {"slug": "ghanaian-language", "name": "Ghanaian Language & Culture", "topics": [
        ("ghc-proverbs", "Proverbs"), ("ghc-idioms", "Idioms"), ("ghc-folktales", "Folktales"),
        ("ghc-grammar", "Grammar"), ("ghc-comprehension", "Comprehension"),
        ("ghc-cultural-values", "Cultural values"), ("ghc-translation", "Translation"),
        ("ghc-vocabulary", "Vocabulary and word meaning"),
    ]},
    {"slug": "french", "name": "French", "topics": [
        ("fre-greetings", "Greetings"), ("fre-numbers", "Numbers"), ("fre-colours", "Colours"),
        ("fre-family", "Family"), ("fre-school", "School"), ("fre-verbs", "Verbs"),
        ("fre-questions", "Asking questions"), ("fre-vocabulary", "Vocabulary and word meaning"),
        ("fre-grammar", "Grammar"),
    ]},
    {"slug": "ict", "name": "ICT & Computing", "topics": [
        ("ict-basics", "Computer basics"), ("ict-hardware", "Hardware"),
        ("ict-software", "Software"), ("ict-internet-safety", "Internet, email and safety"),
        ("ict-word-processing", "Word processing"), ("ict-spreadsheets", "Spreadsheets"),
        ("ict-programming", "Programming basics"), ("ict-presentations", "Presentation software"),
        ("ict-networks", "Computer networks"),
    ]},
]
TOPICS = [t for s in SUBJECTS for t in s["topics"]]

SAMPLE_QUESTIONS = [
    {
        "prompt": "If 3x + 7 = 22, what is the value of x?",
        "options": [("A", "5", True), ("B", "7", False), ("C", "9", False), ("D", "15", False)],
        "explanation": "Subtract 7 from both sides: 3x = 15. Divide by 3: x = 5. Check: 3(5) + 7 = 22.",
    }
]


def inventory() -> dict:
    """Years are indexed from the local archive; PDF links point at files we copy into the site."""
    safe_by_year = {
        2024: ["BECE2024_MATHEMATICS_ACTUAL_PAPER.pdf", "BECE2024_Mathematics_Paper2_Essay.pdf"],
        2025: ["BECE-2025-Mathematics-Paper1-OBJECTIVE-40-questions.pdf",
               "BECE-2025-Mathematics-Paper2-ESSAY-questions.pdf"],
    }
    years = []
    for y in YEARS:
        files = safe_by_year.get(y, [])
        papers = [
            {"no": 1, "label": "Paper 1 · Objective", "file": files[0] if files else None},
            {"no": 2, "label": "Paper 2 · Essay", "file": files[1] if len(files) > 1 else None},
        ]
        years.append({"year": y, "papers": papers})
    subjects = [
        {"slug": s["slug"], "name": s["name"],
         "topics": [{"slug": slug, "name": name, "subject": s["slug"]} for slug, name in s["topics"]]}
        for s in SUBJECTS
    ]
    return {
        "years": years,
        "subjects": subjects,
        "topics": [t for s in subjects for t in s["topics"]],
        "questions": SAMPLE_QUESTIONS,
    }


def load_data(force: bool = False) -> dict:
    if force or not DATA.exists():
        DATA.parent.mkdir(parents=True, exist_ok=True)
        data = inventory()
        DATA.write_text(json.dumps(data, indent=2))
        return data
    return json.loads(DATA.read_text())


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render(rel: str, title: str, content: str, active: str = "") -> None:
    depth = rel.count("/")
    prefix = "../" * depth if depth else ""
    active_attr = lambda key: 'aria-current="page"' if active == key else ""
    quiz_scripts = ""
    if rel in {"index.html", "practice.html", "search.html"}:
        bank_script = "daily-questions.js" if rel == "index.html" else "questions.js"
        quiz_scripts = (f'  <script src="{prefix}assets/quiz-core.js" defer></script>\n'
                        f'  <script src="{prefix}assets/math-notation.js" defer></script>\n'
                        f'  <script src="{prefix}assets/{bank_script}" defer></script>\n')
    base = ""
    if rel == "404.html" and os.environ.get("EMMAUS_PUBLIC"):
        base = '  <base href="/emmaus-passquestions/">\n'
    html = (TEMPLATE
            .replace("{{BASE_TAG}}", base)
            .replace("{{QUIZ_SCRIPTS}}", quiz_scripts)
            .replace("{{ROOT}}", prefix)
            .replace("{{TITLE}}", esc(title))
            .replace("{{ACTIVE_BECE}}", active_attr("bece"))
            .replace("{{ACTIVE_TOPICS}}", active_attr("topics"))
            .replace("{{ACTIVE_LEADERBOARD}}", active_attr("leaderboard"))
            .replace("{{ACTIVE_ABOUT}}", active_attr("about"))
            .replace("{{ACTIVE_PRACTICE}}", active_attr("practice"))
            .replace("{{ACTIVE_SEARCH}}", active_attr("search"))
            .replace("{{CONTENT}}", content))
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)


SUBJECT_ART = {
    "mathematics": ("∑", "mint"), "english": ("Aa", "plum"),
    "integrated-science": ("✣", "gold"), "social-studies": ("◎", "blue"),
    "ict": ("⌘", "blue"), "bdt": ("⌁", "gold"),
    "home-economics": ("◇", "plum"), "ghanaian-language": ("Ɔ", "mint"),
    "french": ("Ç", "blue"), "rme": ("✦", "gold"),
}


def subject_cards(data: dict, questions: list, prefix: str) -> str:
    ranked = []
    for subject in data["subjects"]:
        slug, name = subject["slug"], esc(subject["name"])
        count = sum(q["subject"] == slug for q in questions)
        glyph, tone = SUBJECT_ART.get(slug, ("✦", "gold"))
        status = f"{count:,} practice questions" if count else "Topic list only"
        ranked.append((bool(count), f'''<a class="subject-card" href="{prefix}{slug}.html">
          <span class="subject-icon {tone}" aria-hidden="true">{glyph}</span>
          <span class="subject-details"><strong>{name}</strong><small>{status}</small></span>
          <span class="entry-arrow" aria-hidden="true">→</span></a>'''))
    return ''.join(card for _, card in sorted(ranked, key=lambda item: not item[0]))


def page_intro(kicker: str, title: str, lead: str, actions: str = "", crumbs: str = "") -> str:
    return f'''<div class="page-intro">{f'<nav class="crumbs" aria-label="Breadcrumb">{crumbs}</nav>' if crumbs else ''}
      <div class="eyebrow">{kicker}</div><h1>{title}</h1><p class="lead">{lead}</p>
      {f'<div class="card-actions">{actions}</div>' if actions else ''}</div>'''


def archive_list(data: dict, questions: list, prefix: str = "") -> str:
    counts = {(q["year"], q["paper"]) for q in questions if q["subject"] == "mathematics"}
    rows = []
    for y in sorted(data["years"], key=lambda y: y["year"], reverse=True):
        year = y["year"]
        papers = ''.join(f'''<a class="paper-choice" href="{prefix}papers/{year}/paper-{p["no"]}.html">
          <strong>Paper {p["no"]}</strong><small>{("Objective practice" if p["no"] == 1 else "MCQ revision") if (year, p["no"]) in counts else "Archive listing"}</small>
          <span aria-hidden="true">→</span></a>''' for p in y["papers"])
        rows.append(f'<div class="archive-year"><h3>{year}</h3><div class="paper-pair">{papers}</div></div>')
    return '<div class="archive-list">' + ''.join(rows) + '</div>'


def qotd(data: dict) -> str:
    return '''<div class="q-card" data-quiz data-qotd>
      <div class="q-head"><span class="eyebrow">Daily warm-up</span><span class="muted small">One multiple-choice question</span></div>
      <h3 class="q-text">Loading today’s question…</h3><div class="options"></div>
      <noscript><p>Enable JavaScript to answer here, or <a href="bece/index.html">browse subjects</a>.</p></noscript>
      <div class="verdict hidden" data-verdict aria-live="polite"></div>
      <div class="explanation hidden" data-explanation></div>
      <div class="gate hidden" data-gate><a class="btn btn-primary" data-qotd-practice href="practice.html">Practise this set</a></div>
    </div>'''


def home(data: dict, questions: list) -> str:
    return f'''<section class="hero"><div class="wrap hero-grid">
      <div class="hero-copy"><span class="eyebrow hero-label"><span></span> Emmaus • BECE revision</span>
      <h1>Small steps to<br class="hero-break"> <em>BECE confidence.</em></h1>
      <p class="lead">Practise past questions and revision exercises, one question at a time. Pick a subject, check your answers, and see what to work on next.</p>
      <div class="hero-actions"><a class="btn btn-primary" href="practice.html">Start practising <span aria-hidden="true">→</span></a>
      <a class="btn btn-outline" href="#subjects">Browse subjects</a></div>
      <p class="hero-foot">Free to use <span></span> No account needed</p></div>
      <div class="hero-art" aria-hidden="true"><svg width="480" height="354" viewBox="0 0 480 354" fill="none">
        <defs><pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#8CB6A6" opacity=".38"/></pattern></defs>
        <rect x="8" y="12" width="453" height="330" rx="35" fill="url(#dots)"/>
        <circle cx="242" cy="173" r="133" fill="#164D45"/><circle cx="242" cy="173" r="155" stroke="#4B7968" stroke-dasharray="4 8"/>
        <path d="M56 151h23m-11-11v22m329 96h23m-11-11v22" stroke="#F1C776" stroke-width="2" stroke-linecap="round"/>
        <circle cx="407" cy="101" r="5" fill="#F1C776"/><circle cx="81" cy="274" r="4" fill="#A8C8AC"/>
        <g transform="translate(119 44) rotate(-9 107 125)"><rect x="9" y="11" width="209" height="251" rx="20" fill="#0A281F" opacity=".48"/><rect width="209" height="251" rx="20" fill="#F7F3E7"/>
        <path d="M37 0v251" stroke="#E6D7B8"/><path d="M54 55h130M54 115h130M54 231h130" stroke="#DCCFAC"/>
        <path d="M0 33h18M0 61h18M0 89h18M0 117h18M0 145h18M0 173h18M0 201h18M0 229h18" stroke="#839D83" stroke-width="5" stroke-linecap="round"/>
        <text x="55" y="37" fill="#365C4D" font-family="system-ui" font-size="12" font-weight="700" letter-spacing="2">STUDY NOTES</text>
        <text x="52" y="102" fill="#12382E" font-family="Georgia,serif" font-weight="bold" font-size="46">BECE</text>
        <path d="M57 147h86m-86 20h106m-106 20h84m-84 20h61" stroke="#A3AD97" stroke-width="4" stroke-linecap="round"/></g>
        <g transform="translate(287 208) rotate(9 66 37)"><rect x="3" y="6" width="135" height="66" rx="15" fill="#0A281F" opacity=".36"/><rect width="135" height="66" rx="15" fill="#F3CE83"/>
        <circle cx="27" cy="33" r="13" fill="#183D34"/><path d="m21 33 4 4 8-9" stroke="#F9E7B8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <text x="47" y="31" fill="#223C31" font-family="system-ui" font-size="11" font-weight="800">READY TO</text><text x="47" y="46" fill="#223C31" font-family="system-ui" font-size="11" font-weight="800">PRACTISE</text></g>
      </svg></div></div></section>
    <section class="section" id="school-assessments" aria-labelledby="assessments-title"><div class="wrap">
      <div class="card"><div class="eyebrow">For Emmaus classes</div><h2 id="assessments-title">Timed school assessments</h2>
        <p class="muted">Regular practice is still open to everyone. For a teacher-set assessment, enter the private code your teacher gave you.</p>
        <div class="card-actions"><a class="btn btn-primary" href="https://emmaus-pastquestions-assessments.rhema28bwoy.workers.dev/timed-assignment#pupil" rel="noreferrer">Enter pupil code</a>
        <a class="btn btn-outline" href="https://emmaus-pastquestions-assessments.rhema28bwoy.workers.dev/" rel="noreferrer">Staff sign-in</a></div>
      </div>
    </div></section>
    <section class="section" id="subjects"><div class="wrap">
      <div class="section-heading"><div><div class="eyebrow">Find your next lesson</div><h2>Choose a subject</h2></div>
      <a class="text-action" href="bece/topics/index.html">Browse all topics <span aria-hidden="true">→</span></a></div>
      <div class="subject-grid">{subject_cards(data, questions, "bece/")}</div>
    </div></section>
    <section class="section feature-band" id="question-of-the-day"><div class="wrap feature-grid">
      <div><div class="eyebrow">Build a study habit</div><h2>One question.<br>One small win.</h2>
      <p class="lead">Try today’s warm-up, then open a full practice set if you want to keep going.</p></div>{qotd(data)}
    </div></section>
    <section class="section"><div class="wrap"><div class="route-grid">
      <a class="route-card" href="bece/archive.html"><span class="eyebrow">1990–2026 archive</span><h2>Find a past paper</h2><p>Browse by subject and year. See linked originals and online practice separately.</p><span class="entry-arrow" aria-hidden="true">→</span></a>
      <a class="route-card" href="search.html"><span class="eyebrow">Look it up</span><h2>Search questions</h2><p>Enter a year, topic or words from a question to go straight to it.</p><span class="entry-arrow" aria-hidden="true">→</span></a>
    </div></div></section>'''


def bece_hub(data: dict, questions: list) -> str:
    intro = page_intro("Revision library", "BECE subjects &amp; papers", "Choose a subject to browse its topics, or use the paper archive to browse by subject and year.", '<a class="btn btn-outline" href="archive.html">All subjects · paper archive →</a>')
    return f'''<section class="section library-page"><div class="wrap">{intro}
      <h2>Subjects</h2><div class="subject-grid">{subject_cards(data, questions, "")}</div>
      <div id="papers" class="page-block"><div class="eyebrow">Mathematics archive</div>
      <h2>Past papers by year</h2><p class="muted">An archive listing is not always an online practice set.</p>{archive_list(data, questions)}</div>
      </div></section>'''


def topic_rows(topics: list, questions: list, prefix: str = "") -> str:
    parts = []
    for t in topics:
        count = sum(q["topic"] == t["slug"] for q in questions)
        label = (f"{count:,} question" + ("s" if count != 1 else "")) if count else "No practice set yet"
        parts.append(f'<li><a href="{prefix}{t["slug"]}.html"><strong>{esc(t["name"])}</strong><small>{label}</small><span aria-hidden="true">→</span></a></li>')
    return '<ul class="catalog-list">' + ''.join(parts) + '</ul>'


def subject_page(subject: dict, data: dict, questions: list) -> str:
    slug, name = subject["slug"], esc(subject["name"])
    bank = [q for q in questions if q["subject"] == slug]
    lead = f"{len(bank):,} practice questions. Choose a topic below or start a mixed set." if bank else "Browse the topic list. Online practice questions are not available for this subject yet."
    actions = f'<a class="btn btn-primary" href="../practice.html?subject={slug}">Practise {name} →</a>' if bank else '<a class="btn btn-outline" href="index.html">Browse other subjects</a>'
    if slug == "mathematics":
        actions += '<a class="btn btn-outline" href="#papers">Find a past paper</a>'
    intro = page_intro("BECE subject", name, lead, actions, f'<a href="index.html">Subjects</a><span aria-hidden="true">/</span><span>{name}</span>')
    archive = f'<div class="page-block" id="papers"><h2>Mathematics past papers</h2>{archive_list(data, bank)}</div>' if slug == "mathematics" else ""
    return f'<section class="section library-page"><div class="wrap">{intro}<h2>Topics in {name}</h2>{topic_rows(subject["topics"], bank, "topics/")}{archive}</div></section>'


def topics_index(data: dict, questions: list) -> str:
    by_subject = ''.join(f'<section class="topic-group"><h2 id="{s["slug"]}"><a href="../{s["slug"]}.html">{esc(s["name"])}</a></h2>{topic_rows(s["topics"], questions)}</section>' for s in data["subjects"])
    nav = ''.join(f'<a href="#{s["slug"]}">{esc(s["name"])}</a>' for s in data["subjects"])
    return f'<section class="section library-page"><div class="wrap">{page_intro("Revision library", "Browse BECE topics", "Jump to a subject to see which topics have practice questions.")}<nav class="chips" aria-label="Jump to a subject">{nav}</nav>{by_subject}</div></section>'


def topic_page(t: dict, data: dict, questions: list) -> str:
    subject = next(s for s in data["subjects"] if s["slug"] == t["subject"])
    topic_questions = [q for q in questions if q["topic"] == t["slug"]]
    subject_name, name = esc(subject["name"]), esc(t["name"])
    crumbs = f'<a href="index.html">Topics</a><span aria-hidden="true">/</span><a href="../{t["subject"]}.html">{subject_name}</a><span aria-hidden="true">/</span><span>{name}</span>'
    count = len(topic_questions)
    lead = f"{count:,} practice question{'s' if count != 1 else ''}. Start a set or try an individual question below." if count else "There are no online practice questions for this topic yet."
    actions = f'<a class="btn btn-primary" href="../../practice.html?subject={t["subject"]}&amp;topic={t["slug"]}">Start topic practice →</a>' if count else f'<a class="btn btn-outline" href="../{t["subject"]}.html">Browse {subject_name} topics</a>'
    intro = page_intro("BECE topic", name, lead, actions, crumbs)
    samples = "".join(f'''<li><a href="../../practice.html?question={quote(q["id"])}"><strong>{esc(q["prompt"])}</strong><small>{q["year"]} · Try question</small><span aria-hidden="true">→</span></a></li>''' for q in topic_questions[:6])
    examples = f'<h2>Try a sample question</h2><ul class="catalog-list samples">{samples}</ul>' if samples else ""
    archive = '<p class="page-block"><a class="text-action" href="../mathematics.html#papers">Browse Mathematics papers by year →</a></p>' if t["subject"] == "mathematics" else ""
    return f'<section class="section library-page"><div class="wrap">{intro}{examples}{archive}</div></section>'


def paper_page(year: int, paper: dict, prefix: str, practice_count: int) -> str:
    file = paper.get("file")
    online = os.environ.get("EMMAUS_PUBLIC")
    link = f'{prefix}papers/{quote(file or "BECE_Mathematics_1990-2026_MERGED.pdf")}'
    archive_copy = "The archived PDF is not published on this version of the site." if online else "The archived PDF opens in a new tab." if file else "This opens the merged Mathematics PDF, not a separate file for this year."
    archive_action = "" if online else f'<a class="btn btn-outline" href="{link}" target="_blank" rel="noopener">Open {"PDF" if file else "merged PDF"} ↗</a>'
    extra = ""
    if year == 2026:
        scan = "https://ghanaeducation.org/wp-content/uploads/2026/05/BECE-2026-MATHEMATICS-QUESTIONS.pdf"
        if paper["no"] == 1:
            archive_copy = "This external scan includes objective questions 1–40. It is separate from the online revision set."
            archive_action = f'<a class="btn btn-outline" href="{scan}#page=4" target="_blank" rel="noopener noreferrer">Open Paper 1 scan ↗</a>'
            # The key is worked independently, in the order printed in this scan.
            letters = "CACCA" "BDCCB" "DADBC" "CBCAA" "AAADB" "DDCAC" "CDAAA" "CAACA"
            if len(letters) != 40:
                raise ValueError("The 2026 objective answer check must contain 40 answers.")
            groups = "".join("<p><strong>" + str(i+1) + "–" + str(i+10) + ":</strong> "
                + " · ".join(f"{j+1} {letters[j]}" for j in range(i, i+10)) + "</p>" for i in range(0,40,10))
            extra = '<details class="card page-block"><summary>Check Paper 1 answers</summary><p>The answers below were worked independently for the linked scan. They are not a WAEC marking scheme.</p>' + groups + '</details>'
        else:
            scheme = "https://ghanaeducation.org/wp-content/uploads/2026/05/2026-BECE-MATHEMATICS-MARKING-SCHEME.pdf"
            archive_copy = "The external booklet includes the written paper, with a separate marking-scheme scan for Paper 2 only."
            archive_action = f'<a class="btn btn-outline" href="{scan}#page=2" target="_blank" rel="noopener noreferrer">Open Paper 2 scan ↗</a><a class="btn btn-outline" href="{scheme}" target="_blank" rel="noopener noreferrer">Open Paper 2 marking scheme ↗</a>'
    if practice_count:
        paper_no = paper["no"]
        label = "Practise this paper" if paper_no == 1 else "Practise related topics (MCQs)"
        subtitle = f"{practice_count} questions in the online set." if paper_no == 1 else f"{practice_count} multiple-choice revision questions. This does not mark written answers."
        if year == 2026:
            label = "Practise 2026 revision items"
            subtitle = f"{practice_count} original revision items. The scanned exam is linked separately; these questions are not from that paper."
        practice_link = f'<a class="btn btn-primary" href="{prefix}practice.html?subject=mathematics&amp;year={year}&amp;paper={paper_no}">{label} →</a>'
    else:
        subtitle = "There is no online question set for this paper yet."
        practice_link = f'<a class="btn btn-primary" href="{prefix}practice.html?subject=mathematics">Practise other years</a>'
    intro = page_intro("BECE Mathematics archive", f"{year} · {esc(paper['label'])}", "Choose online practice if it is available, or see the archive details below.", crumbs=f'<a href="{prefix}bece/mathematics.html#papers">Mathematics papers</a><span aria-hidden="true">/</span><span>{year}</span>')
    rights = "" if online else '<p class="notice">Archived BECE papers are third-party reproductions. Keep this build local until publishing rights are confirmed.</p>'
    return f'''<section class="section library-page"><div class="wrap">{intro}<div class="route-grid">
      <div class="card"><div class="eyebrow">01 · Interactive</div><h2>Practise online</h2><p>{subtitle}</p><div class="card-actions">{practice_link}</div></div>
      <div class="card"><div class="eyebrow">02 · Reference</div><h2>Archived paper</h2><p>{archive_copy}</p><div class="card-actions">{archive_action}<a class="text-action" href="{prefix}bece/mathematics.html#papers">All years →</a></div></div>
      </div>{extra}{rights}</div></section>'''


def practice_page(data: dict) -> str:
    years = "".join(f'<option value="{y["year"]}">{y["year"]}</option>' for y in reversed(data["years"]))
    subjects = "".join(f'<option value="{s["slug"]}">{esc(s["name"])}</option>' for s in data["subjects"])
    topics = "".join(f'<option value="{t["slug"]}">{esc(t["name"])}</option>' for t in data["topics"])
    return f'''<section class="section practice-page"><div class="wrap">
      {page_intro("Revision workbook", "Make time to practise", "Choose a subject and try a short set. Check your answers as you go and review them at the end.")}
      <details class="practice-settings" data-practice-settings open>
      <summary><span>Practice settings</span><small data-set-summary>Choose a set</small></summary>
      <form class="quiz-controls" data-practice-controls>
        <div class="controls-grid">
        <div class="field"><label for="practice-subject">Subject</label><select id="practice-subject" data-practice-subject><option value="">All subjects</option>{subjects}</select></div>
        <div class="field"><label for="practice-topic">Topic</label><select id="practice-topic" data-practice-topic><option value="">All topics</option>{topics}</select></div>
        <div class="field"><label for="practice-year">Year</label><select id="practice-year" data-practice-year><option value="">All years</option>{years}</select></div>
        <div class="field"><label for="practice-paper">Paper</label><select id="practice-paper" data-practice-paper><option value="">All papers</option><option value="1">Paper 1 · Objective</option><option value="2">Paper 2 topics · MCQ revision</option></select></div>
        <div class="field"><label for="practice-count">Set length</label><select id="practice-count" data-practice-count><option value="5">5 questions</option><option value="10" selected>10 questions</option><option value="0">All matching</option></select></div>
        </div><div class="controls-actions"><button class="btn btn-primary" type="submit">Start practice <span aria-hidden="true">→</span></button>
        <span class="small muted" data-practice-count-status aria-live="polite"></span></div>
      </form></details>
      <div data-quiz-runner><div class="empty-state"><span class="eyebrow">Study at your own pace</span><h2>Ready when you are</h2><p>Start a set above, or <a href="bece/index.html">browse subjects</a> first.</p></div></div>
      <details class="practice-note"><summary>About these questions and scores</summary><p>Sets include past-paper questions and original revision items. The 2026 Mathematics items are original revision, not a verified 2026 past paper. Some items have a worked explanation; others show only the recorded answer. Paper 2 practice is multiple choice, not essay marking. Best scores stay in this browser. This material is not an official WAEC publication.</p></details>
      </div></section>'''


def simple(title: str, body: str) -> str:
    return f'<section class="section"><div class="wrap"><h1 style="margin-bottom:14px">{title}</h1><div class="stack">{body}</div></div></section>'


def build() -> None:
    data = load_data()
    questions = json.loads((ROOT / "assets/data/questions.json").read_text())
    def write_bank(filename: str, bank: list, compact: bool = False) -> None:
        (ROOT / "assets" / filename).write_text(
            "(function (root, factory) { const data = factory(); "
            "if (typeof module !== 'undefined' && module.exports) module.exports = data; "
            "else root.QUESTION_BANK = data; })"
            "(typeof globalThis !== 'undefined' ? globalThis : this, function () { return "
            + json.dumps(bank, ensure_ascii=False, separators=(",", ":") if compact else None) + "; });\n",
            encoding="utf-8",
        )

    write_bank("questions.js", questions)
    questions = [q for q in questions if not q.get("needsReview")]
    # The home page only needs one year of daily prompts. Distribute them over
    # topics and the available years without copying the full practice bank.
    by_topic: dict = {}
    ordered = sorted(questions, key=lambda q: (-(int(q["year"])), q["id"]))
    for question in ordered:
        by_topic.setdefault(question["topic"], []).append(question)
    daily = []
    offsets = range(max(map(len, by_topic.values()), default=0))
    for offset in offsets:
        for topic_bank in by_topic.values():
            if offset < len(topic_bank):
                daily.append(topic_bank[offset])
                if len(daily) >= 366:
                    break
        if len(daily) >= 366:
            break
    write_bank("daily-questions.js", daily, compact=True)
    render("index.html", "Home", home(data, questions))
    render("bece/index.html", "BECE", bece_hub(data, questions), "bece")
    render("bece/archive.html", "BECE paper archive 1990–2026", archive_index(ROOT, questions), "bece")
    for s in data["subjects"]:
        render(f'bece/{s["slug"]}.html', f'BECE {s["name"]}', subject_page(s, data, questions), "bece")
    render("bece/topics/index.html", "Topics", topics_index(data, questions), "topics")
    for t in data["topics"]:
        render(f'bece/topics/{t["slug"]}.html', t["name"], topic_page(t, data, questions), "topics")
    practice_counts = {}
    for q in questions:
        if q["subject"] == "mathematics":
            key = (q["year"], q["paper"])
            practice_counts[key] = practice_counts.get(key, 0) + 1
    for y in data["years"]:
        for p in y["papers"]:
            prefix = "../../../"
            render(f'bece/papers/{y["year"]}/paper-{p["no"]}.html',
                   f'{y["year"]} {p["label"]}', paper_page(y["year"], p, prefix, practice_counts.get((y["year"], p["no"]), 0)), "bece")

    render("about.html", "About", simple("About Emmaus", '''
<p class="lead">A student should be able to prepare with the papers, whether or not their school has copies or their family can buy a bookshop edition.</p>
<p>We organise BECE Mathematics papers by year and topic, keep the marking schemes next to the questions, and make everything work on a phone with a little data. There is no payment and no signup needed to browse.</p>
<div class="card"><h3>Honest limits</h3><p>We are not affiliated with WAEC or GES. Our papers are study copies, not official publications, and we cannot promise a grade.</p></div>'''), "about")
    render("contact.html", "Contact", simple("Contact", '''
<p class="lead">There is no contact form or published contact address on this site yet.</p>
<p>If a teacher shared this site with you and you spot a mistake, tell them the subject, year and wording of the question.</p>'''))
    render("privacy.html", "Privacy", simple("Privacy policy", '''
<p class="lead">There are no accounts or analytics scripts. Your browser may save your display preference and best practice scores on this device. The site does not send those scores to a server.</p>
<p>You can remove these preferences and scores by clearing this site’s data in your browser.</p>'''))
    render("terms.html", "Terms", simple("Terms of service", '''
<p class="lead">Use the material here for your own study. Do not resell it, bulk-download it or republish it as your own.</p>
<p>BECE questions originate with WAEC. These files are third-party study reproductions kept in a local archive. Publishing or redistributing them may require permission. Check rights before making this site public.</p>
<p>Practice scores are a revision aid and not an official assessment.</p>'''))
    download_action = ('<span class="muted small">The archive stays local and is not published online.</span>'
                       if os.environ.get("EMMAUS_PUBLIC") else
                       '<a class="btn btn-primary btn-sm" href="papers/BECE_Mathematics_1990-2026_MERGED.pdf">Open merged PDF</a>')
    render("download.html", "Download", simple("Download the papers", f'''
<p class="lead">The PDF archive lives in this project folder, so it can be opened offline once the site files are on your device.</p>
<div class="card"><h3>BECE Mathematics archive</h3><p class="small">1990–2026, merged into one PDF, plus verified 2024 and 2025 papers.</p><div class="card-actions">{download_action}</div></div>
<div class="notice" style="margin-top:18px">Once downloaded, the PDF opens without a connection.</div>'''))
    render("leaderboard.html", "My progress", simple("My progress", '''
<p class="lead">See the best practice scores saved in this browser. Scores are not shared and will not follow you to another device.</p>
<div class="card"><h2>Your best scores</h2><div data-local-bests><p class="muted">Loading scores saved on this device…</p></div></div>'''), "leaderboard")
    render("sign-in.html", "No sign-in needed", simple("No sign-in needed", """
<p class="lead">Practice is free and does not require an account or a phone number.</p>
<div class="card-actions"><a class="btn btn-primary" href="practice.html">Start practising</a></div>"""))
    render("practice.html", "Practice", practice_page(data), "practice")
    links = "".join(
        f'<a class="hidden" data-searchable href="bece/papers/{y["year"]}/paper-{p["no"]}.html" data-kind="paper">{y["year"]} Mathematics {esc(p["label"])}</a>'
        for y in data["years"] for p in y["papers"]
    ) + "".join(
        f'<a class="hidden" data-searchable href="bece/{s["slug"]}.html" data-kind="subject">{esc(s["name"])}</a>'
        for s in data["subjects"]
    ) + "".join(
        f'<a class="hidden" data-searchable href="bece/topics/{t["slug"]}.html" data-kind="topic">{esc(t["name"])} · {esc(t["subject"].replace("-", " "))}</a>'
        for t in data["topics"]
    )
    render("search.html", "Search", f'''<section class="section library-page search-page"><div class="wrap">
{page_intro("Find study material", "Search past questions", "Enter a subject, topic, year or a few words from a question.")}
<form class="search-form" data-search-form role="search">
  <div class="field"><label class="sr-only" for="q">Search past questions</label><input id="q" name="q" data-search-input type="search" placeholder="Try: algebra 2022"></div><button class="btn btn-primary" type="submit">Search</button>
</form>
<div class="chips search-suggestions" aria-label="Example searches"><a href="?q=algebra">Algebra</a><a href="?q=english+2020">English 2020</a><a href="?q=ratio">Ratio</a></div>
<noscript><p>Enable JavaScript to search, or <a href="bece/index.html">browse subjects</a>.</p></noscript>
{links}<div data-search-results tabindex="-1"><div class="empty-state"><h2>What are you looking for?</h2><p>Search above or pick an example.</p></div></div>
</div></section>''', "search")
    render("404.html", "Page not found", simple("Page not found", '''
<p class="lead">We couldn’t find that page. You can still browse subjects or search for a question.</p>
<div class="card-actions"><a class="btn btn-primary btn-sm" href="index.html">Go home</a><a class="btn btn-quiet btn-sm" href="bece/index.html">Browse BECE papers</a><a class="btn btn-quiet btn-sm" href="search.html">Search</a></div>'''))

    pages = list(ROOT.rglob("*.html"))
    print(f"papers.json: {len(data['years'])} years, {len(data['topics'])} topics")
    print(f"generated {sum(page.name != 'base.html' for page in pages)} HTML pages")


if __name__ == "__main__":
    if "--inventory" in sys.argv:
        d = inventory()
        print(f"inventory: {len(d['years'])} years, {len(d['topics'])} topics")
    else:
        build()
