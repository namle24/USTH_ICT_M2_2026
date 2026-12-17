"""Build one tidy table (country x year, 1950-2021) from the course dataset.

Sources:
  data/course/*.csv  the Population_and_Demography_Dataset given with the course (7 files)
  data/geo/*.csv     continent and ISO-3 code of each country, land borders, country centroids

Every demographic variable is computed from the course files. Three usual indicators are not in
them and are calculated here: median age (interpolation), fertility rate (sum of the fertility
rates by age) and life expectancy at birth (period life table).

Output: data/processed/demography.csv  (+ data/processed/borders.csv for the network)
Usage:  python src/prepare_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pycountry

ROOT = Path(__file__).resolve().parents[1]
COURSE, GEO, OUT = ROOT / "data/course", ROOT / "data/geo", ROOT / "data/processed"

POP_AGES = ["0_4", "5_14", "15_24", "25_64", "65plus"]
BIRTH_AGES = ["10_14", "15_19", "20_24", "25_29", "30_34", "35_39", "40_44", "45_49", "50_54"]
KEY = ["Country name", "Year"]


def read(name):
    return pd.read_csv(COURSE / f"population-and-demography_{name}.csv").set_index(KEY)


def age_table(p, prefix):
    """Population by age group, as counts per elementary group, from the columns of the course file.

    The group 20-29 is cut in 20-24 and 25-29 thanks to the column 'under the age of 25'."""
    c = lambda s: p[f"{prefix} {s}"]
    t = pd.DataFrame({
        0: c("of children under the age of 1"), 1: c("aged 1 to 4 years"), 5: c("aged 5 to 9 years"),
        10: c("aged 10 to 14 years"), 15: c("aged 15 to 19 years")})
    t[20] = c("under the age of 25") - c("of children under the age of 15") - t[15]
    t[25] = c("aged 20 to 29 years") - t[20]
    for a in range(30, 100, 10):
        t[a] = c(f"aged {a} to {a + 9} years")
    t[100] = c("older than 100 years")
    return t


def median_age(t):
    """Age that splits the population in two halves (linear interpolation inside the age group)."""
    starts = np.array(t.columns, dtype=float)
    widths = np.append(np.diff(starts), 10.0)
    v = t.to_numpy(float)
    cum = np.cumsum(v, axis=1)
    half = cum[:, -1] / 2
    i = (cum < half[:, None]).sum(axis=1)
    r = np.arange(len(v))
    before = np.where(i > 0, cum[r, i - 1], 0.0)
    return pd.Series(starts[i] + widths[i] * (half - before) / v[r, i], index=t.index)


def fertility_rate(births, women):
    """Children per woman: sum over the age groups of (births / women) x width of the group.

    The women aged 30-39 and 40-49 are given as 10-year groups, so the births are grouped in the
    same way. Births before 15 (and after 50) are added to the first (last) group."""
    b = births
    groups = [(b["10_14"] + b["15_19"], women[15], 5), (b["20_24"], women[20], 5), (b["25_29"], women[25], 5),
              (b["30_34"] + b["35_39"], women[30], 10),
              (b["40_44"] + b["45_49"] + b["50_54"], women[40], 10)]
    return sum(n * x / w for x, w, n in groups)


def life_expectancy(deaths, pop):
    """Life expectancy at birth: period life table on the age groups 0, 1-4, 5-9, ..., 90-99, 100+."""
    c = lambda s: deaths[f"Deaths {s}"]
    p = pop.copy()
    p[20] = p[20] + p[25]
    p = p.drop(columns=[25])
    d = pd.DataFrame({0: c("of children under the age of 1"), 1: c("aged 1 to 4 years"),
                      5: c("aged 5 to 9 years"), 10: c("aged 10 to 14 years"), 15: c("aged 15 to 19 years")})
    for a in range(20, 100, 10):
        d[a] = c(f"aged {a} to {a + 9} years")
    d[100] = deaths["deaths__all__100plus__records"]
    d = d.reindex(p.index)
    # last group = 90 and over: the numbers above 100 are too small to give a rate
    d[90] += d.pop(100)
    p[90] += p.pop(100)
    starts = list(p.columns)
    alive = pd.Series(1.0, index=p.index)   # l(x), share of survivors at age x
    years = pd.Series(0.0, index=p.index)   # sum of L(x), years lived
    for i, a in enumerate(starts):
        m = d[a] / p[a]
        if i == len(starts) - 1:
            years += alive / m.where(m > 0)
            break
        n = starts[i + 1] - a
        # mean number of years lived in the group by those who die in it
        ax = {0: 0.1, 1: 1.5}.get(a, n / 2)
        q = (n * m / (1 + (n - ax) * m)).clip(upper=1)
        years += n * alive * (1 - q) + ax * alive * q
        alive = alive * (1 - q)
    return years


def main():
    both, women, births, deaths = (read(n) for n in ("population_both", "population_female", "births", "deaths"))
    births = births.reindex(both.index)
    deaths = deaths.reindex(both.index)

    df = pd.DataFrame(index=both.index)
    df["population"] = both["Population"]
    df["population_density"] = read("density")["Population density"]

    # age structure: the five groups are differences of the cumulated columns of the file
    u5, u15, u25 = (both[f"Population {s}"] for s in (
        "of children under the age of 5", "of children under the age of 15", "under the age of 25"))
    working = both["Population aged 15 to 64 years"]
    df["pop_0_4"], df["pop_5_14"], df["pop_15_24"] = u5, u15 - u5, u25 - u15
    df["pop_25_64"] = working - df["pop_15_24"]
    df["pop_65plus"] = both["Population"] - u15 - working

    b = pd.DataFrame({a: births[f"Births from mothers aged {a.replace('_', ' to ')} years"] for a in BIRTH_AGES[1:-1]})
    b["10_14"], b["50_54"] = births["births__all__10_14__records"], births["births__all__50_54__records"]
    for a in BIRTH_AGES:
        df[f"births_{a}"] = b[a]

    ages = age_table(both, "Population")
    df["median_age"] = median_age(ages)
    df["fertility_rate"] = fertility_rate(b, age_table(women, "Female population"))
    df["life_expectancy"] = life_expectancy(deaths, ages)

    # shares (in %), the comparable quantities between countries of different sizes
    tot = df[[f"pop_{a}" for a in POP_AGES]].sum(axis=1)
    for a in POP_AGES:
        df[f"share_pop_{a}"] = 100 * df[f"pop_{a}"] / tot
    btot = b[BIRTH_AGES].sum(axis=1, min_count=len(BIRTH_AGES))
    df["births_total"] = btot
    df["share_births_under20"] = 100 * (b["10_14"] + b["15_19"]) / btot
    df["share_births_20_34"] = 100 * b[["20_24", "25_29", "30_34"]].sum(axis=1) / btot
    df["share_births_35plus"] = 100 * b[["35_39", "40_44", "45_49", "50_54"]].sum(axis=1) / btot
    mid = {a: int(a[:2]) + 2.5 for a in BIRTH_AGES}
    df["mean_age_mother"] = sum(b[a] * m for a, m in mid.items()) / btot
    df["dependency_ratio"] = 100 * (u15 + df["pop_65plus"]) / working

    # countries only: the regions ("World", "Africa (UN)", "High-income countries"...) have no ISO-3 code
    df = df.reset_index().rename(columns={"Country name": "country", "Year": "year"})
    ref = pd.read_csv(GEO / "countries_continents.csv")
    df = df.merge(ref, on="country", how="left")
    dropped = sorted(df.loc[df["code"].isna(), "country"].unique())
    df = df[df["code"].notna()]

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

    first = ["country", "code", "iso2", "continent", "year", "latitude", "longitude", "population"]
    df = df[first + [c for c in df.columns if c not in first]].sort_values(["country", "year"])
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "demography.csv", index=False, float_format="%.6g")

    # land borders between countries present in the table (undirected, one row per pair)
    bo = pd.read_csv(GEO / "country_borders.csv", keep_default_na=False)
    bo = bo[(bo["country_border_code"] != "")]
    keep = set(df["iso2"].dropna())
    bo = bo[bo["country_code"].isin(keep) & bo["country_border_code"].isin(keep)]
    pairs = {tuple(sorted(p)) for p in zip(bo["country_code"], bo["country_border_code"])}
    pd.DataFrame(sorted(pairs), columns=["iso2_a", "iso2_b"]).to_csv(OUT / "borders.csv", index=False)

    n = df["code"].nunique()
    print(f"{len(df)} rows, {n} countries, years {df.year.min()}-{df.year.max()}, {len(pairs)} land borders")
    print("rows of the course files without ISO-3 code (dropped):", dropped)
    print("missing continent:", sorted(df.loc[df.continent.isna(), "country"].unique()))
    print("missing centroid:", sorted(df.loc[df.latitude.isna(), "country"].unique()))
    gaps = df[df[["births_total", "life_expectancy", "fertility_rate", "median_age"]].isna().any(axis=1)]
    print("countries with missing births, deaths or rates:", sorted(gaps["country"].unique()))


if __name__ == "__main__":
    main()
