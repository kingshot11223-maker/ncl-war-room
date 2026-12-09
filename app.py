
import streamlit as st
import pandas as pd
import re
from datetime import datetime, timedelta

st.set_page_config(
    page_title="NCL WAR ROOM",
    page_icon="⚔️",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg,#0b1020,#151d32 55%,#211b2c);
    color: #f4f5f7;
}
[data-testid="stSidebar"] {background:#101727;}
h1,h2,h3 {color:#f2c879;}
div[data-testid="stMetric"] {
    background:#172238;
    padding:12px;
    border-radius:12px;
}
div.stButton>button {
    border:1px solid #c49a4b;
    border-radius:10px;
}
</style>
""", unsafe_allow_html=True)

st.markdown(
    "<h1 style='text-align:center'>⚔️ NCL WAR ROOM</h1>",
    unsafe_allow_html=True
)
st.markdown(
    "<p style='text-align:center;color:#d7c9a4'>"
    "ALLIANCE COMMAND CENTRE • ALL BATTLE TIMES IN UTC"
    "</p>",
    unsafe_allow_html=True
)


# ---------------- HELPERS ----------------

def parse_power(value):
    s = str(value).strip().upper().replace(",", "").replace(" ", "")
    multiplier = 1

    if s.endswith("K"):
        multiplier, s = 1000, s[:-1]
    elif s.endswith("M"):
        multiplier, s = 1000000, s[:-1]
    elif s.endswith("B"):
        multiplier, s = 1000000000, s[:-1]

    try:
        return int(float(s) * multiplier)
    except (ValueError, TypeError):
        return None


def fmt_power(n):
    if n >= 1000000000:
        return f"{n / 1000000000:.2f}B"
    if n >= 1000000:
        return f"{n / 1000000:.2f}M"
    if n >= 1000:
        return f"{n / 1000:.1f}K"
    return f"{n:,}"


def parse_roster(raw):
    players = []

    for line in raw.splitlines():
        bits = re.split(r"\s*[|,\t]\s*|\s+-\s+", line.strip())

        if len(bits) >= 2:
            name = bits[0].strip()
            power = parse_power(bits[-1])

            if name and power and power > 0:
                players.append({
                    "Player": name,
                    "Power": power
                })

    return players


def parse_clock(value):
    return datetime.strptime(value.strip(), "%H:%M:%S")


def utc(value):
    return value.strftime("%H:%M:%S UTC")


def divide_evenly(total, count):
    base = total // count
    remainder = total % count
    return [
        base + (1 if i < remainder else 0)
        for i in range(count)
    ]


# ---------------- MENU ----------------

pages = [
    "🏠 Welcome",
    "🏰 KvK — NCL Only",
    "🏰 KvK — ARA + NCL",
    "🏰 KvK — NCL + OMG",
    "⚔️ Swordland",
    "🐻 Bear Hunt",
    "👥 Alliance Management",
    "🔒 Officer Notes",
    "📅 Event Centre"
]

page = st.sidebar.radio("COMMAND MENU", pages)
st.sidebar.caption("NCL WAR ROOM • Prototype build")


# ---------------- WELCOME ----------------

if page == "🏠 Welcome":

    st.markdown("""
    <div style="padding:35px 24px;border:1px solid #9c7b43;
    border-radius:22px;background:linear-gradient(120deg,#17243b,#2b2430);
    text-align:center">
    <div style="font-size:70px">🛡️</div>
    <h2>WELCOME TO NCL WAR ROOM</h2>
    <p style="color:#ead8b1">
    Plan together. Coordinate precisely. Fight as one.
    </p>
    <div style="font-size:42px">⚔️ 🏰 ⚔️</div>
    </div>
    """, unsafe_allow_html=True)

    st.info("Choose a module from the command menu.")

    a, b, c = st.columns(3)
    a.metric("KvK", "3 plans", "UTC rally calculator")
    b.metric("Swordland", "3 teams", "Power balancing")
    c.metric("Bear Hunt", "95,000", "Default march capacity")


# ---------------- KVK ----------------

elif page.startswith("🏰 KvK"):

    alliance = page.replace("🏰 KvK — ", "")

    st.header(f"🏰 KvK Command Centre — {alliance}")

    st.caption(
        "All times are UTC. Enter the observed rally call time "
        "to calculate its expected arrival."
    )

    st.subheader("Rally arrival calculator")

    c1, c2 = st.columns(2)

    with c1:
        minutes = st.number_input(
            "March duration — minutes",
            min_value=0,
            max_value=120,
            value=5,
            key=f"minutes_{alliance}"
        )

    with c2:
        seconds = st.number_input(
            "March duration — seconds",
            min_value=0,
            max_value=59,
            value=10,
            key=f"seconds_{alliance}"
        )

    duration = timedelta(
        minutes=int(minutes),
        seconds=int(seconds)
    )

    st.info(
        f"Current march duration: {int(minutes):02d}:"
        f"{int(seconds):02d}"
    )

    call = st.text_input(
        "Rally call time (HH:MM:SS UTC)",
        "12:00:00",
        key=f"call_{alliance}"
    )

    if st.button("Calculate arrival", key=f"arrival_{alliance}"):

        try:
            arrival = parse_clock(call) + duration

            st.success("Expected arrival: " + utc(arrival))

        except ValueError:
            st.error("Use HH:MM:SS format, for example 12:05:30.")

    st.divider()

    st.subheader("Multiple rally arrival timeline")

    st.write(
        "Enter one rally per line using this format:"
    )

    st.code(
        "12:00:00 | Castle | Rally 1\n"
        "12:00:30 | Castle | Rally 2"
    )

    raw = st.text_area(
        "Rally schedule",
        key=f"schedule_{alliance}",
        height=120
    )

    if st.button("Build arrival timeline", key=f"timeline_{alliance}"):

        rows = []
        errors = []

        for line in raw.splitlines():

            bits = [x.strip() for x in line.split("|")]

            if len(bits) != 3:
                errors.append(line)
                continue

            try:
                called = parse_clock(bits[0])
                arrived = called + duration

                rows.append({
                    "Call UTC": utc(called),
                    "Arrival UTC": utc(arrived),
                    "Target": bits[1],
                    "Rally": bits[2],
                    "_arrival": arrived
                })

            except ValueError:
                errors.append(line)

        rows.sort(key=lambda x: x["_arrival"])

        output = []

        for i, row in enumerate(rows):

            output.append({
                "Call UTC": row["Call UTC"],
                "Arrival UTC": row["Arrival UTC"],
                "Target": row["Target"],
                "Rally": row["Rally"],
                "Gap from previous": (
                    "—" if i == 0
                    else str(row["_arrival"] - rows[i-1]["_arrival"])
                )
            })

        if output:
            st.dataframe(
                pd.DataFrame(output),
                use_container_width=True,
                hide_index=True
            )

        if errors:
            st.warning("Check these entries: " + "; ".join(errors))

    st.divider()

    st.subheader("Enemy rally watch")

    enemy_call = st.text_input(
        "Observed enemy call time (HH:MM:SS UTC)",
        "12:05:00",
        key=f"enemy_{alliance}"
    )

    enemy_minutes = st.number_input(
        "Enemy march minutes",
        min_value=0,
        max_value=120,
        value=5,
        key=f"enemy_m_{alliance}"
    )

    enemy_seconds = st.number_input(
        "Enemy march seconds",
        min_value=0,
        max_value=59,
        value=10,
        key=f"enemy_s_{alliance}"
    )

    if st.button("Estimate enemy arrival", key=f"enemy_calc_{alliance}"):

        try:
            enemy_arrival = parse_clock(enemy_call) + timedelta(
                minutes=int(enemy_minutes),
                seconds=int(enemy_seconds)
            )

            st.warning("Estimated enemy arrival: " + utc(enemy_arrival))

            st.caption(
                "This uses the observed enemy call and entered march duration. "
                "It cannot predict an unknown enemy call."
            )

        except ValueError:
            st.error("Use HH:MM:SS format.")

    st.divider()

    st.subheader("Battle plan notes")

    st.text_area(
        "Objectives / assignments / final orders",
        key=f"orders_{alliance}",
        height=150
    )


# ---------------- SWORDLAND ----------------

elif page == "⚔️ Swordland":

    st.header("⚔️ Swordland — Three-Team Power Balancer")

    st.write(
        "Enter the roster as Name | Power. "
        "The app distributes the strongest players first "
        "to keep the three team totals as equal as possible."
    )

    uploads = st.file_uploader(
        "Upload roster screenshots for reference",
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=True,
        key="sword_upload"
    )

    if uploads:
        st.info(
            "Screenshots are uploaded for reference. "
            "Enter the names and powers in the box below; "
            "this version does not automatically read screenshot text."
        )

        for image_file in uploads:
            st.image(image_file, caption=image_file.name, width=250)

    raw = st.text_area(
        "Player roster — Name | Power",
        height=180,
        placeholder=(
            "Player A | 79.1M\n"
            "Player B | 50.8M\n"
            "Player C | 27.5M"
        )
    )

    if st.button("Balance into 3 teams"):

        players = parse_roster(raw)

        if len(players) < 3:
            st.error("Enter at least 3 players with valid power values.")

        else:

            teams = [[], [], []]
            totals = [0, 0, 0]

            for player in sorted(
                players,
                key=lambda x: x["Power"],
                reverse=True
            ):

                index = totals.index(min(totals))

                teams[index].append(player)
                totals[index] += player["Power"]

            st.session_state["sword_teams"] = teams
            st.session_state["sword_totals"] = totals

    if "sword_teams" in st.session_state:

        teams = st.session_state["sword_teams"]
        totals = st.session_state["sword_totals"]

        cols = st.columns(3)

        for i, col in enumerate(cols):

            with col:

                st.metric(
                    f"Team {i+1} total power",
                    fmt_power(totals[i])
                )

                team_data = [
                    {
                        "Player": p["Player"],
                        "Power": fmt_power(p["Power"])
                    }
                    for p in teams[i]
                ]

                st.dataframe(
                    pd.DataFrame(team_data),
                    use_container_width=True,
                    hide_index=True
                )

        st.metric(
            "Power difference",
            fmt_power(max(totals) - min(totals))
        )


# ---------------- BEAR HUNT ----------------

elif page == "🐻 Bear Hunt":

    st.header("🐻 Bear Hunt — March Formation Calculator")

    st.caption(
        "Default march capacity: 95,000 troops. "
        "Priority: Archers → Cavalry → Infantry."
    )

    capacity = st.number_input(
        "Maximum troops per march",
        min_value=1,
        max_value=500000,
        value=95000,
        step=1000
    )

    marches = st.number_input(
        "How many marches?",
        min_value=1,
        max_value=20,
        value=1,
        step=1
    )

    st.subheader("Total available troops")

    a, b, c = st.columns(3)

    with a:
        archers = st.number_input(
            "Total Archers",
            min_value=0,
            value=70000,
            step=1000
        )

    with b:
        cavalry = st.number_input(
            "Total Cavalry",
            min_value=0,
            value=50000,
            step=1000
        )

    with c:
        infantry = st.number_input(
            "Total Infantry",
            min_value=0,
            value=50000,
            step=1000
        )

    st.info(
        "Troops are allocated in priority order, then divided "
        "as evenly as possible between your marches."
    )

    if st.button("Calculate Bear formations"):

        march_count = int(marches)
        march_capacity = int(capacity)
        total_capacity = march_count * march_capacity

        remaining_capacity = total_capacity

        allocated = {
            "Archers": min(int(archers), remaining_capacity)
        }

        remaining_capacity -= allocated["Archers"]

        allocated["Cavalry"] = min(
            int(cavalry),
            remaining_capacity
        )

        remaining_capacity -= allocated["Cavalry"]

        allocated["Infantry"] = min(
            int(infantry),
            remaining_capacity
        )

        archer_rows = divide_evenly(
            allocated["Archers"], march_count
        )

        cavalry_rows = divide_evenly(
            allocated["Cavalry"], march_count
        )

        infantry_rows = divide_evenly(
            allocated["Infantry"], march_count
        )

        rows = []

        for i in range(march_count):

            total = (
                archer_rows[i]
                + cavalry_rows[i]
                + infantry_rows[i]
            )

            rows.append({
                "March": i + 1,
                "Archers": archer_rows[i],
                "Cavalry": cavalry_rows[i],
                "Infantry": infantry_rows[i],
                "Total": total,
                "Free capacity": march_capacity - total
            })

        st.subheader("Your march formations")

        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )

        st.metric(
            "Total troops assigned",
            f"{sum(row['Total'] for row in rows):,}"
        )

        st.write("**Troops allocated by priority**")

        st.write({
            "Archers": f"{allocated['Archers']:,}",
            "Cavalry": f"{allocated['Cavalry']:,}",
            "Infantry": f"{allocated['Infantry']:,}"
        })

        left = {
            "Archers": int(archers) - allocated["Archers"],
            "Cavalry": int(cavalry) - allocated["Cavalry"],
            "Infantry": int(infantry) - allocated["Infantry"]
        }

        st.write("**Troops remaining:**")

        st.write({
            key: f"{value:,}"
            for key, value in left.items()
        })

        st.caption(
            "No player names are used in Bear Hunt. "
            "Every march stays within its troop capacity."
        )


# ---------------- ALLIANCE MANAGEMENT ----------------

elif page == "👥 Alliance Management":

    st.header("👥 Alliance Management")

    st.warning(
        "Prototype module: information entered here "
        "is not stored in a shared secure database."
    )

    st.text_area("Alliance member / roster notes", height=180)


# ---------------- OFFICER NOTES ----------------

elif page == "🔒 Officer Notes":

    st.header("🔒 R4 / R5 Officer Notes")

    st.warning(
        "This is not a secure private chat. "
        "Do not enter confidential information here."
    )

    st.text_area("Officer notes", height=220)


# ---------------- EVENT CENTRE ----------------

elif page == "📅 Event Centre":

    st.header("📅 Kingshot Event Centre")

    kingdom = st.number_input(
        "Kingdom number",
        min_value=1,
        max_value=99999,
        value=2080
    )

    st.markdown(
        f"[Open Kingdom {int(kingdom)} community calendar]"
        f"(https://kingshot.net/calendar?kingdom={int(kingdom)})"
    )

    st.caption(
        "Community calendar only. Verify event dates in-game."
    )

    st.text_area("Alliance event reminders (UTC)", height=160)


# ---------------- FOOTER ----------------

st.sidebar.divider()
st.sidebar.caption("⚔️ NCL WAR ROOM • Prototype")
