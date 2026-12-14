"""Build one tidy table (country x year, 1950-2021) from the Our World in Data extracts.

Sources (downloaded 2026-12-14, see data/README.md):
  data/owid/*.csv   UN World Population Prospects (2024), processed by Our World in Data
  data/geo/*.csv    land borders (GeoDataSource) and country centroids (Google DSPL)

Output: data/processed/demography.csv  (+ data/processed/borders.csv for the network)
Usage:  python src/prepare_data.py
"""
from pathlib import Path

import pandas as pd
import pycountry

ROOT = Path(__file__).resolve().parents[1]
OWID, GEO, OUT = ROOT / "data/owid", ROOT / "data/geo", ROOT / "data/processed"
YEARS = (1950, 2021)  # period given in the project statement

POP_AGES = ["0_4", "5_14", "15_24", "25_64", "65plus"]
BIRTH_AGES = ["10_14", "15_19", "20_24", "25_29", "30_34", "35_39", "40_44", "45_49", "50_54"]


def load(name, cols):
    df = pd.read_csv(OWID / f"{name}.csv")
    return df[["code", "year", *cols.keys()]].rename(columns=cols)


def main():
    pop = load("population", {"population_historical": "population"})
    ages = load("population-by-age-group",
                {f"population__sex_all__age_{a}__variant_estimates": f"pop_{a}" for a in POP_AGES})
    births = load("births-by-age-of-mother",
                  {f"births__sex_all__age_{a}__variant_estimates": f"births_{a}" for a in BIRTH_AGES})
    le = load("life-expectancy", {"life_expectancy_0": "life_expectancy"})
    tfr = load("fertility-rate-with-projections", {"fertility_rate__sex_all__age_all__variant_estimates": "fertility_rate"})
    med = load("median-age", {"median_age__sex_all__age_all__variant_estimates": "median_age"})

    names = pd.read_csv(OWID / "population.csv")[["entity", "code"]].drop_duplicates("code")
    cont = pd.read_csv(OWID / "continents-according-to-our-world-in-data.csv")[["code", "owid_region"]]
    cont = cont.rename(columns={"owid_region": "continent"})

    df = pop
    for other in (ages, births, le, tfr, med):
        df = df.merge(other, on=["code", "year"], how="left")
    # countries only: ISO-3 codes (OWID aggregates use OWID_* codes or no code)
    df = df[df["code"].str.fullmatch(r"[A-Z]{3}", na=False)]
    df = df[df["year"].between(*YEARS)]
    df = df.merge(names, on="code").merge(cont, on="code", how="left")

    # derived shares (in %), the comparable quantities between countries of different sizes
    tot = df[[f"pop_{a}" for a in POP_AGES]].sum(axis=1)
    for a in POP_AGES:
        df[f"share_pop_{a}"] = 100 * df[f"pop_{a}"] / tot
    btot = df[[f"births_{a}" for a in BIRTH_AGES]].sum(axis=1)
    df["births_total"] = btot
    df["share_births_under20"] = 100 * (df["births_10_14"] + df["births_15_19"]) / btot
    df["share_births_20_34"] = 100 * df[["births_20_24", "births_25_29", "births_30_34"]].sum(axis=1) / btot
    df["share_births_35plus"] = 100 * df[["births_35_39", "births_40_44", "births_45_49", "births_50_54"]].sum(axis=1) / btot
    mid = {"10_14": 12.5, "15_19": 17.5, "20_24": 22.5, "25_29": 27.5, "30_34": 32.5,
           "35_39": 37.5, "40_44": 42.5, "45_49": 47.5, "50_54": 52.5}
    df["mean_age_mother"] = sum(df[f"births_{a}"] * m for a, m in mid.items()) / btot
    df["dependency_ratio"] = 100 * (df["pop_0_4"] + df["pop_5_14"] + df["pop_65plus"]) / (df["pop_15_24"] + df["pop_25_64"])

    # ISO-2 code and centroid (for maps and the border network)
    def iso2(c):
        x = pycountry.countries.get(alpha_3=c)
        return x.alpha_2 if x else None
    df["iso2"] = df["code"].map({c: iso2(c) for c in df["code"].unique()})
    cen = pd.read_csv(GEO / "country_centroids.csv", keep_default_na=False)[["country", "latitude", "longitude"]]
    cen = cen.rename(columns={"country": "iso2"})
    cen = cen[cen["latitude"] != ""].astype({"latitude": float, "longitude": float})
    # the DSPL table predates South Sudan (2011): approximate centroid added by hand
    cen = pd.concat([cen, pd.DataFrame([{"iso2": "SS", "latitude": 7.3, "longitude": 30.0}])], ignore_index=True)
    df = df.merge(cen, on="iso2", how="left")

    df = df.rename(columns={"entity": "country"})
    first = ["country", "code", "iso2", "continent", "year", "latitude", "longitude", "population"]
    df = df[first + [c for c in df.columns if c not in first]].sort_values(["country", "year"])
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "demography.csv", index=False, float_format="%.6g")

    # land borders between countries present in the table (undirected, one row per pair)
    b = pd.read_csv(GEO / "country_borders.csv", keep_default_na=False)
    b = b[(b["country_border_code"] != "")]
    keep = set(df["iso2"].dropna())
    b = b[b["country_code"].isin(keep) & b["country_border_code"].isin(keep)]
    pairs = {tuple(sorted(p)) for p in zip(b["country_code"], b["country_border_code"])}
    pd.DataFrame(sorted(pairs), columns=["iso2_a", "iso2_b"]).to_csv(OUT / "borders.csv", index=False)

    n = df["code"].nunique()
    print(f"{len(df)} rows, {n} countries, years {df.year.min()}-{df.year.max()}, {len(pairs)} land borders")
    print("missing continent:", sorted(df.loc[df.continent.isna(), "country"].unique()))
    print("missing centroid:", sorted(df.loc[df.latitude.isna(), "country"].unique()))
    print("missing births/ages in 2021:", int(df.query("year == 2021")[["births_total", "pop_65plus"]].isna().any(axis=1).sum()))


if __name__ == "__main__":
    main()
