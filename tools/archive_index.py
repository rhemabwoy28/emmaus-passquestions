"""Build an evidence-separated archive. A practice entry is not proof of an original paper."""
import json
from collections import Counter, defaultdict
from html import escape
from pathlib import Path
from urllib.parse import urlencode, urlparse

SUBJECTS = dict([
    ("mathematics","Mathematics"), ("integrated-science","Science / Integrated Science"),
    ("english","English Language"), ("social-studies","Social Studies"),
    ("rme","Religious & Moral Education"), ("ict","Computing / ICT"),
    ("career-technology","Career Technology"), ("creative-arts","Creative Arts & Design"),
    ("bdt","Basic Design & Technology"), ("home-economics","Home Economics"),
    ("ghanaian-language","Ghanaian Language & Culture"), ("french","French"), ("arabic","Arabic"),
])
KINDS = {"paper":"Original paper copy","listing":"Publisher listing","marking":"Marking scheme","reference":"Syllabus / timetable"}
def archive_index(root, questions):
    records = json.loads((root/"assets/data/paper-sources.json").read_text())
    by_key = defaultdict(list)
    for row in records:
        assert row["subject"] in SUBJECTS and 1990<=row["year"]<=2026 and row["kind"] in KINDS, row
        url = urlparse(row["url"])
        assert url.scheme=="https" and url.netloc and not url.username, row
        assert row["label"] and row["publisher"],row
        by_key[row["subject"],row["year"]].append(row)
    stats = Counter((q["subject"],q["year"]) for q in questions if not q.get("needsReview"))
    official_count = sum(any(x["kind"]=="paper" for x in items) for items in by_key.values())
    def render_subject(s, name):
        rows=[]
        for year in range(2026,1989,-1):
            sources=by_key[s,year]
            links = "".join(f'<li><a href="{escape(x["url"],quote=True)}">{escape(x["label"])}</a> <small>{escape(x["publisher"])} · {KINDS[x["kind"]]}</small></li>' for x in sources)
            if not any(x["kind"]=="paper" for x in sources):
                links += '<li class="muted">No original paper copy confirmed yet</li>'
            n=stats[s,year]
            practice=f'<a href="../practice.html?{escape(urlencode({"subject":s,"year":year}),quote=True)}">{n} practice item{"s" if n!=1 else ""}</a>' if n else '<span class="muted">No online practice yet</span>'
            rows.append(f'<li data-archive-year="{year}"><strong>{year}</strong><ul>{links}</ul><div>{practice}</div></li>')
        linked=sum(any(x["kind"]=="paper" for x in by_key[s,y]) for y in range(1990,2027))
        return f'<details class="card papers-subject" id="{s}" data-paper-group><summary><strong>{escape(name)}</strong><small>{linked} years with linked paper copies</small></summary><ul class="paper-year-grid">{"".join(rows)}</ul></details>'
    subject_index=''.join(render_subject(s,n) for s,n in SUBJECTS.items())
    subject_options=''.join(f'<option value="{s}">{escape(n)}</option>' for s,n in SUBJECTS.items())
    return f'''<section class="section library-page"><div class="wrap">
      <div class="eyebrow">BECE paper archive</div><h1>Find a BECE paper, 1990–2026</h1>
      <p class="lead">Pick a subject and a year. Open a linked exam copy where we have one, or use the separate practice set to revise.</p>
      <p class="notice"><strong>Coverage is incomplete.</strong> {official_count} subject-and-year pairs have a linked original paper copy. Listing pages, marking schemes and revision exercises do not count as original papers. A missing link does not tell us whether a subject was offered that year. Independent copies are not WAEC-authenticated.</p>
      <form class="quiz-controls paper-filters" data-paper-filters hidden>
      <div class="controls-grid"><div class="field"><label for="paper-subject">Subject</label><select id="paper-subject"><option value="">All subjects</option>{subject_options}</select></div>
      <div class="field"><label for="paper-year">Year</label><select id="paper-year"><option value="">All years</option>{''.join(f'<option>{y}</option>' for y in range(2026,1989,-1))}</select></div></div>
      </form>
      <div class="stack papers-subjects">{subject_index}</div>
      <div class="notice"><p>Older subjects and language variants changed over time. We mark them as unconfirmed unless we have evidence for the specific subject, variant and year. Asante Twi and Ewe are separate papers, not substitutes.</p>
      <p><a href="https://waecgh.org/wp-content/uploads/2026/03/BECESCPC_TIMETABLE.pdf">WAEC’s 2026 timetable</a> shows the May 4–11 dates. Some 2026 copies have June on the cover, so we list these as scans with unconfirmed cover dates. In 2015, some papers were resat; match the sitting before using a generic scan.</p></div>
      </div></section><link rel="stylesheet" href="../assets/paper-archive.css"><script src="../assets/paper-archive.js" defer></script>'''
