
import streamlit as st
import pandas as pd
import math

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

/* INPUTS */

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


# ================= RATIO ALLOCATION =================

def allocate_by_ratio(target, weights, available):
    """
    Allocates a target troop total according to ratio weights.
    If a troop type runs short, its share is redistributed
    among the other available troop types.
    """

    allocation = [0, 0, 0]
    remaining = int(target)

    while remaining > 0:

        active = [
            i for i in range(3)
            if weights[i] > 0
            and allocation[i] < available[i]
        ]

        # If all preferred ratio troops are exhausted,
        # use any remaining troop types equally.
        if not active:
            active = [
                i for i in range(3)
                if allocation[i] < available[i]
            ]

            if not active:
                break

            current_weights = [1, 1, 1]

        else:
            current_weights = weights

        weight_total = sum(current_weights[i] for i in active)

        if weight_total <= 0:
            break

        exact_shares = {
            i: remaining * current_weights[i] / weight_total
            for i in active
        }

        assigned = 0

        # First distribute whole-number shares.
        for i in active:
            share = math.floor(exact_shares[i])
            room = available[i] - allocation[i]
            take = min(share, room)

            allocation[i] += take
            assigned += take

        remaining -= assigned

        if remaining <= 0:
            break

        # If rounding leaves a small remainder,
        # distribute one troop at a time by largest fraction.
        if assigned == 0:

            candidates = [
                i for i in active
                if allocation[i] < available[i]
            ]

            if not candidates:
                break

            candidates.sort(
                key=lambda i: (
                    exact_shares[i] - math.floor(exact_shares[i])
                ),
                reverse=True
            )

            for i in candidates:
                if remaining <= 0:
                    break

                allocation[i] += 1
                remaining -= 1

    return allocation


