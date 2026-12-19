"""Cache annual KNMI daily observations and a Natural Earth boundary."""
import time

import requests

from .download import ROOT

KNMI = "https://www.daggegevens.knmi.nl/klimatologie/daggegevens"
BOUNDARY = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
            "master/geojson/ne_10m_admin_0_countries.geojson")


def acquire():
    folder = ROOT / "knmi"
    folder.mkdir(parents=True, exist_ok=True)
    boundary = ROOT / "countries.json"
    if not boundary.exists():
        response = requests.get(BOUNDARY, timeout=90)
        response.raise_for_status()
        assert response.json()["features"]
        boundary.write_bytes(response.content)
    lakes = ROOT / "lakes.json"
    if not lakes.exists():
        response = requests.get(BOUNDARY.replace("admin_0_countries", "lakes"), timeout=90)
        response.raise_for_status()
        if not response.json()["features"]:
            raise ValueError("No lakes")
        lakes.write_bytes(response.content)
    for year in range(1990, 2020):
        dest = folder / f"{year}.txt"
        if dest.exists():
            continue
        data = dict(stns="ALL", vars="TG:TN:TX:RH", start=f"{year}0101", end=f"{year}1231")
        response = requests.post(KNMI, data=data, timeout=90)
        response.raise_for_status()
        if b"STN,YYYYMMDD" not in response.content:
            raise ValueError(f"Unexpected KNMI response for {year}")
        tmp = dest.with_suffix(".tmp")
        tmp.write_bytes(response.content)
        tmp.replace(dest)
        time.sleep(0.5)


if __name__ == "__main__":
    acquire()
