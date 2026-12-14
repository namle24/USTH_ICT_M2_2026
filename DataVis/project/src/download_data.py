"""Download the raw data used by the project (already in data/, rerun only to refresh it).

- UN World Population Prospects 2024, as published by Our World in Data (grapher CSV + metadata);
- land borders between countries (GeoDataSource, public GitHub repository);
- country centroids (Google DSPL canonical country table, an HTML page parsed into a CSV);
- country outlines, Natural Earth 1:110m (public domain).
Usage: python src/download_data.py
"""
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
OWID = ["population", "population-by-age-group", "births-by-age-of-mother", "life-expectancy",
        "fertility-rate-with-projections", "median-age", "continents-according-to-our-world-in-data"]
GEO = {
    "country_borders.csv": "https://raw.githubusercontent.com/geodatasource/country-borders/master/GEODATASOURCE-COUNTRY-BORDERS.CSV",
    "country_centroids_dspl.html": "https://developers.google.com/public-data/docs/canonical/countries_csv",
    "ne_110m_admin_0_countries.geojson": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson",
}


def get(url, path):
    req = Request(url, headers={"User-Agent": "datavis-coursework/1.0"})
    path.write_bytes(urlopen(req, timeout=120).read())
    print("downloaded", path.relative_to(ROOT))


def main():
    (ROOT / "data/owid").mkdir(parents=True, exist_ok=True)
    (ROOT / "data/geo").mkdir(parents=True, exist_ok=True)
    for s in OWID:
        get(f"https://ourworldindata.org/grapher/{s}.csv?v=1&csvType=full&useColumnShortNames=true",
            ROOT / f"data/owid/{s}.csv")
        get(f"https://ourworldindata.org/grapher/{s}.metadata.json", ROOT / f"data/owid/{s}.metadata.json")
    for name, url in GEO.items():
        get(url, ROOT / "data/geo" / name)
    soup = BeautifulSoup((ROOT / "data/geo/country_centroids_dspl.html").read_text(encoding="utf-8"), "html.parser")
    rows = [[td.get_text(strip=True) for td in tr.find_all(["td", "th"])] for tr in soup.find("table").find_all("tr")]
    pd.DataFrame(rows[1:], columns=rows[0]).to_csv(ROOT / "data/geo/country_centroids.csv", index=False)
    print("parsed data/geo/country_centroids.csv")


if __name__ == "__main__":
    main()
