import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Music Streaming Analytics",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = Path(__file__).parent / "data"

@st.cache_data
def load_data():
    streams = pd.read_csv(DATA_DIR / "streams.csv", parse_dates=["streamed_at"])
    users = pd.read_csv(DATA_DIR / "users.csv", parse_dates=["signup_date"])
    artists = pd.read_csv(DATA_DIR / "artists.csv")
    albums = pd.read_csv(DATA_DIR / "albums.csv", parse_dates=["release_date"])
    tracks = pd.read_csv(DATA_DIR / "tracks.csv")

    # Build one analysis table from the five related CSV files.
    df = (streams
          .merge(users, on="user_id", how="left")
          .merge(tracks, on="track_id", how="left")
          .merge(albums, on="album_id", how="left", suffixes=("", "_album"))
          .merge(artists, on="artist_id", how="left"))
    df["listening_minutes"] = df["ms_played"].fillna(0) / 60000
    df["month"] = df["streamed_at"].dt.to_period("M").astype(str)
    df["hour"] = df["streamed_at"].dt.hour
    df["day"] = df["streamed_at"].dt.day_name()
    return streams, users, artists, albums, tracks, df

streams, users, artists, albums, tracks, data = load_data()

st.markdown("""
<style>
    .main {background-color: #0b1220;}
    [data-testid="stAppViewContainer"] {background: #0b1220;}
    [data-testid="stSidebar"] {background: #111b2e;}
    h1, h2, h3, p, label {color: #edf2ff;}
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #17243b, #1b2d49);
        border: 1px solid #293c5b;
        padding: 16px 18px;
        border-radius: 14px;
    }
    div[data-testid="stMetric"] label {color: #a9b8d0;}
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {color: #ffffff;}
    .subtle {color:#9eacc4; font-size:0.92rem;}
    .section {padding-top: 0.5rem;}
</style>
""", unsafe_allow_html=True)

st.title("🎧 Music Streaming Analytics")
st.markdown('<p class="subtle">A data-driven view of listening activity, audience behaviour and music performance.</p>', unsafe_allow_html=True)

# Sidebar filters
st.sidebar.title("Dashboard filters")
min_date = data["streamed_at"].min().date()
max_date = data["streamed_at"].max().date()
date_range = st.sidebar.date_input("Streaming date range", value=(min_date, max_date),
                                   min_value=min_date, max_value=max_date)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

def options_for(col):
    vals = sorted(data[col].dropna().astype(str).unique().tolist())
    return ["All"] + vals

genre = st.sidebar.selectbox("Genre", options_for("genre"))
country = st.sidebar.selectbox("Listener country", options_for("country"))
device = st.sidebar.selectbox("Device", options_for("device"))
plan = st.sidebar.selectbox("Subscription plan", options_for("plan_type"))

filtered = data[
    data["streamed_at"].dt.date.between(start_date, end_date)
].copy()
for column, choice in [("genre", genre), ("country", country),
                       ("device", device), ("plan_type", plan)]:
    if choice != "All":
        filtered = filtered[filtered[column].astype(str) == choice]

if filtered.empty:
    st.warning("No records match these filters. Change the selections in the sidebar.")
    st.stop()

# KPI row
total_streams = len(filtered)
unique_listeners = filtered["user_id"].nunique()
listening_hours = filtered["ms_played"].sum() / 3_600_000
unique_artists = filtered["artist_id"].nunique()
avg_minutes = filtered["listening_minutes"].mean()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total streams", f"{total_streams:,.0f}")
k2.metric("Unique listeners", f"{unique_listeners:,.0f}")
k3.metric("Listening hours", f"{listening_hours:,.1f}")
k4.metric("Artists streamed", f"{unique_artists:,.0f}")
k5.metric("Avg. play time", f"{avg_minutes:,.1f} min")

# Consistent chart theme
chart_template = "plotly_dark"
chart_bg = "#111b2e"
grid_color = "#263752"

def polish(fig, height=340):
    fig.update_layout(
        template=chart_template, height=height,
        paper_bgcolor=chart_bg, plot_bgcolor=chart_bg,
        margin=dict(l=20, r=20, t=48, b=20),
        legend_title_text="", font=dict(color="#e8eef9"),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor=grid_color, zerolinecolor=grid_color)
    return fig

st.markdown("### Streaming performance")
left, right = st.columns([1.55, 1])
monthly = (filtered.groupby("month", as_index=False)
           .agg(streams=("stream_id", "count"),
                listening_hours=("ms_played", lambda x: x.sum()/3_600_000)))
