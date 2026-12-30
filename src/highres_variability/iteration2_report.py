"""Print docs/iteration-2.md, with its figures, to reports/highres_report_iteration2_v1_2026-12-30.pdf (A4).

Figures are the Markdown's own images; an italic paragraph right after an image is its caption.
Run from the repository root: python -m src.highres_variability.iteration2_report
"""
import re
import shutil
import tempfile
from pathlib import Path

from . import a4

FIGURE = re.compile(r'<p><img alt="[^"]*" src="\.\./(results/[^"]+)" ?/?></p>\s*<p><em>(.*?)</em></p>', re.S)


def main():
    body = a4.from_markdown("docs/iteration-2.md")
    with tempfile.TemporaryDirectory() as folder:
        def figure(m):
            name = Path(m[1]).name
            shutil.copy(m[1], Path(folder) / name)
            return f'<figure><img src="{name}" style="width:100%"><figcaption>{m[2]}</figcaption></figure>'

        body, n = FIGURE.subn(figure, body)
        if "<img" in FIGURE.sub("", body) and n == 0:
            raise SystemExit("An image in docs/iteration-2.md has no caption")
        a4.write(body, "reports/highres_report_iteration2_v1_2026-12-30.pdf", "Iteration 2 · Results for discussion", folder)


if __name__ == "__main__":
    main()
