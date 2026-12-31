#!/usr/bin/env python3
"""Generate the data-driven parts of the website from data/*.yml.

    python build.py        # writes _gen/*.md (included by the .qmd pages)
    quarto render          # builds _site/

To add a paper, talk or student, edit the matching file in data/. You never need to
edit HTML. The hand-written text lives in index.qmd, patents.qmd, talks.qmd and
mentorship.qmd.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
GEN = ROOT / "_gen"


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def rich(s) -> str:
    """Escape, then turn **x** into <strong>x</strong>."""
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc(s))


def load(name):
    return yaml.safe_load((ROOT / "data" / name).read_text(encoding="utf-8"))


def raw(s: str) -> str:
    return "```{=html}\n" + s.strip() + "\n```\n"


def write(name: str, s: str) -> None:
    (GEN / name).write_text(raw(s), encoding="utf-8")


def ext(url: str, text: str, cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return f'<a{c} href="{esc(url)}" target="_blank" rel="noopener">{text}</a>'


def chips(group: str, options) -> str:
    b = [f'<button class="chip active" data-group="{group}" data-value="all">All</button>']
    b += [f'<button class="chip" data-group="{group}" data-value="{v}">{esc(lbl)}</button>' for v, lbl in options]
    return '<div class="chips">' + "".join(b) + "</div>"


FILTER_JS = """
<script>
(function () {
  const root = document.currentScript.closest('.filterable') || document;
  const items = Array.from(root.querySelectorAll('[data-filter-item]'));
  const state = {};
  root.querySelectorAll('.chip').forEach(c => state[c.dataset.group] = 'all');
  const count = root.querySelector('.filter-count');
  function apply() {
    let n = 0;
    items.forEach(it => {
      const ok = Object.entries(state).every(([g, v]) =>
        v === 'all' || (it.dataset[g] || '').split(' ').includes(v));
      it.hidden = !ok; if (ok) n++;
    });
    root.querySelectorAll('[data-filter-section]').forEach(sec => {
      sec.hidden = !sec.querySelector('[data-filter-item]:not([hidden])');
    });
    if (count) count.textContent = n + ' of ' + items.length;
  }
  root.querySelectorAll('.chip').forEach(b => b.addEventListener('click', () => {
    state[b.dataset.group] = b.dataset.value;
    root.querySelectorAll('.chip[data-group="' + b.dataset.group + '"]')
        .forEach(x => x.classList.toggle('active', x === b));
    apply();
  }));
  apply();
})();
</script>"""


# ------------------------------------------------------------------ publications
VENUE_CLASS = {"arXiv": "venue-arxiv", "Journal": "venue-ieee", "Conference": "venue-conf",
               "US Patent": "venue-ieee", "US Patent App.": "venue-arxiv"}


def pub_group(p) -> str:
    if p["kind"] == "patent":
        return "granted" if p["venue"] == "US Patent" else "filed"
    return "preprint" if p["venue"] == "arXiv" else "published"


def pub_item(p) -> str:
    vcls = "venue-nature" if p.get("journal_style") == "nature" else VENUE_CLASS.get(p["venue"], "venue-ieee")
    hl = f'<span class="pub-badge-tracker">{esc(p["highlight"])}</span>' if p.get("highlight") else ""
    links = " ".join(ext(l["url"], f'[{esc(l["label"])}]', "pub-link") for l in p.get("links", []))
    cls = "pub-item pub-item-highlight" if p.get("highlight") else "pub-item"
    return f"""
<div class="{cls}" data-filter-item data-type="{pub_group(p)}" data-year="{p['year']}">
  <div class="pub-venue-row"><span class="pub-venue {vcls}">{esc(p['venue'])}</span><span class="pub-badge">{esc(p['badge'])}</span>{hl}</div>
  <div class="pub-title">{esc(p['title'])}</div>
  <div class="pub-authors">{rich(p['authors'])}</div>
  <div class="pub-meta">{esc(p['meta'])} {links}</div>
</div>"""


def build_publications(pubs) -> None:
    """Patents: all of them, on patents.qmd. Papers are not listed on the site: the home
    page shows the research highlights (data/profile.yml) and links to Google Scholar."""
    patents = [p for p in pubs if p["kind"] == "patent"]
    years = sorted({p["year"] for p in patents}, reverse=True)
    filters = f"""
