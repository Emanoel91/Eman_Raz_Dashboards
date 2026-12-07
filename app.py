import json
from html import escape
from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="Eman Raz | Onchain Dashboards",
    page_icon="https://pbs.twimg.com/profile_images/2060406047391559681/sA9zPNKM_400x400.jpg",
    layout="wide",
)

BASE = Path(__file__).parent
MAX_NEW = 3  # حداکثر تعداد داشبوردهای بخش New Dashboard

# لوگوی پلتفرم‌ها کنار لینک‌های هدر (کلید = همان نام لینک در JSON)
ICONS = {
    "X": "https://cdn.simpleicons.org/x/ffffff",
    "GitHub": "https://cdn.simpleicons.org/github/ffffff",
    "Dune": "https://www.google.com/s2/favicons?domain=dune.com&sz=64",
    "LinkedIn": "https://cdn.jsdelivr.net/gh/devicons/devicon/icons/linkedin/linkedin-original.svg",
    "Telegram": "https://cdn.simpleicons.org/telegram/26A5E4",
}


@st.cache_data
def load_data():
    with open(BASE / "dashboards.json", encoding="utf-8") as f:
        return json.load(f)


data = load_data()
profile = data["profile"]
dashboards = data["dashboards"]
contact = data.get("contact")
support = data.get("support")

# جدیدترین داشبوردها (حداکثر ۳ تا) بر اساس فیلد date
newest = sorted(
    [d for d in dashboards if d.get("date")],
    key=lambda d: d["date"],
    reverse=True,
)[:MAX_NEW]
NEW_URLS = {d["url"] for d in newest}

