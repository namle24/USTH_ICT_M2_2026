"""V1 (Bases, Tableau): share of people aged 65+ by continent, 1950-2021 (population-weighted)."""
import matplotlib.pyplot as plt

from common import CONT_COLOR, CONTINENTS, INK, POP_AGES, TAB, header, load, save, source, style
from tableau_twb import Sheet, Source, write_twbx

d = load()
pop_cols = [f"pop_{a}" for a in POP_AGES]
g = d.groupby(["continent", "year"])[pop_cols].sum().reset_index()
g["population_total"] = g[pop_cols].sum(axis=1)
g["share_65plus"] = (100 * g["pop_65plus"] / g["population_total"]).round(2)
g["share_under15"] = (100 * (g["pop_0_4"] + g["pop_5_14"]) / g["population_total"]).round(2)
out = g[["continent", "year", "population_total", "pop_65plus", "share_65plus", "share_under15"]]
out.to_csv(TAB / "v1_ageing_by_continent.csv", index=False)
# Tableau: the 2021 value is written at the end of each line (Asia and South America both end at 9.4 %)
tenths = "INT(ROUND([share_65plus] * 10))"
src = Source("v1_ageing_by_continent.csv", out, colors={"continent": CONT_COLOR}, calcs={"end label": ("string", (
    'IF [year] = 2021 THEN (IF [continent] = "Asia" THEN "Asia, South America" '
    'ELSEIF [continent] <> "South America" THEN [continent] END) '
    f'+ "  " + STR(INT({tenths} / 10)) + "." + STR({tenths} % 10) + " %" END'))})
sh = Sheet("Ageing by continent", src, "Europe has aged fastest; Africa has not aged at all",
           "Share of the population aged 65 and over, by continent (population-weighted), 1950-2021")
x, y, color = sh.f("year"), sh.f("share_65plus", "avg"), sh.f("continent")
sh.cols, sh.rows = x, y
sh.axis_opt(x, "cols", "year", 1950, 2040)
sh.axis_opt(y, "rows", "population aged 65+ (% of total)", 0, 21)
sh.pane("Line", [("color", color), ("text", sh.f("end label", "attr"))],
        labels={"mark-labels-mode": "all", "mark-labels-cull": "false"},
        align={"text-align": "right", "vertical-align": "center"})
write_twbx(TAB / "v1_ageing_by_continent.twbx", [sh],
           dict(name="V1", size=(1400, 800), zones=[(sh.name, "", 0, 0, 86000, 100000),
                (sh.name, f" pane-specification-id='0' param='{color}' type-v2='color'", 86000, 0, 14000, 100000)]))

style()
fig, ax = plt.subplots(figsize=(7.2, 4.2))
ends = []
for c in CONTINENTS:
    s = g[g.continent == c]
    ax.plot(s.year, s.share_65plus, color=CONT_COLOR[c], lw=2)
    ends.append([c, s.share_65plus.iloc[-1]])
# direct labels at the line ends, nudged apart when they would overlap
ends.sort(key=lambda e: e[1])
for i in range(1, len(ends)):
    ends[i][1] = max(ends[i][1], ends[i - 1][1] + 0.85)
for c, y in ends:
    ax.text(2022.5, y, f"{c}  {g[(g.continent == c) & (g.year == 2021)].share_65plus.iloc[0]:.1f}%",
            color=INK, va="center", fontsize=8.5)
    ax.plot([2021], [g[(g.continent == c) & (g.year == 2021)].share_65plus.iloc[0]], "o", color=CONT_COLOR[c], ms=4)
ax.set_xlim(1950, 2021)
ax.set_ylim(0, 21)
ax.set_ylabel("population aged 65+ (% of total)")
header(ax, "Europe has aged fastest; Africa has not aged at all",
       "Share of the population aged 65 and over, by continent (population-weighted), 1950-2021")
source(fig, f"{d.code.nunique()} countries and territories.")
save(fig, "v1_ageing_by_continent")
print(out[out.year.isin([1950, 2021])].pivot(index="continent", columns="year", values="share_65plus"))