monthly = monthly.sort_values("month")
with left:
    fig = px.area(monthly, x="month", y="streams", markers=True,
                  title="Monthly stream volume",
                  color_discrete_sequence=["#55c2ff"])
    st.plotly_chart(polish(fig), use_container_width=True)
with right:
    genre_data = (filtered.groupby("genre", as_index=False)
                  .size().rename(columns={"size": "streams"})
                  .sort_values("streams", ascending=False))
    fig = px.pie(genre_data, names="genre", values="streams", hole=0.62,
                 title="Streams by genre",
                 color_discrete_sequence=px.colors.qualitative.Bold)
    fig.update_traces(textposition="inside", textinfo="percent")
    st.plotly_chart(polish(fig), use_container_width=True)

st.markdown("### Artists and tracks")
left, right = st.columns(2)
with left:
    top_artists = (filtered.groupby("artist_name", as_index=False)
                   .size().rename(columns={"size": "streams"})
                   .nlargest(10, "streams").sort_values("streams"))
    fig = px.bar(top_artists, x="streams", y="artist_name", orientation="h",
                 title="Top 10 artists", text="streams",
                 color="streams", color_continuous_scale="Blues")
    st.plotly_chart(polish(fig, 390), use_container_width=True)
with right:
    top_tracks = (filtered.groupby("track_name", as_index=False)
                  .size().rename(columns={"size": "streams"})
                  .nlargest(10, "streams").sort_values("streams"))
    fig = px.bar(top_tracks, x="streams", y="track_name", orientation="h",
                 title="Top 10 tracks", text="streams",
                 color="streams", color_continuous_scale="Teal")
    st.plotly_chart(polish(fig, 390), use_container_width=True)

st.markdown("### Audience insights")
c1, c2, c3 = st.columns(3)
with c1:
    plan_data = filtered.groupby("plan_type", as_index=False).size().rename(columns={"size":"streams"})
    fig = px.pie(plan_data, names="plan_type", values="streams", hole=0.55,
                 title="Streams by subscription plan",
                 color_discrete_sequence=["#55c2ff", "#9b8cff"])
    st.plotly_chart(polish(fig, 310), use_container_width=True)
with c2:
    device_data = filtered.groupby("device", as_index=False).size().rename(columns={"size":"streams"})
    fig = px.bar(device_data, x="device", y="streams", title="Streams by device",
                 color="device", color_discrete_sequence=["#55c2ff", "#9b8cff", "#43d9ad"])
    st.plotly_chart(polish(fig, 310), use_container_width=True)
with c3:
    country_data = (filtered.groupby("country", as_index=False)
                    .agg(listeners=("user_id","nunique"), streams=("stream_id","count"))
                    .nlargest(8, "listeners"))
    fig = px.bar(country_data, x="listeners", y="country", orientation="h",
                 title="Top listener countries", color="listeners",
                 color_continuous_scale="Purples")
    fig.update_layout(yaxis={"categoryorder":"total ascending"})
    st.plotly_chart(polish(fig, 310), use_container_width=True)

st.markdown("### Listening behaviour")
c1, c2 = st.columns(2)
with c1:
    hourly = filtered.groupby("hour", as_index=False).size().rename(columns={"size":"streams"})
    fig = px.line(hourly, x="hour", y="streams", markers=True,
                  title="Listening activity by hour",
                  color_discrete_sequence=["#43d9ad"])
    fig.update_xaxes(dtick=2, title="Hour of day")
    st.plotly_chart(polish(fig), use_container_width=True)
with c2:
    features = filtered[["danceability", "energy", "valence"]].mean().rename("Average score").reset_index()
    features.columns = ["Audio feature", "Average score"]
    features["Average score"] *= 100
    fig = px.bar(features, x="Audio feature", y="Average score",
                 title="Average track audio features",
                 text_auto=".1f", color="Audio feature",
                 color_discrete_sequence=["#55c2ff", "#9b8cff", "#43d9ad"])
    fig.update_yaxes(range=[0,100], title="Score (0–100)")
    st.plotly_chart(polish(fig, 340), use_container_width=True)

st.markdown("### Detailed stream records")
show_cols = ["streamed_at", "user_name", "country", "plan_type", "artist_name",
             "track_name", "genre", "device", "listening_minutes"]
table = filtered[show_cols].sort_values("streamed_at", ascending=False).copy()
table["listening_minutes"] = table["listening_minutes"].round(2)
st.dataframe(table, use_container_width=True, hide_index=True, height=360)

csv = table.to_csv(index=False).encode("utf-8")
st.download_button("⬇️ Download filtered data (CSV)", csv,
                   file_name="filtered_music_streams.csv", mime="text/csv")

st.caption("Built with Python, Streamlit, Pandas and Plotly • Data source: the five project CSV files.")