<div class="filters">
  <div class="filter-row"><span class="filter-label">Status</span>{chips('type', [('granted', 'Granted'), ('filed', 'Applications')])}</div>
  <div class="filter-row"><span class="filter-label">Year</span>{chips('year', [(str(y), str(y)) for y in years])}</div>
  <div class="filter-count" aria-live="polite"></div>
</div>"""
    body = (f'<div class="filterable">{filters}'
            f'<section data-filter-section><div class="pub-list">{"".join(pub_item(p) for p in patents)}</div></section>'
            f'{FILTER_JS}</div>')
    write("patents-all.md", body)


# ------------------------------------------------------------------ talks
def talk_item(t, kind: str) -> str:
    tags = [kind]
    if t.get("keynote"):
        tags.append("keynote")
    if t.get("video"):
        tags.append("video")
    pill = '<div class="talk-type"><span class="pub-badge-tracker">Keynote</span></div>' if t.get("keynote") else ""
    venue = esc(t["venue"])
    if t.get("venue_link"):
        first, _, rest = t["venue"].partition(" · ")
        venue = ext(t["venue_link"], esc(first), "talk-link") + (f" · {esc(rest)}" if rest else "")
    date = f'<div class="talk-date">{esc(t["date"])}</div>' if t.get("date") else f'<div class="talk-date">{t["year"]}</div>'
    video = ext(t["video"], "Watch →", "talk-link") if t.get("video") else ""
    return f"""
<div class="talk-item" data-filter-item data-kind="{' '.join(tags)}" data-year="{t['year']}">
  <div class="talk-left">{pill}<div class="talk-title">{esc(t['title'])}</div><div class="talk-venue">{venue}</div></div>
  {date}{video}
</div>"""


def build_talks(talks) -> None:
    recent = [t for t in talks["invited"] if t.get("recent")]
    write("recent-talks.md", '<div class="talk-list">' + "".join(talk_item(t, "invited") for t in recent) + "</div>")
    years = sorted({t["year"] for t in talks["invited"] + talks["tutorials"]}, reverse=True)
    filters = f"""
<div class="filters">
  <div class="filter-row"><span class="filter-label">Show</span>{chips('kind', [('invited', 'Invited talks'), ('tutorial', 'Tutorials'), ('keynote', 'Keynotes'), ('video', 'With recording')])}</div>
  <div class="filter-row"><span class="filter-label">Year</span>{chips('year', [(str(y), str(y)) for y in years])}</div>
  <div class="filter-count" aria-live="polite"></div>
</div>"""
    body = (f'<div class="filterable">{filters}'
            f'<section data-filter-section><h2>Invited talks</h2><div class="talk-list">{"".join(talk_item(t, "invited") for t in talks["invited"])}</div></section>'
            f'<section data-filter-section><h2>Tutorials</h2><div class="talk-list">{"".join(talk_item(t, "tutorial") for t in talks["tutorials"])}</div></section>'
            f'{FILTER_JS}</div>')
    write("talks-all.md", body)


# ------------------------------------------------------------------ mentorship
TYPE_LABEL = {"internship": "IBM internship", "thesis": "Master's thesis", "project": "Project student", "program": "Mentoring programme"}


def paper_preview(w) -> str:
    """A paper as a preview: key figure, title, Published/Preprint, venue and year."""
    url = esc(w["url"])
    link = f'href="{url}" target="_blank" rel="noopener"'
    published = w.get("venue", "arXiv") != "arXiv"
    kind = '<span class="pv-kind k-pub">Published</span>' if published else '<span class="pv-kind k-pre">Preprint</span>'
    venue = " · ".join(str(x) for x in (w.get("venue"), w.get("year")) if x)
    arxiv = f'<a class="pv-alt" href="{esc(w["arxiv"])}" target="_blank" rel="noopener">arXiv</a>' if w.get("arxiv") else ""
    fig = ""
    if w.get("preview"):
        credit = f' title="{esc(w["credit"])}"' if w.get("credit") else ""
        fig = (f'<a class="pv-fig" {link} tabindex="-1" aria-hidden="true"{credit}>'
               f'<img src="assets/img/mentorship/{esc(w["preview"])}" alt="" loading="lazy"></a>')
    return (f'<div class="pv">{fig}<div class="pv-body"><a class="pv-title" {link}>{esc(w["title"])}</a>'
            f'<div class="pv-meta">{kind}<span class="pv-venue">{esc(venue)}</span>{arxiv}</div></div></div>')


def student_card(s) -> str:
    papers, work = [], []
    for w in s.get("work", []):
        if w.get("url"):
            papers.append(paper_preview(w))
        else:
            work.append(f'<li>{esc(w["title"])}</li>')
    notes = []
    for n in s.get("notes", []):
        if n.get("url") and n.get("link_text"):
            # link only the named phrase inside the note text
            pre, _, post = n["text"].partition(n["link_text"])
            body = esc(pre) + ext(n["url"], esc(n["link_text"])) + esc(post)
        elif n.get("url"):
            body = ext(n["url"], esc(n["text"]))
        else:
            body = esc(n["text"])
        notes.append(f'<div class="stu-note">{body}</div>')
    award = f'<span class="pub-badge-tracker">{esc(s["award"])}</span>' if s.get("award") else ""
    return f"""