def calculate_ratio_marches(
    infantry,
    cavalry,
    archers,
    capacity,
    marches,
    infantry_ratio,
    cavalry_ratio,
    archer_ratio
):

    available = [
        int(infantry),
        int(cavalry),
        int(archers)
    ]

    weights = [
        int(infantry_ratio),
        int(cavalry_ratio),
        int(archer_ratio)
    ]

    total_available = sum(available)
    total_capacity = int(capacity) * int(marches)

    total_to_deploy = min(total_available, total_capacity)

    # Equalize the total troop count across marches.
    base_per_march = total_to_deploy // marches
    extra_troops = total_to_deploy % marches

    rows = []

    for march_index in range(marches):

        target = base_per_march

        if march_index < extra_troops:
            target += 1

        formation = allocate_by_ratio(
            target,
            weights,
            available
        )

        available = [
            available[i] - formation[i]
            for i in range(3)
        ]

        total = sum(formation)

        rows.append({
            "March": march_index + 1,
            "Infantry": formation[0],
            "Cavalry": formation[1],
            "Archers": formation[2],
            "Total": total,
            "Free Capacity": capacity - total
        })

    deployed = sum(row["Total"] for row in rows)

    return {
        "rows": rows,
        "deployed": deployed,
        "remaining": {
            "Infantry": available[0],
            "Cavalry": available[1],
            "Archers": available[2]
        },
        "capacity": capacity,
        "total_capacity": total_capacity,
        "total_available": total_available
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

    # ================= AVAILABLE TROOPS =================

    st.markdown("## 1. YOUR AVAILABLE TROOPS")

    st.caption(
        "Enter your total troop inventory, just like Bear Trap."
    )

    a, b, c = st.columns(3)

    with a:
        archers = st.number_input(
            "🏹 TOTAL ARCHERS",
            min_value=0,
            value=0,
            step=1000,
            key="ratio_available_archers"
        )

    with b:
        cavalry = st.number_input(
            "🐎 TOTAL CAVALRY",
            min_value=0,
            value=0,
            step=1000,
            key="ratio_available_cavalry"
        )

    with c:
        infantry = st.number_input(
            "🛡️ TOTAL INFANTRY",
            min_value=0,
            value=0,
            step=1000,
            key="ratio_available_infantry"
        )

    total_troops = int(archers + cavalry + infantry)

    st.metric(
        "TOTAL AVAILABLE TROOPS",
        f"{total_troops:,}"
    )

    st.divider()

    # ================= MARCH SETTINGS =================

    st.markdown("## 2. CUSTOM MARCH SETTINGS")

    a, b = st.columns(2)

    with a:
        capacity = st.number_input(
            "CUSTOM MARCH CAPACITY",
            min_value=1,
            max_value=500000,
            value=95000,
            step=1000,
            key="ratio_capacity"
        )

    with b:
        marches = st.number_input(
            "NUMBER OF MARCHES",
            min_value=1,
            max_value=20,
            value=1,
            step=1,
            key="ratio_marches"
        )

    st.metric(
        "TOTAL MARCH CAPACITY",
        f"{int(capacity) * int(marches):,}"
    )

    st.divider()

    # ================= CUSTOM RATIO =================

    st.markdown("## 3. CUSTOM TROOP RATIO")

    st.info(
        "Set any ratio you want. If one troop type runs short, "
        "its share will be redistributed among the other available troops."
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

    st.caption(f"Combined ratio: {total_ratio}")

    st.divider()

    # ================= CALCULATE =================

    if st.button(
        "CALCULATE TROOP FORMATION",
        use_container_width=True
    ):

        if total_ratio <= 0:
            st.session_state.ratio_result = None
            st.error("Please enter at least one positive ratio.")

        elif total_troops <= 0:
            st.session_state.ratio_result = None
            st.error("Please enter your available troops.")

        else:
            st.session_state.ratio_result = calculate_ratio_marches(
                infantry=int(infantry),
                cavalry=int(cavalry),
                archers=int(archers),
                capacity=int(capacity),
                marches=int(marches),
                infantry_ratio=int(infantry_ratio),
                cavalry_ratio=int(cavalry_ratio),
                archer_ratio=int(archer_ratio)
            )

    # ================= RESULTS =================

    result = st.session_state.ratio_result

    if result:

        st.divider()

        st.markdown("## YOUR MARCH FORMATION")

        st.metric(
            "TOTAL DEPLOYED",
            f"{result['deployed']:,}"
        )

        st.caption(
            f"Available troops: {result['total_available']:,} "
            f"• Total march capacity: {result['total_capacity']:,}"
        )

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

            col1.metric(
                "🛡️ INFANTRY",
                f"{row['Infantry']:,}"
            )

            col2.metric(
                "🐎 CAVALRY",
                f"{row['Cavalry']:,}"
            )

            col3.metric(
                "🏹 ARCHERS",
                f"{row['Archers']:,}"
            )

            st.caption(
                f"Free capacity: {row['Free Capacity']:,}"
            )

            st.divider()

        # ================= FINAL SUMMARY =================

        st.markdown("## FINAL SUMMARY")

        s1, s2 = st.columns(2)

        s1.metric(
            "TOTAL DEPLOYED",
            f"{result['deployed']:,}"
        )

        total_remaining = sum(
            result["remaining"].values()
        )

        s2.metric(
            "TOTAL REMAINING",
            f"{total_remaining:,}"
        )

        r1, r2, r3 = st.columns(3)

        r1.metric(
            "INFANTRY LEFT",
            f"{result['remaining']['Infantry']:,}"
        )

        r2.metric(
            "CAVALRY LEFT",
            f"{result['remaining']['Cavalry']:,}"
        )

        r3.metric(
            "ARCHERS LEFT",
            f"{result['remaining']['Archers']:,}"
        )

        st.markdown("### COMPLETE FORMATION")

        st.dataframe(
            pd.DataFrame(result["rows"]),
            use_container_width=True,
            hide_index=True
        )

        if result["deployed"] < result["total_available"]:
            st.info(
                "Some troops remain because your total march capacity "
                "is lower than your available troop count, or because "
                "the selected troop ratio cannot use the remaining troops."
            )

        st.success("RATIO FORMATION CALCULATED")

    st.divider()
    st.caption("NCL WAR ROOM • ALLIANCE OPERATIONS")
