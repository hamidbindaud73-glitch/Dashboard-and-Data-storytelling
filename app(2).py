import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Analisis Harapan Hidup",
    layout="wide",
)


@st.cache_data
def load_data():
    return px.data.gapminder()


df = load_data()

PALETTE = {
    "Africa": "#007f83",
    "Americas": "#5b84ad",
    "Asia": "#c68a39",
    "Europe": "#9275a5",
    "Oceania": "#788b62",
}

st.title("Analisis Harapan Hidup Antarnegara")
st.caption("Gapminder | 1952–2007 | Data historis")

tab_dash, tab_story = st.tabs(["Dashboard", "Data storytelling"])

with tab_dash:
    st.header("Eksplorasi data")
    left, right = st.columns(2)

    years = sorted(df["year"].unique().tolist())
    continents = sorted(df["continent"].unique().tolist())

    year = left.selectbox("Tahun snapshot", years, index=len(years) - 1)
    selected = right.multiselect("Benua", continents, default=continents)

    if not selected:
        st.warning("Pilih minimal satu benua.")
    else:
        history = df[df["continent"].isin(selected)]
        snapshot = history[history["year"] == year]

        a, b, c = st.columns(3)
        a.metric("Jumlah negara", snapshot["country"].nunique())
        b.metric(
            "Median harapan hidup (tahun)",
            f"{snapshot['lifeExp'].median():.2f}",
        )
        c.metric(
            "Jumlah penduduk dalam dataset",
            f"{snapshot['pop'].sum():,}",
        )
        st.caption("Median tidak dibobot menurut penduduk.")

        trend = history.groupby(
            ["year", "continent"], as_index=False
        )["lifeExp"].median()
        comparison = (
            snapshot.groupby("continent", as_index=False)["lifeExp"]
            .median()
            .sort_values("lifeExp")
        )

        fig_trend = px.line(
            trend,
            x="year",
            y="lifeExp",
            color="continent",
            markers=True,
            color_discrete_map=PALETTE,
            labels={
                "year": "Tahun",
                "lifeExp": "Median (tahun)",
                "continent": "Benua",
            },
            title="Tren median harapan hidup per benua",
        )
        fig_trend.update_layout(
            hovermode="x unified",
            template="plotly_white",
            xaxis=dict(dtick=5),
        )

        fig_bar = px.bar(
            comparison,
            x="lifeExp",
            y="continent",
            color="continent",
            orientation="h",
            color_discrete_map=PALETTE,
            labels={
                "lifeExp": "Median (tahun)",
                "continent": "Benua",
            },
            title=f"Median harapan hidup, {year}",
        )
        fig_bar.update_layout(
            showlegend=False,
            template="plotly_white",
        )

        col1, col2 = st.columns(2)
        col1.plotly_chart(fig_trend, use_container_width=True)
        col2.plotly_chart(fig_bar, use_container_width=True)
        st.caption("Tren: seluruh tahun untuk benua terpilih.")

        fig_scatter = px.scatter(
            snapshot,
            x="gdpPercap",
            y="lifeExp",
            color="continent",
            size="pop",
            hover_name="country",
            log_x=True,
            size_max=40,
            color_discrete_map=PALETTE,
            labels={
                "gdpPercap": "GDP per kapita",
                "lifeExp": "Harapan hidup (tahun)",
                "continent": "Benua",
                "pop": "Penduduk",
            },
            title=f"GDP dan harapan hidup, {year}",
        )
        fig_scatter.update_layout(template="plotly_white")
        st.plotly_chart(fig_scatter, use_container_width=True)
        st.caption("Sumber: dataset historis Gapminder (Plotly).")

with tab_story:
    st.header("Peningkatan harapan hidup dan kesenjangan")
    st.caption(
        "Cakupan tetap: seluruh negara, 1952–2007. "
        "Filter Dashboard tidak mengubah narasi."
    )

    med = df.groupby("year", as_index=False)["lifeExp"].median()
    first = med.loc[med["year"] == 1952, "lifeExp"].iloc[0]
    last = med.loc[med["year"] == 2007, "lifeExp"].iloc[0]

    st.markdown(
        f"Median antarnegara meningkat dari **{first:.2f}** "
        f"menjadi **{last:.2f} tahun** (+{last - first:.2f} tahun)."
    )

    fig_story1 = px.line(
        med,
        x="year",
        y="lifeExp",
        markers=True,
        title="Median harapan hidup antarnegara meningkat",
        labels={"year": "Tahun", "lifeExp": "Median (tahun)"},
    )
    fig_story1.update_traces(line_color="#007f83")
    fig_story1.update_layout(
        template="plotly_white",
        xaxis=dict(dtick=5),
    )
    st.plotly_chart(fig_story1, use_container_width=True)

    end = (
        df[df["year"] == 2007]
        .groupby("continent", as_index=False)
        .agg(median=("lifeExp", "median"), n=("country", "nunique"))
        .sort_values("median")
    )

    fig_story2 = px.bar(
        end,
        x="median",
        y="continent",
        orientation="h",
        text="median",
        hover_data=["n"],
        labels={
            "median": "Median (tahun)",
            "continent": "Benua",
            "n": "Jumlah negara",
        },
        title="Afrika memiliki median terendah pada 2007",
    )
    fig_story2.update_traces(
        marker_color=[
            "#007f83" if x == "Africa" else "#b7c5c9"
            for x in end["continent"]
        ],
        texttemplate="%{x:.1f}",
        textposition="outside",
    )
    fig_story2.update_layout(
        template="plotly_white",
        xaxis_range=[0, 90],
    )
    st.plotly_chart(fig_story2, use_container_width=True)

    med_africa = (
        f"{end.loc[end['continent'] == 'Africa', 'median'].iloc[0]:.2f}"
        .replace(".", ",")
    )
    med_europe = (
        f"{end.loc[end['continent'] == 'Europe', 'median'].iloc[0]:.2f}"
        .replace(".", ",")
    )

    st.markdown(
        f"Pada 2007, median Afrika sebesar {med_africa} tahun "
        f"dan Eropa {med_europe} tahun. Oceania hanya mencakup "
        "dua negara dalam dataset."
    )

    st.subheader("Kesimpulan")
    st.write(
        "Median harapan hidup antarnegara meningkat, "
        "tetapi perbedaan antarkelompok benua masih terlihat."
    )

    st.subheader("Rekomendasi")
    st.write(
        "Lakukan kajian lanjutan menggunakan data kesehatan, "
        "pendidikan, dan sosial ekonomi untuk memahami "
        "faktor yang berkaitan dengan perbedaan tersebut."
    )

    st.caption(
        "Data historis sampai 2007; median antarnegara "
        "tidak dibobot menurut penduduk. Analisis deskriptif "
        "tidak membuktikan hubungan sebab-akibat."
    )
    st.markdown(
        "Sumber: [Gapminder](https://www.gapminder.org/data/) "
        "dan dataset bawaan Plotly Express."
    )
