
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="NCL WAR ROOM",
    page_icon="⚔️",
    layout="wide"
)

# ================= DESIGN =================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Great+Vibes&family=Inter:wght@400;500;600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #ffffff;
    color: #111111;
}

header, footer {visibility: hidden;}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

.main-title {
    font-family: 'Inter', sans-serif;
    font-size: clamp(48px, 9vw, 105px);
    font-weight: 900;
    letter-spacing: -5px;
    text-align: center;
    color: #111111;
    line-height: 1.05;
    margin-top: 35px;
}

.calligraphy {
    font-family: 'Great Vibes', cursive;
    font-size: clamp(48px, 7vw, 72px);
    text-align: center;
    color: #222222;
    margin-top: 5px;
}

.welcome {
    text-align: center;
    font-size: 13px;
    letter-spacing: 9px;
    font-weight: 700;
}

.subtitle {
    text-align: center;
    color: #555555;
    font-size: 12px;
    letter-spacing: 4px;
    margin-top: 20px;
}

.hero {
    border: 1px solid #dddddd;
    border-radius: 24px;
    padding: 40px 25px;
    text-align: center;
    margin: 25px 0;
}

.section-title {
    font-size: 30px;
    font-weight: 900;
    letter-spacing: 2px;
}

.stButton > button {
    border: 1px solid #111111;
    background: #111111;
    color: #ffffff;
    border-radius: 12px;
    min-height: 50px;
    font-weight: 800;
    letter-spacing: 1px;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #ffffff;
    color: #111111;
    border: 1px solid #111111;
}

/* TROOP INPUT NUMBERS */

div[data-testid="stNumberInput"] input {
    color: #111111 !important;
    background: #ffffff !important;
    -webkit-text-fill-color: #111111 !important;
    font-size: 24px !important;
    font-weight: 800 !important;
    border: 1px solid #777777 !important;
    border-radius: 10px !important;
    min-height: 52px;
}

div[data-testid="stNumberInput"] button {
    color: #111111 !important;
    background: #eeeeee !important;
}

/* METRICS */

div[data-testid="stMetric"] {
    background: #f2f2f2 !important;
    padding: 20px;
    border: 1px solid #dddddd;
    border-radius: 16px;
}

div[data-testid="stMetricValue"] {
    color: #111111 !important;
    font-size: 30px !important;
    font-weight: 900 !important;
}

div[data-testid="stMetricLabel"] {
    color: #333333 !important;
    font-weight: 700 !important;
}

/* PROGRESS */

div[data-testid="stProgressBar"] > div {
    background: #dddddd !important;
    height: 14px;
    border-radius: 20px;
}

div[data-testid="stProgressBar"] > div > div {
    background: #222222 !important;
    border-radius: 20px;
}

/* GENERAL */

.stMarkdown, label, p {
    color: #111111;
}