<div class="stu-card{' stu-wide' if s.get('wide') else ''}" data-filter-item data-type="{s['type']}">
  <div class="stu-head"><span class="stu-name">{esc(s['name'])}</span><span class="stu-years">{esc(s['years'])}</span></div>
  <div class="stu-tags"><span class="stu-type t-{s['type']}">{TYPE_LABEL[s['type']]}</span>{award}</div>
  <div class="stu-program">{esc(s['program'])}</div>
  {f'<ul class="stu-work">{"".join(work)}</ul>' if work else ''}
  {f'<div class="pv-list">{"".join(papers)}</div>' if papers else ''}
  {''.join(notes)}
</div>"""


def has_preview(s) -> bool:
    return any(w.get("preview") for w in s.get("work", []))


def student_grid(students, cls="stu-grid") -> str:
    """Cards in a grid; two neighbouring cards without previews share one cell, stacked."""
    out, i = [], 0
    while i < len(students):
        s = students[i]
        nxt = students[i + 1] if i + 1 < len(students) else None
        if nxt and not has_preview(s) and not has_preview(nxt) and not s.get("wide") and not nxt.get("wide"):
            out.append(f'<div class="stu-stack">{student_card(s)}{student_card(nxt)}</div>')
            i += 2
        else:
            out.append(student_card(s))
            i += 1
    return f'<div class="{cls}">{"".join(out)}</div>'


def intern_box(intro) -> str:
    return f"""
<div class="intern-cta">
  <div class="intern-cta-text"><span class="intern-cta-label">{esc(intro['title'])}</span>{esc(intro['text'])}</div>
  <a class="intern-cta-btn" href="{esc(intro['link'])}" target="_blank" rel="noopener">Read the notes ↗</a>
</div>"""


def home_work_card(s, w) -> str:
    """Home page: one paper by a student, as an equal-size card (like the teaching cards)."""
    link = f'href="{esc(w["url"])}" target="_blank" rel="noopener"'
    published = w.get("venue", "arXiv") != "arXiv"
    kind = '<span class="pv-kind k-pub">Published</span>' if published else '<span class="pv-kind k-pre">Preprint</span>'
    venue = " · ".join(str(x) for x in (w.get("venue"), w.get("year")) if x)
    return f"""
<div class="swork">
  <a class="swork-img" {link} tabindex="-1" aria-hidden="true"><img src="assets/img/mentorship/{esc(w['preview'])}" alt="" loading="lazy"></a>
  <div class="swork-body">
    <div class="swork-who">{esc(s['name'])} · {TYPE_LABEL[s['type']]}</div>
    <a class="swork-title" {link}>{esc(w['title'])}</a>
    <div class="pv-meta">{kind}<span class="pv-venue">{esc(venue)}</span></div>
  </div>
