"""Generate official outputs only after the entire archive is available."""

import os
from .memory import wait_for_ram
from pathlib import Path
from .knmi_grids import fetch, ARCHIVE, schedule, filename
from .exposure import DATA, VARIABLES, OUT
from .grid_check import official, pilot
from .added_value import run
from .session_four_report import build


def main():
    key = Path(os.environ["CREDENTIALS_DIRECTORY"]) / "knmi"
    os.environ["KNMI_API_KEY"] = key.read_text().strip()
    fetch()
    del os.environ["KNMI_API_KEY"]
    if not all((ARCHIVE / k / filename(k, d)).exists() for k, d in schedule()):
        raise RuntimeError("Missing daily files")
    wait_for_ram(2048)
    pilot()
    official()
    run("knmi", VARIABLES)
    build("knmi")
    for v in VARIABLES:
        if not (OUT / f"knmi-{v}.csv").stat().st_size:
            raise RuntimeError(v)
    (DATA / "official.complete").write_text(
        "43,828 daily files processed. Review before publishing.\n"
    )


if __name__ == "__main__":
    main()