hr {
    border-color: #dddddd;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #dddddd;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)


# ================= SESSION =================

if "page" not in st.session_state:
    st.session_state.page = "Welcome"

if "bear_result" not in st.session_state:
    st.session_state.bear_result = None


def go(page):
    st.session_state.page = page
    st.rerun()


# ================= WELCOME PAGE =================

if st.session_state.page == "Welcome":

    st.markdown(
        '<div class="welcome">WELCOME</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="main-title">NCL WAR ROOM</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="calligraphy">I am Human</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">ALLIANCE COMMAND CENTRE</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="hero">
        <div class="section-title">THE BATTLEFIELD</div>
        <p style="color:#666;">Your alliance operations begin here.</p>
    </div>
    """, unsafe_allow_html=True)

    _, center, _ = st.columns([1, 1, 1])

    with center:
        if st.button("ENTER WAR ROOM", use_container_width=True):
            go("Home")


# ================= MAIN MENU =================

elif st.session_state.page == "Home":

    st.markdown(
        '<div class="main-title">NCL WAR ROOM</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="calligraphy">I am Human</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">BATTLEFIELD OPERATIONS</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("## AVAILABLE OPERATIONS")

    st.markdown("""
    <div class="hero">
        <div class="section-title">BEAR TRAP</div>
        <p style="color:#666;">Troop Deployment Centre</p>
        <p style="font-size:12px;color:#888;">
        95,000 TROOPS PER MARCH
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("OPEN BEAR TRAP", use_container_width=True):
        go("Bear Trap")


# ================= BEAR TRAP =================

elif st.session_state.page == "Bear Trap":

    if st.button("← MAIN MENU"):
        go("Home")

    st.markdown(
        '<div class="calligraphy">Bear Trap</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">TROOP DEPLOYMENT CENTRE</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("## MARCH CONFIGURATION")

    st.info(
        "95,000 maximum per march | "
        "Priority: Archers → Cavalry → Infantry"
    )

    # TROOP INPUTS

    a, b, c = st.columns(3)

    with a:
        archers = st.number_input(
            "🏹 ARCHERS",
            min_value=0,
            value=0,
            step=1000,
            key="bear_archers"
        )

    with b:
        cavalry = st.number_input(
            "🐎 CAVALRY",
            min_value=0,
            value=0,
            step=1000,
            key="bear_cavalry"
        )

    with c:
        infantry = st.number_input(
            "🛡️ INFANTRY",
            min_value=0,
            value=0,
            step=1000,
            key="bear_infantry"
        )

    marches = st.number_input(
        "NUMBER OF MARCHES",
        min_value=1,
        max_value=20,
        value=1,
        step=1,
        key="bear_marches"
    )

    st.divider()

    total_troops = archers + cavalry + infantry

    x, y = st.columns(2)

    x.metric("TOTAL TROOPS", f"{total_troops:,}")
    y.metric("TOTAL MARCH CAPACITY", f"{marches * 95000:,}")

    st.markdown("### DEPLOYMENT")

    if st.button("CALCULATE MARCHES", use_container_width=True):

        remaining = {
            "Archers": int(archers),
            "Cavalry": int(cavalry),
            "Infantry": int(infantry)
        }

        rows = []

        for i in range(int(marches)):

            room = 95000

            row = {"March": i + 1}

            for troop in ("Archers", "Cavalry", "Infantry"):

                take = min(remaining[troop], room)

                row[troop] = take
                remaining[troop] -= take
                room -= take

            row["Total"] = 95000 - room
            row["Free Capacity"] = room

            rows.append(row)

        st.session_state.bear_result = {
            "rows": rows,
            "remaining": remaining,
            "deployed": sum(row["Total"] for row in rows)
        }

    result = st.session_state.bear_result

    if result:

        st.divider()

        st.markdown("## YOUR MARCHES")

        for row in result["rows"]:

            st.markdown(f"### MARCH {row['March']}")

            st.progress(row["Total"] / 95000)

            st.metric(
                "TROOPS DEPLOYED",
                f"{row['Total']:,}"
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("ARCHERS", f"{row['Archers']:,}")
            col2.metric("CAVALRY", f"{row['Cavalry']:,}")
            col3.metric("INFANTRY", f"{row['Infantry']:,}")

            st.caption(
                f"Free capacity: {row['Free Capacity']:,}"
            )

            st.divider()

        st.markdown("## FINAL SUMMARY")

        s1, s2 = st.columns(2)

        s1.metric(
            "TOTAL DEPLOYED",
            f"{result['deployed']:,}"
        )

        s2.metric(
            "TOTAL REMAINING",
            f"{sum(result['remaining'].values()):,}"
        )

        r1, r2, r3 = st.columns(3)

        r1.metric("ARCHERS LEFT", f"{result['remaining']['Archers']:,}")
        r2.metric("CAVALRY LEFT", f"{result['remaining']['Cavalry']:,}")
        r3.metric("INFANTRY LEFT", f"{result['remaining']['Infantry']:,}")

        st.dataframe(
            pd.DataFrame(result["rows"]),
            use_container_width=True,
            hide_index=True
        )

        st.success("MARCH CALCULATION COMPLETE")

    st.divider()

    st.caption("NCL WAR ROOM • ALLIANCE OPERATIONS")
