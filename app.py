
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

header, footer {
    visibility: hidden;
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

.main-title {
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

/* BUTTONS */

.stButton > button {
    background: #000000 !important;
    color: #ffffff !important;
    border: 1px solid #000000 !important;
    border-radius: 12px;
    min-height: 50px;
    font-weight: 800;
    letter-spacing: 1px;
}

.stButton > button:hover,
.stButton > button:focus,
.stButton > button:active {
    background: #000000 !important;
    color: #ffffff !important;
    border: 1px solid #000000 !important;
}

/* FORCE WHITE TEXT IN ALL INPUT BOXES */

.stApp input,
.stApp textarea,
.stApp [data-baseweb="input"] input,
.stApp [data-testid="stNumberInput"] input,
.stApp [data-testid="stTextInput"] input {
    background-color: #000000 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
    font-weight: 800 !important;
    opacity: 1 !important;
}

/* NUMBER INPUT BOX */

div[data-testid="stNumberInput"] {
    background: transparent !important;
}

div[data-testid="stNumberInput"] input {
    background: #000000 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-size: 24px !important;
    font-weight: 800 !important;
    border: 1px solid #777777 !important;
    border-radius: 10px !important;
    min-height: 52px;
    opacity: 1 !important;
}

div[data-testid="stNumberInput"] input::placeholder {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 0.7 !important;
}

div[data-testid="stNumberInput"] button {
    color: #ffffff !important;
    background: #222222 !important;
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

/* VISIBILITY FIX */

div[data-testid="stAlert"],
div[data-testid="stAlertContainer"],
div[data-testid="stAlert"] > div {
    background: #000000 !important;
    border-radius: 12px !important;
}

div[data-testid="stAlert"] *,
div[data-testid="stAlertContainer"] * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    fill: #ffffff !important;
    font-weight: 600 !important;
}

.stButton > button *,
.stButton > button p {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}

.stApp label,
.stApp label p,
.stApp h1, .stApp h2, .stApp h3,
div[data-testid="stCaptionContainer"],
div[data-testid="stCaptionContainer"] p,
div[data-testid="stMetricLabel"] p {
    color: #111111 !important;
    -webkit-text-fill-color: #111111 !important;
}

div[data-testid="stNumberInput"] button svg {
    fill: #ffffff !important;
    color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)


# ================= SESSION =================

if "page" not in st.session_state:
    st.session_state.page = "Welcome"

if "bear_result" not in st.session_state:
    st.session_state.bear_result = None

if "ratio_result" not in st.session_state:
    st.session_state.ratio_result = None


def go(page):
    st.session_state.page = page
    st.rerun()


# ================= EVEN DISTRIBUTION =================

def distribute_evenly(amount, capacities):
    allocation = [0] * len(capacities)
    remaining = max(0, int(amount))

    while remaining > 0:
        available = [
            i for i in range(len(capacities))
            if allocation[i] < capacities[i]
        ]

        if not available:
            break

        lowest = min(allocation[i] for i in available)

        group = [
            i for i in available
            if allocation[i] == lowest
        ]

        share = max(1, remaining // len(group))

        for i in group:
            take = min(
                share,
                capacities[i] - allocation[i],
                remaining
            )

            allocation[i] += take
            remaining -= take

            if remaining == 0:
                break

    return allocation, remaining


# ================= RATIO CALCULATOR =================

def calculate_ratio(capacity, infantry, cavalry, archers):

    total_ratio = infantry + cavalry + archers

    if total_ratio <= 0:
        return None

    ratios = [
        infantry / total_ratio,
        cavalry / total_ratio,
        archers / total_ratio
    ]

    exact_values = [
        capacity * ratio for ratio in ratios
    ]

    troop_values = [
        int(value) for value in exact_values
    ]

    remainder = capacity - sum(troop_values)

    fractions = [
        exact_values[i] - troop_values[i]
        for i in range(3)
    ]

    order = sorted(
        range(3),
        key=lambda i: fractions[i],
        reverse=True
    )

    for i in range(remainder):
        troop_values[order[i]] += 1

    return {
        "Infantry": troop_values[0],
        "Cavalry": troop_values[1],
        "Archers": troop_values[2],
        "ratios": ratios,
        "total": capacity
    }


# ================= WELCOME PAGE =================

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
        CUSTOM TROOP CAPACITY
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("OPEN BEAR TRAP", use_container_width=True):
        go("Bear Trap")

    st.markdown("""
    <div class="hero">
        <div class="section-title">RATIO-BASED TROOP FORMATION</div>
        <p style="color:#666;">Custom Troop Ratio Calculator</p>
        <p style="font-size:12px;color:#888;">
        BUILD YOUR OWN TROOP FORMATION
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("OPEN RATIO FORMATION", use_container_width=True):
        go("Ratio Formation")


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
        "Priority: Archers first → Cavalry second → "
        "Up to 1,000 Infantry per march."
    )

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

    d, e = st.columns(2)

    with d:
        marches = st.number_input(
            "NUMBER OF MARCHES",
            min_value=1,
            max_value=20,
            value=1,
            step=1,
            key="bear_marches"
        )

    with e:
        capacity = st.number_input(
            "CUSTOM MARCH CAPACITY",
            min_value=1000,
            max_value=500000,
            value=95000,
            step=1000,
            key="bear_capacity"
        )

    st.divider()

    total_troops = archers + cavalry + infantry

    x, y = st.columns(2)

    x.metric("TOTAL TROOPS", f"{total_troops:,}")
    y.metric("TOTAL MARCH CAPACITY", f"{marches * capacity:,}")

    st.markdown("### DEPLOYMENT")

    if st.button("CALCULATE MARCHES", use_container_width=True):

        march_count = int(marches)
        march_capacity = int(capacity)

        # Step 1: Archers get first priority
        archer_allocation, archers_left = distribute_evenly(
            int(archers),
            [march_capacity] * march_count
        )

        remaining_capacity = [
            march_capacity - archer_allocation[i]
            for i in range(march_count)
        ]

        # Step 2: Cavalry get second priority
        cavalry_allocation, cavalry_left = distribute_evenly(
            int(cavalry),
            remaining_capacity
        )

        remaining_capacity = [
            remaining_capacity[i] - cavalry_allocation[i]
            for i in range(march_count)
        ]

        # Step 3: Infantry, maximum 1,000 per march
        infantry_allocation = [0] * march_count
        infantry_left = int(infantry)

        for i in range(march_count):
            take = min(
                1000,
                remaining_capacity[i],
                infantry_left
            )

            infantry_allocation[i] = take
            infantry_left -= take

        rows = []

        for i in range(march_count):

            total = (
                archer_allocation[i]
                + cavalry_allocation[i]
                + infantry_allocation[i]
            )

            rows.append({
                "March": i + 1,
                "Archers": archer_allocation[i],
                "Cavalry": cavalry_allocation[i],
                "Infantry": infantry_allocation[i],
                "Total": total,
                "Free Capacity": march_capacity - total
            })

        st.session_state.bear_result = {
            "rows": rows,
            "deployed": sum(row["Total"] for row in rows),
            "remaining": {
                "Archers": archers_left,
                "Cavalry": cavalry_left,
                "Infantry": infantry_left
            },
            "capacity": march_capacity
        }

    result = st.session_state.bear_result

    if result:

        st.divider()
        st.markdown("## YOUR MARCH FORMATION")

        for row in result["rows"]:

            st.markdown(f"### MARCH {row['March']}")

            st.progress(
                row["Total"] / result["capacity"]
            )

            st.metric(
                "TOTAL TROOPS",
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

        total_remaining = sum(result["remaining"].values())

        s2.metric(
            "TOTAL REMAINING",
            f"{total_remaining:,}"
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

        st.success("FORMATION CALCULATED")

    st.divider()
    st.caption("NCL WAR ROOM • ALLIANCE OPERATIONS")


# ================= RATIO FORMATION PAGE =================

elif st.session_state.page == "Ratio Formation":

    if st.button("← MAIN MENU"):
        go("Home")

    st.markdown(
        '<div class="calligraphy">Ratio Formation</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">CUSTOM TROOP FORMATION CENTRE</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("## MARCH CAPACITY")

    capacity = st.number_input(
        "TOTAL MARCH CAPACITY",
        min_value=1,
        max_value=500000,
        value=95000,
        step=1000,
        key="ratio_capacity"
    )

    st.markdown("## SET YOUR TROOP RATIO")

    st.info(
        "Enter any custom ratio. The app will automatically "
        "convert it into troop numbers."
    )

    a, b, c = st.columns(3)

    with a:
        infantry_ratio = st.number_input(
            "🛡️ INFANTRY RATIO",
            min_value=0,
            max_value=10000,
            value=10,
            step=1,
            key="ratio_infantry"
        )

    with b:
        cavalry_ratio = st.number_input(
            "🐎 CAVALRY RATIO",
            min_value=0,
            max_value=10000,
            value=20,
            step=1,
            key="ratio_cavalry"
        )

    with c:
        archer_ratio = st.number_input(
            "🏹 ARCHER RATIO",
            min_value=0,
            max_value=10000,
            value=70,
            step=1,
            key="ratio_archers"
        )

    total_ratio = (
        infantry_ratio + cavalry_ratio + archer_ratio
    )

    st.divider()

    st.markdown("### RATIO OVERVIEW")

    r1, r2, r3 = st.columns(3)

    r1.metric("INFANTRY", f"{infantry_ratio}")
    r2.metric("CAVALRY", f"{cavalry_ratio}")
    r3.metric("ARCHERS", f"{archer_ratio}")

    st.caption(f"Total ratio: {total_ratio}")

    if st.button(
        "CALCULATE TROOP FORMATION",
        use_container_width=True
    ):

        if total_ratio <= 0:
            st.session_state.ratio_result = None
            st.error("Please enter at least one positive ratio.")

        else:
            st.session_state.ratio_result = calculate_ratio(
                int(capacity),
                int(infantry_ratio),
                int(cavalry_ratio),
                int(archer_ratio)
            )

    result = st.session_state.ratio_result

    if result:

        st.divider()

        st.markdown("## YOUR TROOP FORMATION")

        st.metric(
            "TOTAL MARCH CAPACITY",
            f"{result['total']:,}"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "🛡️ INFANTRY",
            f"{result['Infantry']:,}"
        )

        col2.metric(
            "🐎 CAVALRY",
            f"{result['Cavalry']:,}"
        )

        col3.metric(
            "🏹 ARCHERS",
            f"{result['Archers']:,}"
        )

        st.markdown("### FORMATION BREAKDOWN")

        formation_rows = [
            {
                "Troop": "Infantry",
                "Ratio": infantry_ratio,
                "Percentage": f"{result['ratios'][0] * 100:.2f}%",
                "Troops": result["Infantry"]
            },
            {
                "Troop": "Cavalry",
                "Ratio": cavalry_ratio,
                "Percentage": f"{result['ratios'][1] * 100:.2f}%",
                "Troops": result["Cavalry"]
            },
            {
                "Troop": "Archers",
                "Ratio": archer_ratio,
                "Percentage": f"{result['ratios'][2] * 100:.2f}%",
                "Troops": result["Archers"]
            }
        ]

        st.dataframe(
            pd.DataFrame(formation_rows),
            use_container_width=True,
            hide_index=True
        )

        st.success("TROOP FORMATION CALCULATED")

        st.caption(
            "The troop numbers always add up to the selected march capacity."
        )

    st.divider()
    st.caption("NCL WAR ROOM • ALLIANCE OPERATIONS")
