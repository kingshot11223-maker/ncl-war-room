
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="NCL WAR ROOM",
    page_icon="⚔️",
    layout="wide"
)

# ==========================================
# DESIGN
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Great+Vibes&family=Inter:wght@400;500;600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background: #ffffff !important;
    color: #111111 !important;
}

header, footer {
    visibility: hidden;
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

/* HEADINGS */

.main-title {
    font-size: clamp(48px, 9vw, 105px);
    font-weight: 900;
    letter-spacing: -5px;
    text-align: center;
    color: #111111 !important;
    line-height: 1.05;
    margin-top: 35px;
}

.calligraphy {
    font-family: 'Great Vibes', cursive;
    font-size: clamp(48px, 7vw, 72px);
    text-align: center;
    color: #222222 !important;
    margin-top: 5px;
}

.welcome {
    text-align: center;
    font-size: 13px;
    letter-spacing: 9px;
    font-weight: 700;
    color: #111111 !important;
}

.subtitle {
    text-align: center;
    color: #555555 !important;
    font-size: 12px;
    letter-spacing: 4px;
    margin-top: 20px;
}

.hero {
    background: #ffffff !important;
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
    color: #111111 !important;
}

.hero p {
    color: #555555 !important;
}

/* BUTTONS */

.stButton > button {
    background: #000000 !important;
    color: #ffffff !important;
    border: 1px solid #000000 !important;
    border-radius: 12px !important;
    min-height: 50px;
    font-weight: 800 !important;
    letter-spacing: 1px;
}

.stButton > button p,
.stButton > button span,
.stButton > button div {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}

.stButton > button:hover {
    background: #222222 !important;
    color: #ffffff !important;
}

/* NUMBER INPUTS */

div[data-testid="stNumberInput"] input {
    background: #000000 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
    font-size: 24px !important;
    font-weight: 800 !important;
    border: 1px solid #777777 !important;
    border-radius: 10px !important;
    min-height: 52px;
}

div[data-testid="stNumberInput"] button {
    background: #222222 !important;
    color: #ffffff !important;
}

/* LABELS */

div[data-testid="stNumberInput"] label,
div[data-testid="stSelectbox"] label,
div[data-testid="stSlider"] label,
label {
    color: #111111 !important;
    font-weight: 700 !important;
}

/* SELECTBOX */

div[data-testid="stSelectbox"] > div > div {
    background: #ffffff !important;
    color: #111111 !important;
}

div[data-testid="stSelectbox"] input,
div[data-testid="stSelectbox"] span {
    color: #111111 !important;
    -webkit-text-fill-color: #111111 !important;
}

/* INFO BOX */

.info-box {
    background: #1e293b !important;
    color: #ffffff !important;
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #334155;
    font-size: 16px;
    font-weight: 600;
    line-height: 1.7;
    margin: 15px 0 25px 0;
}

.info-box * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}

/* METRICS */

div[data-testid="stMetric"] {
    background: #f2f2f2 !important;
    padding: 20px;
    border: 1px solid #dddddd;
    border-radius: 16px;
}

div[data-testid="stMetricValue"],
div[data-testid="stMetricLabel"] {
    color: #111111 !important;
}

