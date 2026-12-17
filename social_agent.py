import json

import numpy as np
import pandas as pd
import streamlit as st
from google import genai
from google.genai import types

MODEL = "gemini-2.5-flash"
client = genai.Client()  # GEMINI_API_KEY env variable se key leta hai
ss = st.session_state
st.set_page_config(page_title="Social Media Agent", layout="wide")

REQUIRED = ["date", "type", "caption", "likes", "comments", "shares", "saves", "reach"]


# ---------- data ----------
def sample_data():
    rng = np.random.default_rng(1)
    n = 70
    d = pd.Timestamp("2026-09-01") + pd.to_timedelta(rng.integers(0, 100 * 24, n), unit="h")
    t = rng.choice(["Reel", "Carousel", "Image"], n, p=[0.45, 0.3, 0.25])
    base_reach = pd.Series(t).map({"Reel": 6000, "Carousel": 3000, "Image": 2000}).values
    base_er = pd.Series(t).map({"Reel": 0.06, "Carousel": 0.07, "Image": 0.04}).values
    days = (d - d.min()).days.values
    reach = (base_reach * rng.uniform(0.6, 1.5, n) * (1 + days * 0.004)).astype(int)
    er = base_er * np.where(np.isin(d.hour, [18, 19, 20, 21]), 1.3, 1.0) * rng.uniform(0.7, 1.3, n)
    inter = reach * er
    hooks = ["3 mistakes beginners make?", "My morning routine", "Day in my life",
             "Why are you not seeing results?", "New week, new goals", "Behind the scenes"]
    cap = [str(rng.choice(hooks)) + " " + "#fitness " * int(rng.integers(1, 12)) for _ in range(n)]
    return pd.DataFrame({
        "date": d, "type": t, "caption": cap,
        "likes": (inter * 0.8).astype(int), "comments": (inter * 0.05).astype(int),
        "shares": (inter * 0.05).astype(int), "saves": (inter * 0.1).astype(int),
        "reach": reach,
    })


def prepare(df):
    df.columns = [c.strip().lower() for c in df.columns]
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        st.error(f"CSV mein ye columns chahiye: {missing}")
        st.stop()
    df["date"] = pd.to_datetime(df["date"])
    df = df[df["reach"] > 0].copy()
    df["engagement_rate"] = ((df["likes"] + df["comments"] + df["shares"] + df["saves"])
                             / df["reach"] * 100).round(2)
    df["caption"] = df["caption"].astype(str)
    df["hashtags"] = df["caption"].str.count("#")
    df["caption_len"] = df["caption"].str.len()
    df["has_question"] = df["caption"].str.contains(r"\?")
    return df.sort_values("date").reset_index(drop=True)


def D():
    return ss.df


def r2(x):
    return None if pd.isna(x) else round(float(x), 2)


# ---------- agent tools (Gemini inhe khud call karega) ----------
def top_posts(n: int = 5, by: str = "engagement_rate") -> list:
    """Top n posts sorted by a metric: engagement_rate, reach, saves, shares, likes or comments."""
    d = D()
    if by not in d.columns:
        by = "engagement_rate"
    out = d.nlargest(n, by)[["date", "type", "caption", "reach", "engagement_rate", "saves", "shares"]].copy()
    out["date"] = out["date"].dt.strftime("%Y-%m-%d %H:%M")
    out["caption"] = out["caption"].str[:80]
    return out.to_dict("records")


def format_performance() -> dict:
    """Post count, average reach and average engagement rate for each format (Reel, Carousel, Image)."""
    g = D().groupby("type").agg(posts=("reach", "size"), avg_reach=("reach", "mean"),
                                avg_engagement_rate=("engagement_rate", "mean")).round(2)
    return g.to_dict("index")


def best_posting_times() -> dict:
    """Average engagement rate by weekday and by hour of day."""
    d = D()
    day = d.groupby(d["date"].dt.day_name())["engagement_rate"].mean().round(2)
    hr = d.groupby(d["date"].dt.hour)["engagement_rate"].mean().round(2)
    return {"by_weekday": day.to_dict(), "by_hour": {str(k): v for k, v in hr.to_dict().items()}}


