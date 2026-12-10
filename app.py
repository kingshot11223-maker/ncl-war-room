
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="NCL WAR ROOM",
    page_icon="⚔️",
    layout="wide"
)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Great+Vibes&family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #ffffff;
    color: #111111;
}

header, footer {
    visibility: hidden;
}

.block-container {
    max-width: 1150px;
    padding-top: 2rem;
}

.calligraphy {
    font-family: 'Great Vibes', cursive;
    font-size: clamp(55px, 9vw, 100px);
    text-align: center;
    color: #111111;
    padding: 35px 0 5px 0;
}

.welcome {
    text-align: center;
    font-size: 13px;
    letter-spacing: 9px;
    font-weight: 600;
}

.subtitle {
    text-align: center;
    color: #777777;
    font-size: 12px;
    letter-spacing: 4px;
    margin-top: 25px;
}

.hero {
    border: 1px solid #dddddd;
    border-radius: 24px;
    padding: 45px 25px;
    text-align: center;
    margin: 25px 0;
}

.section-title {
    font-size: 30px;
    font-weight: 800;
    letter-spacing: 2px;
}

.stButton > button {
    border: 1px solid #111111;
    background: #111111;
    color: white;
    border-radius: 12px;
    min-height: 48px;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #ffffff;
    color: #111111;
    border: 1px solid #111111;
}

div[data-testid="stMetric"] {
    background: #f5f5f5;
    padding: 18px;
    border: 1px solid #e5e5e5;
    border-radius: 15px;
}

div[data-testid="stNumberInput"] input {
    border-radius: 10px;
}

hr {
    border-color: #e5e5e5;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION ----------------

if "page" not in st.session_state:
    st.session_state.page = "Welcome"

if "bear_result" not in st.session_state:
    st.session_state.bear_result = None

def go(page):
    st.session_state.page = page
    st.rerun()

# ---------------- WELCOME ----------------

if st.session_state.page == "Welcome":

    st.markdown('<div class="welcome">WELCOME</div>', unsafe_allow_html=True)
    st.markdown('<div class="calligraphy">I am Human</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">NCL WAR ROOM</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="hero">
        <div class="section-title">NCL</div>
        <p style="color:#777;">WAR ROOM</p>
    </div>
    """, unsafe_allow_html=True)

    _, center, _ = st.columns([1, 1, 1])
    with center:
        if st.button("ENTER WAR ROOM", use_container_width=True):
            go("Home")

# ---------------- HOME ----------------

elif st.session_state.page == "Home":

    st.markdown('<div class="calligraphy">I am Human</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">BATTLEFIELD COMMAND CENTRE</div>', unsafe_allow_html=True)

    st.divider()

    st.markdown("## AVAILABLE OPERATIONS")

    st.markdown("""
    <div class="hero">
        <div class="section-title">BEAR TRAP</div>
        <p style="color:#777;">Troop Deployment & March Calculator</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("OPEN BEAR TRAP", use_container_width=True):
        go("Bear Trap")

# ---------------- BEAR TRAP ----------------

elif st.session_state.page == "Bear Trap":

    if st.button("← MAIN MENU"):
        go("Home")

    st.markdown('<div class="calligraphy">Bear Trap</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">TROOP DEPLOYMENT CENTRE</div>', unsafe_allow_html=True)

    st.divider()

    st.markdown("### MARCH CONFIGURATION")
    st.caption("Maximum 95,000 troops per march • Priority: Archers → Cavalry → Infantry")

    a, b, c = st.columns(3)

    with a:
        archers = st.number_input(
            "🏹 ARCHERS",
            min_value=0, value=0, step=1000,
            key="bear_archers"
        )

    with b:
        cavalry = st.number_input(
            "🐎 CAVALRY",
            min_value=0, value=0, step=1000,
            key="bear_cavalry"
        )

    with c:
        infantry = st.number_input(
            "🛡️ INFANTRY",
            min_value=0, value=0, step=1000,
            key="bear_infantry"
        )

    marches = st.number_input(
        "NUMBER OF MARCHES",
        min_value=1, max_value=20,
        value=1, step=1
    )

    st.divider()

    m1, m2 = st.columns(2)
    m1.metric("MARCH CAPACITY", "95,000")
    m2.metric("TOTAL TROOPS", f"{archers + cavalry + infantry:,}")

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
            "remaining": remaining
        }

    result = st.session_state.bear_result

    if result:
        st.divider()
        st.markdown("### YOUR DEPLOYMENT")

        for row in result["rows"]:
            st.markdown(f"**MARCH {row['March']}**")
            st.progress(row["Total"] / 95000)
            st.caption(
                f"🏹 {row['Archers']:,}  |  "
                f"🐎 {row['Cavalry']:,}  |  "
                f"🛡️ {row['Infantry']:,}"
            )
            st.metric("Troops deployed", f"{row['Total']:,}")

        st.divider()
        st.markdown("### REMAINING TROOPS")

        x, y, z = st.columns(3)
        x.metric("ARCHERS", f"{result['remaining']['Archers']:,}")
        y.metric("CAVALRY", f"{result['remaining']['Cavalry']:,}")
        z.metric("INFANTRY", f"{result['remaining']['Infantry']:,}")

        st.dataframe(
            pd.DataFrame(result["rows"]),
            use_container_width=True,
            hide_index=True
        )

    st.caption("NCL WAR ROOM • ALLIANCE OPERATIONS")
