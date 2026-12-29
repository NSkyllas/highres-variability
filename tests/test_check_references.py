"""Offline tests of the reference check: Crossref is replaced by a fixed record."""

from src.highres_variability import check_references as cr

RECORD = {
    "author": [{"family": "Karger"}, {"family": "Conrad"}],
    "issued": {"date-parts": [[2017]]},
    "published-print": {"date-parts": [[2017]]},
    "title": ["Climatologies at high resolution for the earth's land surface areas"],
    "volume": "4",
    "article-number": "170122",
}


def test_link_matches_its_citation(monkeypatch):
    monkeypatch.setattr(cr, "record", lambda doi: RECORD)
    assert cr.check_link("10.1038/sdata.2017.122", "Karger et al. (2017), ") == []


def test_link_with_wrong_year_and_author(monkeypatch):
    monkeypatch.setattr(cr, "record", lambda doi: RECORD)
    problems = cr.check_link("10.1038/sdata.2017.122", "Conrad et al. (2018), ")
    assert len(problems) == 2


def test_unknown_doi(monkeypatch):
    monkeypatch.setattr(cr, "record", lambda doi: None)
    assert cr.check_link("10.1/x", "") == ["DOI 10.1/x not found at Crossref or doi.org"]


def test_reference_line(monkeypatch):
    monkeypatch.setattr(cr, "record", lambda doi: RECORD)
    line = ("Karger DN, Conrad O. 2017. Climatologies at high resolution for the earth's land "
            "surface areas. Scientific Data 4: 170122. doi:10.1038/sdata.2017.122")
    assert cr.check(line) == ([], [])
    assert cr.check(line.replace("4: 170122", "5: 170122"))[0] == ["volume: Crossref has 4"]
