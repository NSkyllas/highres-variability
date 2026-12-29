"""Check references against Crossref before a text is handed over.

Usage: python3 -I .agents/skills/science-review/scripts/check_references.py FILE [FILE ...]

A .md file is read for DOI links (https://doi.org/10...). Each link must
resolve, and an author-year citation just before it ("Karger et al. (2017),
[title](https://doi.org/...)") must name the record's first author and year.

Any other file is a reference list, one reference per line, in the style
"Authors. Year. Title. Journal Volume: pages. doi:10.xxxx/yyyy". For every
DOI, the record is compared with the line: first author, number of authors,
year, volume, pages or article number, and title words. Lines without a DOI,
placeholders and odd characters are listed for a check by hand.

Records come from Crossref, or from doi.org for other registrars (DataCite).
Exits 1 when anything needs attention. Needs network access; standard
library only, so any Python 3.9+ runs it.
"""

from __future__ import annotations

import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.crossref.org/works/"
AGENT = "reference-check/1.0 (manuscript reference list check)"
DASHES = "\u2010\u2011\u2012\u2013\u2014\u2212"
ODD = {"\u2010": "U+2010 hyphen", "\ufffd": "replacement character", "[": "bracket (placeholder?)"}
TITLE_SHARE = 0.85  # share of Crossref title words that must appear in the line


def norm(s: str) -> str:
    """Lower case, accents and markup stripped, dashes to '-'."""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    for d in DASHES:
        s = s.replace(d, "-")
    return re.sub(r"[*_]", "", s).lower()


def words(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", norm(re.sub(r"<[^>]+>", " ", s)))


def fetch(url: str, accept: str = "application/json") -> dict | None:
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": accept})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def record(doi: str) -> dict | None:
    """Crossref's record, or for other registrars (DataCite) the CSL record from doi.org."""
    rec = fetch(API + urllib.parse.quote(doi))
    if rec:
        return rec["message"]
    rec = fetch("https://doi.org/" + doi, "application/vnd.citationstyles.csl+json")
    if rec and isinstance(rec.get("title"), str):
        rec["title"] = [rec["title"]]
    return rec


def year_of(rec: dict, key: str) -> int | None:
    parts = rec.get(key, {}).get("date-parts", [[None]])
    return parts[0][0] if parts and parts[0] else None


def check(line: str) -> tuple[list[str], list[str]]:
    """Problems with one reference line and notes on it; no problems when it matches Crossref."""
    problems = [f"contains {name}" for ch, name in ODD.items() if ch in line]
    m = re.search(r"\b(1[89]\d\d|20\d\d)\.", line)
    if not m:
        return problems + ["no year found"], []
    authors, year = line[: m.start()], int(m.group(1))
    d = re.search(r"doi:\s*(10\.\S+?)\.?$", line.strip())
    if not d:
        return problems + ["no DOI: check by hand"], []
    rec = record(d.group(1))
    if rec is None:
        return problems + [f"DOI {d.group(1)} not found at Crossref or doi.org"], []
    notes = []

    cr_authors = [a for a in rec.get("author", []) if "family" in a]
    if cr_authors:
        first = norm(cr_authors[0]["family"])
        if not norm(authors).startswith(first.split()[0]):
            problems.append(f"first author: Crossref has {cr_authors[0]['family']}")
        n_line = len([a for a in re.split(r",\s*|\s+&\s+", authors.strip().rstrip(".")) if a and a not in ("Jr.",)])
        if "et al" in authors:
            problems.append(f"'et al.': Crossref lists {len(cr_authors)} authors")
        elif n_line != len(cr_authors):
            problems.append(f"{n_line} authors, Crossref has {len(cr_authors)}")

    issue = year_of(rec, "published-print")
    years = {y for y in (issue, year_of(rec, "issued"), year_of(rec, "published-online")) if y}
    if year not in years:
        problems.append(f"year {year}, Crossref has {sorted(years)}")
    elif issue and year != issue:
        notes.append(f"{year} is the online year; the volume is of {issue} (journal style decides)")

    tail = line[m.end():]
    vol = rec.get("volume")
    if vol and vol != "0" and not re.search(rf"\b{re.escape(vol)}\b", tail):
        problems.append(f"volume: Crossref has {vol}")
    pages = re.sub(r"\.e\d+$", "", rec.get("page") or rec.get("article-number") or "")
    if pages and "?" not in pages and norm(pages).replace(" ", "") not in norm(tail).replace(" ", ""):
        problems.append(f"pages: Crossref has {pages}")

    title = words(rec.get("title", [""])[0])
    have = set(words(tail))
    if title and sum(w in have for w in title) / len(title) < TITLE_SHARE:
        problems.append(f"title differs: Crossref has '{rec['title'][0]}'")
    return problems, notes


LINK = re.compile(r"https?://(?:dx\.)?doi\.org/(10\.[^\s)\]>]+)")
CITE = re.compile(r"([A-Z][\w'\u2019-]+)(?:\s+(?:et al\.|and|&)[^()\d]{0,40}?)?,?\s*\(?((?:1[89]|20)\d\d)\)?[^\d]{0,40}$")


def check_link(doi: str, before: str) -> list[str]:
    """Problems with one DOI link and the author-year citation just before it."""
    rec = record(doi)
    if rec is None:
        return [f"DOI {doi} not found at Crossref or doi.org"]
    c = CITE.search(before[-90:])
    if not c:
        return []
    problems = []
    names = [norm(a.get("family") or a.get("literal") or "") for a in rec.get("author", [])]
    if names and norm(c.group(1)).split()[0] not in names[0]:
        problems.append(f"{c.group(1)}: the first author is {rec['author'][0].get('family') or names[0]}")
    years = {year_of(rec, k) for k in ("published-print", "issued", "published-online")} - {None}
    if years and int(c.group(2)) not in years:
        problems.append(f"{c.group(2)}: the record has {sorted(years)}")
    return problems


def report(label: str, problems: list[str], notes: list[str]) -> None:
    if problems or notes:
        print(label)
        for p in problems:
            print(f"    - {p}")
        for n in notes:
            print(f"    note: {n}")


def check_markdown(path: str) -> tuple[int, int]:
    n = bad = 0
    for no, line in enumerate(open(path, encoding="utf-8"), 1):
        for m in LINK.finditer(line):
            n += 1
            doi = m.group(1).rstrip(".,;")
            before = re.sub(r"\[([^\]]*)\]\($", "", line[: m.start()])
            problems = check_link(doi, before)
            time.sleep(0.2)  # be polite to the public API
            bad += bool(problems)
            report(f"{path}:{no} {doi}", problems, [])
    return n, bad


def check_list(path: str) -> tuple[int, int]:
    lines = [l.strip() for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("%")]
    bad = 0
    for line in lines:
        problems, notes = check(line)
        time.sleep(0.2)  # be polite to the public API
        bad += bool(problems)
        report(f"{line[:70]}…", problems, notes)
    return len(lines), bad


def main(paths: list[str]) -> int:
    n = bad = 0
    for path in paths:
        a, b = (check_markdown if path.endswith(".md") else check_list)(path)
        n, bad = n + a, bad + b
    print(f"{n} references, {bad} need a look")
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