# ---------- Styles ----------
st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem; max-width: 1250px;}
    .hero {
        padding: 2.2rem 2rem; border-radius: 20px;
        background: linear-gradient(135deg, #1B1446 0%, #0F2A4A 55%, #0B0F1A 100%);
        border: 1px solid rgba(124,92,255,.35); margin-bottom: 1.2rem;
    }
    .hero-row {display: flex; align-items: center; gap: 1.4rem; flex-wrap: wrap;}
    .avatar {
        width: 104px; height: 104px; border-radius: 50%; object-fit: cover;
        border: 3px solid rgba(124,92,255,.8);
        box-shadow: 0 0 24px rgba(124,92,255,.45);
    }
    .hero h1 {margin: 0; padding: 0; font-size: 2.4rem;}
    .hero .tag {color: #A9B4FF; font-size: 1.15rem; margin-top: .3rem;}
    .hero .bio {color: #C9D0E8; margin-top: .8rem;}
    .social a {
        display: inline-flex; align-items: center; gap: .45rem;
        margin: .8rem .5rem 0 0; padding: .35rem .9rem;
        border-radius: 999px; border: 1px solid rgba(255,255,255,.25);
        color: #fff !important; text-decoration: none; font-size: .9rem;
    }
    .social a:hover {background: rgba(124,92,255,.35);}
    .social img {width: 16px; height: 16px; object-fit: contain; border-radius: 3px;}
    .chip {
        display: inline-block; padding: .15rem .6rem; margin: 0 .3rem .3rem 0;
        border-radius: 999px; font-size: .75rem;
    }
    .chip.chain {background: rgba(124,92,255,.22); color: #C7B9FF;}
    .chip.topic {background: rgba(0,200,150,.18); color: #8CF2D2;}
    .chip.new {background: rgba(255,170,0,.2); color: #FFD27A;}
    .card-title {
        display: flex; align-items: center; gap: .55rem;
        font-size: 1.15rem; font-weight: 700; margin: .4rem 0 .2rem;
    }
    .card-title img {
        width: 30px; height: 30px; border-radius: 50%; object-fit: cover;
        background: #fff1; flex-shrink: 0;
    }
    .card-desc {color: #AEB6CF; font-size: .9rem; min-height: 2.6rem;}
    .cta {
        padding: 1.8rem 2rem; border-radius: 20px; margin: .5rem 0 1rem;
        background: linear-gradient(135deg, #2A1B6B 0%, #14335C 100%);
        border: 1px solid rgba(124,92,255,.45);
    }
    .cta h3 {margin: 0 0 .5rem; padding: 0; font-size: 1.5rem;}
    .cta p {color: #D5DAF0; margin: 0; max-width: 820px; line-height: 1.6;}
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 16px; transition: transform .15s, box-shadow .15s;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        transform: translateY(-3px); box-shadow: 0 8px 24px rgba(124,92,255,.25);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Hero ----------
links_html = ""
for name, url in profile.get("links", {}).items():
    if not url:
        continue
    icon = ICONS.get(name)
    icon_html = f'<img src="{icon}" alt="">' if icon else ""
    links_html += f'<a href="{url}" target="_blank">{icon_html}<span>{escape(name)}</span></a>'

avatar_html = (
    f'<img class="avatar" src="{profile["avatar"]}" alt="{escape(profile["name"])}">'
    if profile.get("avatar")
    else ""
)
st.markdown(
    f"""
    <div class="hero">
      <div class="hero-row">
        {avatar_html}
        <div>
          <h1>{escape(profile['name'])}</h1>
          <div class="tag">{escape(profile['tagline'])}</div>
        </div>
      </div>
      <div class="bio">{escape(profile.get('bio', ''))}</div>
      <div class="social">{links_html}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- KPIs ----------
all_chains = sorted({c for d in dashboards for c in d.get("chains", [])})
all_topics = sorted({t for d in dashboards for t in d.get("topics", [])})

stats = [{"label": "Live dashboards", "value": len(dashboards)}] + profile.get("stats", [])
for col, s in zip(st.columns(len(stats)), stats):
    col.metric(s["label"], s["value"])

st.divider()

# ---------- Filters ----------
f1, f2, f3 = st.columns([2, 2, 3])
sel_chains = f1.multiselect("Chain", all_chains)
sel_topics = f2.multiselect("Topic", all_topics)
query = f3.text_input("Search", placeholder="Search by name or description...")


def matches(d):
    if sel_chains and not set(sel_chains) & set(d.get("chains", [])):
        return False
    if sel_topics and not set(sel_topics) & set(d.get("topics", [])):
        return False
    if query:
        q = query.lower()
        if q not in d["title"].lower() and q not in d.get("description", "").lower():
            return False
    return True


def render_card(d):
    with st.container(border=True):
        img = d.get("image")
        if img and (BASE / img).exists():
            st.image(str(BASE / img), use_container_width=True)
        chips = ""
        if d["url"] in NEW_URLS:
            chips += '<span class="chip new">New</span>'
        chips += "".join(f'<span class="chip chain">{escape(c)}</span>' for c in d.get("chains", []))
        chips += "".join(f'<span class="chip topic">{escape(t)}</span>' for t in d.get("topics", []))
        logo_html = f'<img src="{d["logo"]}" alt="">' if d.get("logo") else ""
        st.markdown(
            f"""
            <div>{chips}</div>
            <div class="card-title">{logo_html}<span>{escape(d['title'])}</span></div>
            <div class="card-desc">{escape(d.get('description', ''))}</div>
            """,
            unsafe_allow_html=True,
        )
        b1, b2 = st.columns(2)
        b1.link_button("Open Dashboard", d["url"], use_container_width=True, type="primary")
        if d.get("github"):
            b2.link_button("GitHub", d["github"], use_container_width=True)


def render_grid(items, cols=3):
    for i in range(0, len(items), cols):
        row = st.columns(cols)
        for col, d in zip(row, items[i : i + cols]):
            with col:
                render_card(d)


filtering = bool(sel_chains or sel_topics or query)

# ---------- New Dashboard (حداکثر ۳ داشبورد اخیر) ----------
if newest and not filtering:
    st.subheader("🆕 New Dashboard")
    render_grid(newest, cols=3)
    st.divider()

# ---------- Featured ----------
featured = [d for d in dashboards if d.get("featured")]
if featured and not filtering:
    st.subheader("⭐ Featured")
    render_grid(featured, cols=min(3, len(featured)))
    st.divider()

# ---------- All dashboards ----------
st.subheader("All Dashboards")
items = sorted(
    [d for d in dashboards if matches(d)],
    key=lambda d: d.get("date", ""),
    reverse=True,
)
if items:
    render_grid(items, cols=3)
else:
    st.info("No dashboards match your filters.")

st.divider()

# ---------- Contact / CTA ----------
if contact:
    st.markdown(
        f"""
        <div class="cta">
          <h3>💼 {escape(contact['title'])}</h3>
          <p>{escape(contact['text'])}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c1, c2, c3, _ = st.columns([1.3, 1.6, 1.1, 2.5])
    c1.link_button(contact["button_label"], contact["button_url"], type="primary", use_container_width=True)
    if contact.get("telegram_url"):
        c2.link_button(
            contact.get("telegram_label", "Message me on Telegram"),
            contact["telegram_url"],
            type="primary",
            use_container_width=True,
        )
    li = profile.get("links", {}).get("LinkedIn")
    if li:
        c3.link_button("LinkedIn", li, use_container_width=True)

# ---------- Support / Tips ----------
if support:
    st.divider()
    st.subheader(f"☕ {support['title']}")
    st.write(support["text"])
    wallets = support.get("wallets", [])
    for i in range(0, len(wallets), 2):
        cols = st.columns(2)
        for col, w in zip(cols, wallets[i : i + 2]):
            with col:
                st.caption(f"🔹 {w['coin']}")
                st.code(w["address"], language=None)

st.caption("Built with Streamlit · Onchain data analytics by Eman Raz")
