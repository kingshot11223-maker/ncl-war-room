
import streamlit as st
import pandas as pd

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="NCL WAR ROOM",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --------------------------------------------------
# STYLING
# --------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Great+Vibes&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background: #ffffff !important;
    color: #111111 !important;
    font-family: 'Inter', sans-serif;
}

[data-testid="stHeader"] {
    background: #ffffff !important;
}

[data-testid="stSidebar"] {
    background: #f4f4f4 !important;
}

h1, h2, h3, h4, p, label, span, div {
    color: inherit;
}

.main-title {
    font-family: 'Great Vibes', cursive;
    font-size: 65px;
    text-align: center;
    color: #111111;
    margin-bottom: 0;
}

.subtitle {
    text-align: center;
    color: #666666;
    font-size: 14px;
    letter-spacing: 3px;
    margin-bottom: 30px;
}

.section-title {
    font-size: 25px;
    font-weight: 800;
    color: #111111;
    margin-top: 20px;
}

.info-box {
    background: #111827;
    color: white !important;
    padding: 18px;
    border-radius: 12px;
    margin: 12px 0;
}

.info-box p, .info-box h3, .info-box strong {
    color: white !important;
}

div.stButton > button {
    background: #111111 !important;
    color: white !important;
    border: 1px solid #111111 !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
    min-height: 42px;
}

div.stButton > button:hover {
    background: #333333 !important;
    color: white !important;
    border-color: #333333 !important;
}

input, textarea {
    color: #111111 !important;
}

[data-baseweb="select"] > div {
    background: #ffffff !important;
    color: #111111 !important;
}

[data-baseweb="select"] input {
    color: #111111 !important;
}

[data-testid="stNumberInput"] button {
    color: #111111 !important;
    background: #eeeeee !important;
}

[data-testid="stNumberInput"] input {
    background: #ffffff !important;
    color: #111111 !important;
}

[data-testid="stMetric"] {
    background: #f3f4f6;
    padding: 14px;
    border-radius: 10px;
}

[data-testid="stMetricValue"],
[data-testid="stMetricLabel"] {
    color: #111111 !important;
}

[data-testid="stDataFrame"] {
    color: #111111 !important;
}

.stProgress > div > div > div > div {
    background-color: #111111 !important;
}

