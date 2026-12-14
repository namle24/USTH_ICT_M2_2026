import streamlit as st
import plotly.express as px

st.set_page_config(page_title="World Development Explorer", layout="wide")
gap = px.data.gapminder()

st.sidebar.header("Filters")
year = st.sidebar.slider("Year", int(gap.year.min()), int(gap.year.max()), 2007, step=5)
conts = st.sidebar.multiselect("Continents", sorted(gap.continent.unique()), default=sorted(gap.continent.unique()))
d = gap[(gap.year == year) & gap.continent.isin(conts)]
prev = gap[(gap.year == year - 5) & gap.continent.isin(conts)]

st.title("World Development Explorer")
k1, k2, k3 = st.columns(3)
k1.metric("Countries", len(d))
k2.metric("Median life expectancy", f"{d.lifeExp.median():.1f} y",
          f"{d.lifeExp.median() - prev.lifeExp.median():+.1f} vs {year-5}" if len(prev) else None)
k3.metric("Population", f"{d['pop'].sum()/1e9:.2f} bn")

c1, c2 = st.columns([3, 2])
c1.plotly_chart(px.scatter(d, x="gdpPercap", y="lifeExp", size="pop", color="continent",
                           hover_name="country", log_x=True, size_max=50), use_container_width=True)
trend = gap[gap.continent.isin(conts)].groupby(["year", "continent"], as_index=False).lifeExp.median()
c2.plotly_chart(px.line(trend, x="year", y="lifeExp", color="continent"), use_container_width=True)
st.dataframe(d.sort_values("lifeExp")[["country", "continent", "lifeExp", "gdpPercap", "pop"]], use_container_width=True)
