import plotly.express as px
import streamlit as st

st.set_page_config(page_title="World Development Explorer", layout="wide")
gap = px.data.gapminder()
CONTINENTS = sorted(gap.continent.unique())
COLORS = dict(zip(CONTINENTS, px.colors.qualitative.Safe))   # one colour per continent, everywhere

st.sidebar.header("Filters")
year = st.sidebar.select_slider("Year", options=sorted(gap.year.unique()), value=2007)
conts = st.sidebar.multiselect("Continents", CONTINENTS, default=CONTINENTS)
metric = st.sidebar.radio("Map indicator", ["lifeExp", "gdpPercap"],
                          format_func={"lifeExp": "Life expectancy", "gdpPercap": "GDP per capita"}.get)
if not conts:
    st.warning("Select at least one continent."); st.stop()

sel = gap[gap.continent.isin(conts)]
d, prev = sel[sel.year == year], sel[sel.year == year - 5]

st.title("World Development Explorer")
st.caption(f"Gapminder data - {year} - {', '.join(conts)}")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Countries", len(d))
k2.metric("Median life expectancy", f"{d.lifeExp.median():.1f} y",
          f"{d.lifeExp.median() - prev.lifeExp.median():+.1f} vs {year - 5}" if len(prev) else None)
k3.metric("Median GDP / capita", f"${d.gdpPercap.median():,.0f}",
          f"{d.gdpPercap.median() / prev.gdpPercap.median() - 1:+.1%}" if len(prev) else None)
k4.metric("Population", f"{d['pop'].sum() / 1e9:.2f} bn")

m1, m2 = st.columns([3, 2])
fig_map = px.choropleth(d, locations="iso_alpha", color=metric, hover_name="country",
                        color_continuous_scale="viridis", projection="natural earth")
fig_map.update_layout(margin=dict(l=0, r=0, t=30, b=0), title="Map")
m1.plotly_chart(fig_map, use_container_width=True)

trend = sel.groupby(["year", "continent"], as_index=False).lifeExp.median()
fig_tr = px.line(trend, x="year", y="lifeExp", color="continent", color_discrete_map=COLORS,
                 labels={"lifeExp": "median life expectancy"}, title="Trend")
fig_tr.add_vline(x=year, line_dash="dash", line_color="grey")
m2.plotly_chart(fig_tr, use_container_width=True)

c1, c2 = st.columns([3, 2])
fig_sc = px.scatter(d, x="gdpPercap", y="lifeExp", size="pop", color="continent", hover_name="country",
                    log_x=True, size_max=50, color_discrete_map=COLORS, title="Income vs health",
                    labels={"gdpPercap": "GDP per capita (log)", "lifeExp": "life expectancy"})
c1.plotly_chart(fig_sc, use_container_width=True)
c2.subheader("Lowest life expectancy")
c2.dataframe(d.nsmallest(10, "lifeExp")[["country", "continent", "lifeExp", "gdpPercap"]],
             hide_index=True, use_container_width=True)