small, .stCaption {
    color: #555555 !important;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------
if "page" not in st.session_state:
    st.session_state.page = "Welcome"

if "bear_result" not in st.session_state:
    st.session_state.bear_result = None


def navigate(page):
    st.session_state.page = page


# --------------------------------------------------
# HEADER
# --------------------------------------------------
def header():
    st.markdown(
        '<div class="main-title">NCL WAR ROOM</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="subtitle">KINGS​​HOT ALLIANCE COMMAND CENTER</div>',
        unsafe_allow_html=True
    )


def navigation():
    c1, c2, c3 = st.columns(3)

    with c1:
        if st.button("🏠 HOME", use_container_width=True):
            navigate("Home")

    with c2:
        if st.button("🐻 BEAR TRAP", use_container_width=True):
            navigate("Bear Trap")

    with c3:
        if st.button("WELCOME", use_container_width=True):
            navigate("Welcome")


# --------------------------------------------------
# WELCOME PAGE
# --------------------------------------------------
def welcome_page():
    header()

    st.markdown(
        """
        <div class="info-box">
            <h3>Welcome to NCL WAR ROOM ⚔️</h3>
            <p>Your alliance command center for Kingshot.</p>
            <p>Plan events, organize troops and improve alliance coordination.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button("ENTER WAR ROOM", use_container_width=True):
        navigate("Home")


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------
def home_page():
    header()

    st.markdown(
        '<div class="section-title">Alliance Command Center</div>',
        unsafe_allow_html=True
    )

    st.write("Choose a tool to continue.")

    if st.button("🐻 Bear Trap Calculator", use_container_width=True):
        navigate("Bear Trap")

    st.markdown("---")
    st.caption("NCL WAR ROOM • Kingshot Alliance Tools")


# --------------------------------------------------
# TROOP DISTRIBUTION
# --------------------------------------------------
def distribute_troops(archers, cavalry, infantry, marches, capacity):
    """
    Priority:
    1. Up to 1,000 infantry per march.
    2. Reserve at least one cavalry space in every march.
    3. Distribute archers across all marches first.
    4. Distribute cavalry across all remaining spaces.

    Any troops that cannot fit remain undeployed.
    """

    rows = [
        {
            "March": f"March {i + 1}",
            "Archers": 0,
            "Cavalry": 0,
            "Infantry": 0
        }
        for i in range(marches)
    ]

    # Step 1: Add up to 1,000 infantry per march.
    infantry_used = min(infantry, marches * 1000)

    base_inf = infantry_used // marches
    extra_inf = infantry_used % marches

    for i in range(marches):
        rows[i]["Infantry"] = base_inf + (1 if i < extra_inf else 0)

    # Remaining capacity after infantry.
    free_slots = [
        capacity - rows[i]["Infantry"]
        for i in range(marches)
    ]

    # Step 2: Reserve cavalry space in every march.
    # One cavalry minimum per march, when available.
    cavalry_reserve = [0] * marches

    if cavalry >= marches:
        for i in range(marches):
            cavalry_reserve[i] = 1
    else:
        for i in range(cavalry):
            cavalry_reserve[i] = 1

    # Step 3: Distribute archers equally across all marches,
    # while keeping the reserved cavalry space free.
    archer_space = [
        max(0, free_slots[i] - cavalry_reserve[i])
        for i in range(marches)
    ]

    archer_capacity = sum(archer_space)
    archers_to_use = min(archers, archer_capacity)

    base_archers = archers_to_use // marches
    extra_archers = archers_to_use % marches

    # Allocate evenly, respecting each march's available space.
    remaining_archers = archers_to_use

    for i in range(marches):
        amount = min(
            archer_space[i],
            base_archers + (1 if i < extra_archers else 0)
        )
        rows[i]["Archers"] = amount
        remaining_archers -= amount

    # Redistribute any amount left because a march hit its limit.
    if remaining_archers > 0:
        for i in range(marches):
            available = archer_space[i] - rows[i]["Archers"]
            amount = min(available, remaining_archers)
            rows[i]["Archers"] += amount
            remaining_archers -= amount

            if remaining_archers == 0:
                break

    # Step 4: Distribute cavalry across all remaining capacity.
    cavalry_left = cavalry

    # First guarantee the reserved cavalry in each march.
    for i in range(marches):
        amount = min(cavalry_reserve[i], cavalry_left)
        rows[i]["Cavalry"] += amount
        cavalry_left -= amount

    # Then distribute remaining cavalry evenly.
    for i in range(marches):
        used = (
            rows[i]["Archers"]
            + rows[i]["Cavalry"]
            + rows[i]["Infantry"]
        )
        free = capacity - used

        if free > 0 and cavalry_left > 0:
            amount = min(free, cavalry_left)
            rows[i]["Cavalry"] += amount
            cavalry_left -= amount

    # Remaining capacity can be filled with more cavalry,
    # balancing the amount across marches.
    while cavalry_left > 0:
        changed = False

        for i in range(marches):
            used = (
                rows[i]["Archers"]
                + rows[i]["Cavalry"]
                + rows[i]["Infantry"]
            )
            free = capacity - used

            if free > 0 and cavalry_left > 0:
                amount = min(free, cavalry_left)
                rows[i]["Cavalry"] += amount
                cavalry_left -= amount
                changed = True

        if not changed:
            break

    # Calculate final totals.
    for row in rows:
        row["Total"] = (
            row["Archers"] + row["Cavalry"] + row["Infantry"]
        )
        row["Free Capacity"] = capacity - row["Total"]

    deployed_archers = sum(r["Archers"] for r in rows)
    deployed_cavalry = sum(r["Cavalry"] for r in rows)
    deployed_infantry = sum(r["Infantry"] for r in rows)

    return {
        "rows": rows,
        "deployed_archers": deployed_archers,
        "deployed_cavalry": deployed_cavalry,
        "deployed_infantry": deployed_infantry,
        "remaining_archers": archers - deployed_archers,
        "remaining_cavalry": cavalry - deployed_cavalry,
        "remaining_infantry": infantry - deployed_infantry,
    }


# --------------------------------------------------
# BEAR TRAP PAGE
# --------------------------------------------------
def bear_trap_page():
    header()

    st.markdown(
        '<div class="section-title">🐻 Bear Trap Formation Calculator</div>',
        unsafe_allow_html=True
    )

    st.info(
        "Deployment priority: Archers → Cavalry → Infantry. "
        "Every march should receive archers and cavalry whenever available."
    )

    st.markdown("### 1. Troop Inventory")

    col1, col2, col3 = st.columns(3)

    with col1:
        archers = st.number_input(
            "Total Archers",
            min_value=0,
            value=356233,
            step=1000
        )

    with col2:
        cavalry = st.number_input(
            "Total Cavalry",
            min_value=0,
            value=356993,
            step=1000
        )

    with col3:
        infantry = st.number_input(
            "Total Infantry",
            min_value=0,
            value=354327,
            step=1000
        )

    total_troops = archers + cavalry + infantry

    st.metric("Total Available Troops", f"{total_troops:,}")

    st.markdown("---")
    st.markdown("### 2. March Settings")

    col1, col2 = st.columns(2)

    with col1:
        marches = st.selectbox(
            "Number of Marches",
            [1, 2, 3, 4, 5, 6, 7],
            index=5
        )

    with col2:
        capacity_option = st.selectbox(
            "Capacity Per March",
            [
                "90,000",
                "95,000",
                "100,000",
                "105,000",
                "110,000",
                "Custom"
            ],
            index=1
        )

    if capacity_option == "Custom":
        march_capacity = st.number_input(
            "Enter Custom March Capacity",
            min_value=1,
            max_value=1000000,
            value=95000,
            step=1000
        )
    else:
        march_capacity = int(capacity_option.replace(",", ""))

    total_capacity = marches * march_capacity

    col1, col2 = st.columns(2)
    col1.metric("Capacity Per March", f"{march_capacity:,}")
    col2.metric("Total March Capacity", f"{total_capacity:,}")

    st.markdown("---")
    st.markdown("### 3. Generate Formation")

    if st.button("GENERATE TROOP FORMATION", use_container_width=True):
        st.session_state.bear_result = distribute_troops(
            archers=archers,
            cavalry=cavalry,
            infantry=infantry,
            marches=marches,
            capacity=march_capacity
        )

    result = st.session_state.bear_result

    if result:
        st.markdown("---")
        st.markdown("### 4. March Formation")

        df = pd.DataFrame(result["rows"])

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        # Capacity validation
        deployed = (
            result["deployed_archers"]
            + result["deployed_cavalry"]
            + result["deployed_infantry"]
        )

        st.markdown("### 5. Deployment Summary")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Archers Deployed",
            f'{result["deployed_archers"]:,}'
        )

        c2.metric(
            "Cavalry Deployed",
            f'{result["deployed_cavalry"]:,}'
        )

        c3.metric(
            "Infantry Deployed",
            f'{result["deployed_infantry"]:,}'
        )

        st.progress(
            min(1.0, deployed / total_capacity)
            if total_capacity > 0 else 0.0
        )

        st.write(
            f"**Total deployed:** {deployed:,} / {total_capacity:,}"
        )

        st.markdown("### 6. Remaining Troops")

        r1, r2, r3 = st.columns(3)

        r1.metric(
            "Remaining Archers",
            f'{result["remaining_archers"]:,}'
        )

        r2.metric(
            "Remaining Cavalry",
            f'{result["remaining_cavalry"]:,}'
        )

        r3.metric(
            "Remaining Infantry",
            f'{result["remaining_infantry"]:,}'
        )

        # Warnings
        missing_archers = [
            row["March"] for row in result["rows"]
            if row["Archers"] == 0
        ]

        missing_cavalry = [
            row["March"] for row in result["rows"]
            if row["Cavalry"] == 0
        ]

        if missing_archers:
            st.warning(
                "Not enough archers to put archers in every march. "
                "Missing from: " + ", ".join(missing_archers)
            )

        if missing_cavalry:
            st.warning(
                "Not enough cavalry to put cavalry in every march. "
                "Missing from: " + ", ".join(missing_cavalry)
            )

        if result["remaining_archers"] + result["remaining_cavalry"] + result["remaining_infantry"] > 0:
            st.info(
                "Some troops remain undeployed because the selected "
                "marches do not have enough capacity."
            )

        if not missing_archers and not missing_cavalry:
            st.success(
                "All marches have both archers and cavalry!"
            )

        st.caption(
            "Infantry is capped at 1,000 per march. "
            "Undeployed troops are shown in the remaining troop summary."
        )


# --------------------------------------------------
# MAIN APP ROUTER
# --------------------------------------------------
if st.session_state.page == "Welcome":
    welcome_page()

elif st.session_state.page == "Home":
    header()
    navigation()
    home_page()

elif st.session_state.page == "Bear Trap":
    header()
    navigation()
    bear_trap_page()
