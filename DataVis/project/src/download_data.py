"""Download the geographic data into data/geo (already there, run only to refresh it)."""
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
CONTINENTS = ("https://ourworldindata.org/grapher/continents-according-to-our-world-in-data.csv"
              "?v=1&csvType=full&useColumnShortNames=true")
CENTROIDS = "https://developers.google.com/public-data/docs/canonical/countries_csv"
GEO = {
    "country_borders.csv": "https://raw.githubusercontent.com/geodatasource/country-borders/master/GEODATASOURCE-COUNTRY-BORDERS.CSV",
    "ne_110m_admin_0_countries.geojson": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson",
}


def fetch(url):
    return urlopen(Request(url, headers={"User-Agent": "datavis-coursework/1.0"}), timeout=120).read()


def main():
    geo = ROOT / "data/geo"
    geo.mkdir(parents=True, exist_ok=True)
    for name, url in GEO.items():
        (geo / name).write_bytes(fetch(url))
        print("downloaded", name)
    soup = BeautifulSoup(fetch(CENTROIDS), "html.parser")
    rows = [[td.get_text(strip=True) for td in tr.find_all(["td", "th"])] for tr in soup.find("table").find_all("tr")]
    pd.DataFrame(rows[1:], columns=rows[0]).to_csv(geo / "country_centroids.csv", index=False)
    print("parsed country_centroids.csv")

    names = pd.read_csv(ROOT / "data/course/population-and-demography_population_both.csv")["Country name"].unique()
    c = pd.read_csv(BytesIO(fetch(CONTINENTS))).rename(columns={"entity": "country", "owid_region": "continent"})
    c = c[c["code"].str.fullmatch(r"[A-Z]{3}", na=False) & c["country"].isin(names)]
    c[["country", "code", "continent"]].drop_duplicates("code").sort_values("country").to_csv(
        geo / "countries_continents.csv", index=False)
    print(f"countries_continents.csv: {len(c)} countries")


if __name__ == "__main__":
    main()
