# ritajitmajumdar1.github.io

Personal website of Ritajit Majumdar, built with [Quarto](https://quarto.org) and published to
GitHub Pages by `.github/workflows/publish.yml` on every push to `main`.

Teaching materials live on a separate site, built from the
[Teaching](https://github.com/ritajitmajumdar1/Teaching) repository:
https://ritajitmajumdar1.github.io/Teaching/

## Add a paper, talk or student

Edit a file in `data/` and push. You never need to touch HTML.

| What | File |
|---|---|
| Papers and patents (papers appear only with `selected: true`, on the home page; the full paper list is Google Scholar. Every patent appears on the Patents page) | `data/publications.yml` |
| Invited talks and tutorials (`recent: true` = home page) | `data/talks.yml` |
| Students and interns (`recent: true` = home page) | `data/mentorship.yml` |
| Highlights, education, awards, press, teaching cards | `data/profile.yml` |

Hand-written text is in `index.qmd` (hero, teaching paragraph, "A little about me"),
`patents.qmd`, `talks.qmd` and `mentorship.qmd`. Styles are in `styles/`, and navigation
and footer in `_quarto.yml`.

## Build locally

Needs Python with `pyyaml` and the [Quarto CLI](https://quarto.org/docs/get-started/).

```bash
python build.py      # writes _gen/*.md from data/*.yml
quarto preview       # live preview
```