</div>"""


def build_mentorship(m) -> None:
    picks = [(s, w) for s in m["students"] for w in s.get("work", []) if w.get("home") and w.get("preview")]
    write("mentorship-teaser.md", '<div class="swork-grid">' + "".join(home_work_card(s, w) for s, w in picks) + "</div>")
    write("mentorship-cta.md", intern_box(m["intro"]))
    present = [t for t in TYPE_LABEL if any(s["type"] == t for s in m["students"])]
    filters = f"""
<div class="filters">
  <div class="filter-row"><span class="filter-label">Type</span>{chips('type', [(t, TYPE_LABEL[t]) for t in present])}</div>
  <div class="filter-count" aria-live="polite"></div>
</div>"""
    write("mentorship-intro.md", intern_box(m["intro"]))
    write("mentorship-all.md", f'<div class="filterable">{filters}{student_grid(m["students"])}{FILTER_JS}</div>')


# ------------------------------------------------------------------ home page pieces
def build_profile(p) -> None:
    cards = []
    for h in p["highlights"]:
        links = " · ".join(ext(l["url"], esc(l["label"])) for l in h.get("links", []))
        fig = ""
        if h.get("figure"):
            fig = (f'<div class="hl-fig"><img src="assets/img/highlights/{esc(h["figure"])}" '
                   f'alt="Key result: {esc(h["title"])}" loading="lazy"></div>')
        cards.append(f"""
<div class="hl-card">
  {fig}
  <span class="hl-tag">{esc(h['tag'])}</span>
  <div class="hl-title">{esc(h['title'])}</div>
  <p class="hl-text">{esc(h['text'])}</p>
  <div class="hl-links">{links}</div>
</div>""")
    write("highlights.md", '<div class="hl-grid">' + "".join(cards) + "</div>")

    base = p["teaching_site"].rstrip("/") + "/"
    tcards = []
    for c in p["teaching_cards"]:
        tcards.append(f"""
<a class="tcard" href="{esc(base + c['href'])}">
  <div class="tcard-img"><img src="{esc(base + c['image'])}" alt="" loading="lazy"></div>
  <div class="tcard-body"><div class="tcard-title">{esc(c['title'])}</div><div class="tcard-desc">{esc(c['text'])}</div></div>
</a>""")
    write("teaching-cards.md", '<div class="tgrid">' + "".join(tcards) + "</div>")

    def tl_row(years, title, lines):
        meta = "<br>".join(esc(l) for l in lines)
        return (f'<div class="award-item"><div class="award-year">{esc(years)}</div>'
                f'<div><div class="award-title">{esc(title)}</div><div class="award-org">{meta}</div></div></div>')
    pos = "".join(tl_row(x["years"], x["title"], [x["detail"]]) for x in p["positions"])
    edu = "".join(tl_row(e["years"], e["title"], e.get("lines", [])) for e in p["education"])
    write("education.md", f'<h3 class="tl-head">Positions</h3><div class="simple-list">{pos}</div>'
                          f'<h3 class="tl-head">Education</h3><div class="simple-list">{edu}</div>')

    aw = "".join(
        f'<div class="award-item"><div class="award-year">{esc(a["years"])}</div>'
        f'<div><div class="award-title">{esc(a["title"])}</div><div class="award-org">{esc(a["detail"])}</div></div></div>'
        for a in p["awards"])
    write("awards.md", f'<div class="simple-list">{aw}</div>')

    pr = []
    for x in p["press"]:
        badge = f'<span class="press-badge">{esc(x["badge"])}</span>' if x.get("badge") else ""
        cls = "press-item press-item-highlight" if x.get("badge") else "press-item"
        pr.append(f'<a href="{esc(x["url"])}" target="_blank" rel="noopener" class="{cls}">'
                  f'<div class="press-source">{badge}{esc(x["source"])}</div><div class="press-title">{esc(x["title"])}</div></a>')
    write("press.md", "<div>" + "".join(pr) + "</div>")


def main() -> None:
    GEN.mkdir(exist_ok=True)
    for f in GEN.glob("*.md"):
        f.unlink()
    build_publications(load("publications.yml"))
    build_talks(load("talks.yml"))
    build_mentorship(load("mentorship.yml"))
    build_profile(load("profile.yml"))
    print("Generated", ", ".join(sorted(f.name for f in GEN.glob("*.md"))))


if __name__ == "__main__":
    main()