div[data-testid="stMetricValue"] *,
div[data-testid="stMetricLabel"] * {
    color: #111111 !important;
    -webkit-text-fill-color: #111111 !important;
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

/* GENERAL TEXT */

.stMarkdown,
.stMarkdown p,
.stMarkdown h1,
.stMarkdown h2,
.stMarkdown h3,
.stMarkdown h4,
[data-testid="stCaptionContainer"] {
    color: #111111 !important;
}

hr {
    border-color: #dddddd !important;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #dddddd;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
# ==========================================

if "page" not in st.session_state:
    st.session_state.page = "Welcome"

if "bear_result" not in st.session_state:
    st.session_state.bear_result = None


def go(page):
    st.session_state.page = page
    st.rerun()


# ==========================================
# WELCOME PAGE
# ==========================================

if st.session_state.page == "Welcome":

    st.markdown(
        '<div class="welcome">WELCOME TO</div>',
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
    </div>
    """, unsafe_allow_html=True)

    _, center, _ = st.columns([1, 1, 1])

    with center:
        if st.button("ENTER WAR ROOM", use_container_width=True):
            go("Home")


# ==========================================
# MAIN MENU
# ==========================================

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
        <p>Troop Deployment Centre</p>
        <p style="font-size:12px;">CUSTOM TROOP CAPACITY</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("OPEN BEAR TRAP", use_container_width=True):
        go("Bear Trap")


# ==========================================
# BEAR TRAP
# ==========================================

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

    st.markdown("""
    <div class="info-box">
        EQUAL TROOP DISTRIBUTION<br>
        Every march receives an equal share.<br>
        No priority filling.
    </div>
    """, unsafe_allow_html=True)

    # ======================================
    # CAPACITY
    # ======================================

    st.markdown("### MARCH CAPACITY")

    capacity_mode = st.selectbox(
        "SELECT CAPACITY",
        [
            "Custom",
            "90,000",
            "95,000",
            "100,000",
            "105,000",
            "110,000"
        ],
        key="capacity_mode"
    )

    if capacity_mode == "Custom":

        march_capacity = st.number_input(
            "CUSTOM CAPACITY PER MARCH",
            min_value=1,
            max_value=1000000,
            value=95000,
            step=1000,
            key="custom_capacity"
        )

    else:
        march_capacity = int(
            capacity_mode.replace(",", "")
        )

    st.markdown(
        f"""
        <div class="info-box">
            CURRENT CAPACITY: {march_capacity:,} TROOPS PER MARCH
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    # ======================================
    # TROOP INVENTORY
    # ======================================

    st.markdown("### TROOP INVENTORY")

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

    # ======================================
    # TOTALS
    # ======================================

    total_troops = archers + cavalry + infantry
    total_capacity = marches * march_capacity

    x, y = st.columns(2)

    x.metric("TOTAL TROOPS", f"{total_troops:,}")
    y.metric("TOTAL MARCH CAPACITY", f"{total_capacity:,}")

    st.markdown("### DEPLOYMENT")

    # ======================================
    # EQUAL DISTRIBUTION CALCULATOR
    # ======================================

    if st.button(
        "CALCULATE EQUAL MARCHES",
        use_container_width=True
    ):

        if total_troops > total_capacity:

            st.session_state.bear_result = None

            st.error(
                f"Insufficient capacity! You have "
                f"{total_troops:,} troops but your capacity "
                f"is {total_capacity:,}."
            )

        else:

            inventory = {
                "Archers": int(archers),
                "Cavalry": int(cavalry),
                "Infantry": int(infantry)
            }

            distributions = {}

            # SPLIT EACH TROOP TYPE EQUALLY

            for troop, amount in inventory.items():

                base = amount // int(marches)
                remainder = amount % int(marches)

                distributions[troop] = [
                    base + (1 if i < remainder else 0)
                    for i in range(int(marches))
                ]

            rows = []

            # BUILD MARCHES

            for i in range(int(marches)):

                row = {
                    "March": i + 1,
                    "Archers": distributions["Archers"][i],
                    "Cavalry": distributions["Cavalry"][i],
                    "Infantry": distributions["Infantry"][i]
                }

                row["Total"] = (
                    row["Archers"]
                    + row["Cavalry"]
                    + row["Infantry"]
                )

                row["Free Capacity"] = (
                    march_capacity - row["Total"]
                )

                rows.append(row)

            remaining = {
                "Archers": 0,
                "Cavalry": 0,
                "Infantry": 0
            }

            st.session_state.bear_result = {
                "rows": rows,
                "remaining": remaining,
                "deployed": sum(
                    row["Total"] for row in rows
                ),
                "capacity": int(march_capacity)
            }

    # ======================================
    # DISPLAY RESULTS
    # ======================================

    result = st.session_state.bear_result

    if result:

        result_capacity = result["capacity"]

        st.divider()

        st.markdown("## YOUR EQUAL MARCHES")

        for row in result["rows"]:

            st.markdown(f"### MARCH {row['March']}")

            st.progress(
                min(
                    row["Total"] / result_capacity,
                    1.0
                )
            )

            st.metric(
                "TOTAL TROOPS DEPLOYED",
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

        # ==================================
        # FINAL SUMMARY
        # ==================================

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

        r1.metric(
            "ARCHERS LEFT",
            f"{result['remaining']['Archers']:,}"
        )

        r2.metric(
            "CAVALRY LEFT",
            f"{result['remaining']['Cavalry']:,}"
        )

        r3.metric(
            "INFANTRY LEFT",
            f"{result['remaining']['Infantry']:,}"
        )

        st.markdown("### MARCH TABLE")

        st.dataframe(
            pd.DataFrame(result["rows"]),
            use_container_width=True,
            hide_index=True
        )

        st.success("EQUAL MARCH CALCULATION COMPLETE")

    st.divider()

    st.caption("NCL WAR ROOM • ALLIANCE OPERATIONS")
