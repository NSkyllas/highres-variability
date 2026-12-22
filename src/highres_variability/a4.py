"""A4 portrait PDFs from flowing text, tables and figures. Google Chrome or Chromium does the printing."""

import html
import io
import posixpath
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import markdown
import matplotlib.pyplot as plt

WIDTH = 6.5  # inches of text between the margins
REPOSITORY = "https://github.com/NSkyllas/highres-variability/blob/pilot/"
STYLE = """
@page { size: A4; margin: 22mm 22mm 20mm;
  @top-left { content: "RUNNING"; font: 8pt FONT; color: #5d727d }
  @bottom-right { content: counter(page) " / " counter(pages); font: 8pt FONT; color: #5d727d } }
* { box-sizing: border-box }
body { margin: 0; font: 10pt/1.5 FONT; color: #17324d; -webkit-print-color-adjust: exact }
h1 { font-size: 21pt; line-height: 1.2; margin: 0 0 3mm }
h2 { font-size: 14pt; line-height: 1.25; margin: 7mm 0 2mm; break-after: avoid }
h3 { font-size: 10.5pt; color: #007f73; margin: 4mm 0 1mm; break-after: avoid }
p { margin: 0 0 2.8mm; orphans: 3; widows: 3 }
a { color: #007f73; text-decoration: none }
ul, ol { margin: 0 0 3mm; padding-left: 5mm } li { margin-bottom: 1.2mm; break-inside: avoid }
table { width: 100%; border-collapse: collapse; margin: 3mm 0 4mm; font-size: 9pt; line-height: 1.35 }
th { text-align: left; color: #007f73; vertical-align: bottom }
th, td { padding: 1.4mm 2mm 1.4mm 0; border-bottom: 0.3mm solid #dbe4e8 } td { vertical-align: top }
thead { display: table-header-group } tr, figure, .box { break-inside: avoid }
figure { margin: 3mm 0 4mm } figure img { width: 100%; display: block } figure table { margin: 0 }
figcaption { font-size: 8.5pt; line-height: 1.4; color: #5d727d; margin-top: 2mm }
.small { font-size: 8.5pt; color: #5d727d }
.box { background: #eef5f4; border-left: 1mm solid #007f73; padding: 3mm 4mm; margin: 4mm 0 }
.box p { margin: 0 } .box b { display: block; color: #007f73; font-size: 9.5pt; margin-bottom: 1mm }
.heat td, .heat th { border: 0.5mm solid white; padding: 0.9mm 0; text-align: center; vertical-align: middle }
.heat { table-layout: fixed } .heat th:first-child { width: 25% } .heat th { color: #17324d; font-size: 7pt; font-weight: 500 } .heat th[colspan] { font-weight: 700 } .heat td:first-child { text-align: right; padding-right: 2mm; white-space: nowrap }
.key { font-size: 8.5pt; margin-top: 1.5mm } .key span { margin-right: 4mm; white-space: nowrap }
.key i { display: inline-block; width: 5mm; height: 2.6mm; margin-right: 1.5mm }
.beside figure { display: grid; grid-template-columns: 85mm 1fr; gap: 6mm; align-items: end }
code { font: 8.5pt "DejaVu Sans Mono", monospace } pre { background: #f3f6f7; padding: 3mm; line-height: 1.4; break-inside: avoid }
""".replace("FONT", '"Noto Sans", "DejaVu Sans", sans-serif')


def together(text):
    """Keep units and ranges such as 25–36% on one line."""
    return re.sub(r"(?<=\d)–(?=\d)", "\u2060–\u2060", text).replace(" °C", "\u00a0°C").replace("MERRA-2", "MERRA\u20112").replace(" km", "\u00a0km")


def safe(text):
    return together(html.escape(text))


def tint(colour):
    """White or dark text, whichever reads best on this colour."""
    r, g, b = (int(colour[i : i + 2], 16) for i in (1, 3, 5))
    return "#17324d" if 0.3 * r + 0.59 * g + 0.11 * b > 150 else "#ffffff"


def heatmap(columns, names, cells, colours, key, groups=()):
    """A table with coloured cells. `groups` puts a heading above equal sets of columns."""
    head = f"<tr><th></th>{''.join(f'<th colspan={len(columns) // len(groups)}>{safe(g)}</th>' for g in groups)}</tr>" if groups else ""
    head += "<tr><th></th>" + "".join(f"<th>{safe(c)}</th>" for c in columns) + "</tr>"
    body = "".join(
        f"<tr><td>{safe(n)}</td>" + "".join(f'<td style="background:{c};color:{tint(c)}">{safe(t)}</td>' for t, c in zip(row, shade)) + "</tr>"
        for n, row, shade in zip(names, cells, colours)
    )
    legend = "".join(f'<span><i style="background:{c}"></i>{safe(t)}</span>' for t, c in key)
    return f'<table class="heat"><thead>{head}</thead><tbody>{body}</tbody></table><div class="key">{legend}</div>'


def picture(f, folder):
    """Save a figure as a drawing next to the page, and return its tag."""
    path = Path(folder) / f"figure-{len(list(Path(folder).glob('*.svg')))}.svg"
    f.savefig(path)
    plt.close(f)
    return f'<img src="{path.name}">'


def from_markdown(path):
    """A document of this repository as page text, with its relative links pointing to GitHub."""
    path = Path(path)
    text = markdown.markdown(together(path.read_text()), extensions=["tables", "fenced_code", "sane_lists"])
    full = lambda m: f'href="{REPOSITORY}{posixpath.normpath(posixpath.join(path.parent.as_posix(), m[1]))}"'
    return re.sub(r'href="(?!https?:|#)([^"]+)"', full, text)


def write(body, path, title, folder):
    """Print page text to an A4 PDF. `folder` holds the figures it uses."""
    chrome = next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chromium-browser"))), None)
    if not chrome:
        raise SystemExit("Printing the PDF needs Google Chrome or Chromium")
    page = Path(folder) / "page.html"
    page.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{safe(title)}</title><style>{STYLE.replace("RUNNING", title)}</style>{body}</html>')
    out = Path(path).resolve()
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([chrome, "--headless", "--disable-gpu", f"--user-data-dir={profile}", "--no-pdf-header-footer", f"--print-to-pdf={out}", page.as_uri()], check=True, capture_output=True, timeout=120)