def engagement_trend() -> dict:
    """Weekly engagement rate trend, slope per week, and last 4 weeks vs previous 4 weeks change in percent."""
    w = D().set_index("date")["engagement_rate"].resample("W").mean().dropna().round(2)
    slope = float(np.polyfit(np.arange(len(w)), w.values, 1)[0]) if len(w) > 1 else 0.0
    last = w.iloc[-4:].mean()
    prev = w.iloc[-8:-4].mean() if len(w) > 4 else np.nan
    change = round(float((last - prev) / prev * 100), 1) if pd.notna(prev) and prev else None
    return {"weekly_engagement_rate": {str(k.date()): float(v) for k, v in w.items()},
            "slope_per_week": round(slope, 3), "last4_vs_prev4_change_pct": change}


def caption_patterns() -> dict:
    """How caption length, hashtag count and questions in the caption relate to engagement rate."""
    d = D()
    return {
        "corr_caption_length": r2(d["caption_len"].corr(d["engagement_rate"])),
        "corr_hashtag_count": r2(d["hashtags"].corr(d["engagement_rate"])),
        "avg_er_with_question": r2(d[d["has_question"]]["engagement_rate"].mean()),
        "avg_er_without_question": r2(d[~d["has_question"]]["engagement_rate"].mean()),
    }


TOOLS = [top_posts, format_performance, best_posting_times, engagement_trend, caption_patterns]


def ask_json(prompt):
    cfg = types.GenerateContentConfig(response_mime_type="application/json")
    return json.loads(client.models.generate_content(model=MODEL, contents=prompt, config=cfg).text)


# ---------- UI ----------
st.title("Social Media Performance & Content Agent")
up = st.sidebar.file_uploader("Instagram CSV", type="csv")
use_sample = st.sidebar.button("Sample data use karo")
niche = st.sidebar.text_input("Niche", "fitness")
goal = st.sidebar.selectbox("Goal", ["Reach", "Engagement", "Follower growth"])
ppw = st.sidebar.slider("Posts per week", 3, 7, 5)

if use_sample:
    ss.df = prepare(sample_data())
elif up:
    ss.df = prepare(pd.read_csv(up))

if "df" not in ss:
    st.info("CSV upload karo (columns: " + ", ".join(REQUIRED) + ") ya sample data use karo.")
    st.stop()

d = D()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Posts", len(d))
c2.metric("Avg engagement rate %", round(d["engagement_rate"].mean(), 2))
c3.metric("Avg reach", int(d["reach"].mean()))
c4.metric("Best format", d.groupby("type")["engagement_rate"].mean().idxmax())

left, right = st.columns(2)
left.line_chart(d.set_index("date")["engagement_rate"].resample("W").mean().rename("weekly engagement rate"))
right.bar_chart(d.groupby("type")["engagement_rate"].mean().rename("avg engagement rate"))

if st.button("Run agent analysis"):
    with st.spinner("Agent data analyse kar raha hai..."):
        cfg = types.GenerateContentConfig(
            tools=TOOLS,
            system_instruction="You are an Instagram growth analyst. Always call the tools "
                               "to get numbers. Never invent numbers.")
        ss.analysis = client.models.generate_content(
            model=MODEL,
            contents=(f"Analyse this Instagram account (niche: {niche}, goal: {goal}). Call all tools. "
                      "Then write: 1) key findings with numbers, 2) what works, 3) what to stop, "
                      "4) 5 content ideas tied to the data, 5) 3 actions to improve reach, "
                      "engagement and follower growth."),
            config=cfg).text
        ss.cal = pd.DataFrame(ask_json(
            f"Using this analysis:\n{ss.analysis}\nCreate a weekly content calendar for niche "
            f"'{niche}', goal '{goal}', with exactly {ppw} posts. Return a JSON list of objects "
            "with keys: day, time, format, idea, caption_hook, hashtags, reason."))

if "analysis" in ss:
    st.subheader("Agent analysis")
    st.markdown(ss.analysis)
    st.subheader("Weekly content calendar")
    st.dataframe(ss.cal, use_container_width=True)
    st.download_button("Calendar CSV download", ss.cal.to_csv(index=False), "content_calendar.csv")
