

import streamlit as st
import pandas as pd
import re
from datetime import datetime, timedelta
from PIL import Image

st.set_page_config(page_title="NCL WAR ROOM", page_icon="⚔️", layout="wide")

st.title("⚔️ NCL WAR ROOM")
st.caption("Alliance Command Centre • All battle times in UTC")

# ---------------- SESSION DATA ----------------

for key, default in {
    "players": [],
    "kvk_orders": {},
    "swordland_teams": None,
    "bear_notes": ""
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

def parse_power(value):
    value = str(value).strip().upper().replace(",", "")
    multiplier = 1
    if value.endswith("K"):
        multiplier = 1_000
        value = value[:-1]
    elif value.endswith("M"):
        multiplier = 1_000_000
        value = value[:-1]
    elif value.endswith("B"):
        multiplier = 1_000_000_000
        value = value[:-1]
    try:
        return int(float(value) * multiplier)
    except:
        return None

def format_power(value):
    if value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.2f}B"
    if value >= 1_000_000:
        return f"{value / 1_000_000:.2f}M"
    return f"{value:,}"

def parse_roster(text):
    found = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue

        # Accepted formats:
        # PlayerName | 45.2M
        # PlayerName, 45200000
        # PlayerName - 45,200,000
        parts = re.split(r"\s*[|,\t]\s*|\s+-\s+", line)
        if len(parts) < 2:
            continue

        name = parts[0].strip()
        power = parse_power(parts[-1])

        if name and power and power > 0:
            found.append({"name": name, "power": power})

    return found

def parse_time(value):
    return datetime.strptime(value.strip(), "%H:%M:%S")

def utc_time(value):
    return value.strftime("%H:%M:%S UTC")

# ---------------- NAVIGATION ----------------

page = st.sidebar.radio(
    "Choose module",
    [
        "🏰 KvK Command Centre",
        "⚔️ Swordland Manager",
        "🐻 Bear Hunt",
        "👥 Alliance Management",
        "📅 Event Centre"
    ]
)

# ---------------- KVK ----------------

if page == "🏰 KvK Command Centre":
    st.header("🏰 KvK Battlefield Command Centre")
    st.write(
        "Plan the entire battlefield: castle, buildings, rallies, "
        "reinforcements, defence and reserves."
    )

    combination = st.selectbox(
        "Battle combination",
        ["NCL Only", "ARA + NCL", "OMG + NCL"]
    )

    st.subheader("1. Upload battlefield screenshots")
    screenshots = st.file_uploader(
        "Upload KvK screenshots (rosters, map, buildings, enemy information)",
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=True,
        key="kvk_screenshots"
    )

    ocr_text = ""
    if screenshots:
        try:
            import pytesseract
            for file in screenshots:
                image = Image.open(file).convert("RGB")
                st.image(image, caption=file.name, use_container_width=True)
                ocr_text += "\n" + pytesseract.image_to_string(image)
            st.success("Screenshot text extracted. Please verify it below.")
        except Exception as error:
            st.warning(
                "OCR is not available yet. You can still upload and view "
                "screenshots, then enter the important details manually."
            )

    st.text_area(
        "Extracted screenshot text — correct anything unclear",
        value=ocr_text,
        height=180,
        key="kvk_ocr_review"
    )

    st.subheader("2. Confirm player roster")
    st.caption("Enter one player per line: Player Name | Power (example: Ace | 45.2M)")

    roster_text = st.text_area(
        "Player names and power",
        placeholder="Ace | 45.2M\nChris | 28M\nKingK | 30M",
        height=150,
        key="kvk_roster_input"
    )

    if st.button("Add verified players to alliance database"):
        new_players = parse_roster(roster_text)
        existing = {p["name"].lower() for p in st.session_state.players}
        added = 0
        for player in new_players:
            if player["name"].lower() not in existing:
                st.session_state.players.append(player)
                existing.add(player["name"].lower())
                added += 1
        st.success(f"Added {added} new players. Please check the Alliance Management list.")

    st.subheader("3. Battlefield objectives")
    objectives = st.text_area(
        "List targets and important information from the screenshots",
        placeholder=(
            "Castle\n"
            "Enemy turret\n"
            "Our turret\n"
            "Enemy reinforcement route\n"
            "Defensive building\n"
            "Reserve / recovery area"
        ),
        height=130,
        key="kvk_objectives"
    )

    battle_notes = st.text_area(
        "Battle observations and instructions",
        placeholder="Enemy strength, likely attack direction, available alliances, "
                    "important restrictions, who must hold which building...",
        height=120,
        key="kvk_battle_notes"
    )

    st.subheader("4. Assign battle teams")
    players = sorted(
        st.session_state.players,
        key=lambda p: p["power"],
        reverse=True
    )

    if not players:
        st.info("Add verified players first to generate team assignments.")
    else:
        st.write(f"Verified players available: **{len(players)}**")

        rally_count = st.number_input(
            "Rally / strike team size",
            min_value=1, max_value=max(1, len(players)),
            value=min(5, len(players))
        )

        defence_count = st.number_input(
            "Defence / garrison team size",
            min_value=0, max_value=len(players),
            value=min(5, max(0, len(players) - int(rally_count)))
        )

        support_count = st.number_input(
            "Reinforcement / support team size",
            min_value=0, max_value=len(players),
            value=min(5, max(0, len(players) - int(rally_count) - int(defence_count)))
        )

        if st.button("Generate KvK team assignments"):
            assignments = []
            for index, player in enumerate(players):
                if index < rally_count:
                    role = "Rally / Strike"
                elif index < rally_count + defence_count:
                    role = "Defence / Garrison"
                elif index < rally_count + defence_count + support_count:
                    role = "Reinforcement / Support"
                else:
                    role = "Reserve"

                assignments.append({
                    "Player": player["name"],
                    "Power": format_power(player["power"]),
                    "Role": role
                })

            st.session_state["kvk_" + combination] = assignments

        assignments = st.session_state.get("kvk_" + combination, [])
        if assignments:
            st.subheader(f"{combination} — team assignments")
            st.dataframe(pd.DataFrame(assignments), use_container_width=True)

    st.divider()
    st.subheader("5. Rally timing planner")
    st.caption("Default march duration: 05:10. All times are UTC.")

    march_minutes = st.number_input(
        "March duration — minutes", min_value=0, max_value=120, value=5
    )
    march_seconds = st.number_input(
        "March duration — seconds", min_value=0, max_value=59, value=10
    )
    march_duration = timedelta(
        minutes=int(march_minutes), seconds=int(march_seconds)
    )

    timing_mode = st.radio(
        "Calculate",
        ["Arrival from rally call", "Rally call from desired arrival"]
    )

    if timing_mode == "Arrival from rally call":
        call_time = st.text_input("Rally call time (HH:MM:SS UTC)", "12:00:00")
        if st.button("Calculate rally arrival"):
            try:
                arrival = parse_time(call_time) + march_duration
                st.success(f"Expected arrival: {utc_time(arrival)}")
            except ValueError:
                st.error("Enter time in HH:MM:SS format.")
    else:
        arrival_time = st.text_input("Desired arrival time (HH:MM:SS UTC)", "12:05:10")
        if st.button("Calculate rally call time"):
            try:
                call = parse_time(arrival_time) - march_duration
                st.success(f"Rally must be called at: {utc_time(call)}")
            except ValueError:
                st.error("Enter time in HH:MM:SS format.")

    st.subheader("6. Multiple rally schedule")
    st.caption(
        "Enter one rally per line: Call Time | Target | Rally Leader. "
        "Example: 12:00:00 | Castle | Ace"
    )
    rally_input = st.text_area(
        "Rally schedule",
        placeholder="12:00:00 | Castle | Ace\n12:00:20 | Enemy Turret | Chris",
        height=120,
        key="rally_schedule_" + combination
    )

    if st.button("Build arrival timeline"):
        schedule = []
        errors = []
        for line in rally_input.splitlines():
            parts = [x.strip() for x in line.split("|")]
            if len(parts) != 3:
                errors.append(line)
                continue
            try:
                called = parse_time(parts[0])
                arrived = called + march_duration
                schedule.append({
                    "Call UTC": utc_time(called),
                    "Arrival UTC": utc_time(arrived),
                    "Target": parts[1],
                    "Rally Leader": parts[2],
                    "_arrival": arrived
                })
            except ValueError:
                errors.append(line)

        schedule.sort(key=lambda x: x["_arrival"])
        for i in range(len(schedule)):
            if i == 0:
                schedule[i]["Gap from previous"] = "—"
            else:
                gap = schedule[i]["_arrival"] - schedule[i-1]["_arrival"]
                schedule[i]["Gap from previous"] = str(gap)

        if schedule:
            st.session_state["kvk_orders"][combination] = schedule
            display = [{k: v for k, v in item.items() if not k.startswith("_")}
                       for item in schedule]
            st.dataframe(pd.DataFrame(display), use_container_width=True)

        if errors:
            st.warning("These lines need correction: " + "; ".join(errors))

    st.subheader("7. Battle orders")
    st.caption("Write the exact instructions for each phase. The app will not invent battle timings.")
    orders = st.text_area(
        "Team orders and timing",
        placeholder=(
            "12:00:00 UTC — Strike team — Attack enemy turret\n"
            "12:02:00 UTC — Support — Reinforce garrison\n"
            "12:05:00 UTC — Defence — Hold assigned building\n"
            "12:10:00 UTC — Reserve — Prepare for next order"
        ),
        height=160,
        key="orders_" + combination
    )

    if st.button("Show complete battle plan"):
        st.markdown(f"### {combination} battle plan")
        st.markdown("**Objectives**")
        st.write(objectives or "Not entered yet.")
        st.markdown("**Battle observations**")
        st.write(battle_notes or "Not entered yet.")
        st.markdown("**Team orders**")
        st.write(orders or "Not entered yet.")
        st.info("Verify all player assignments, targets and timings before sharing orders.")

# ---------------- SWORDLAND ----------------

elif page == "⚔️ Swordland Manager":
    st.header("⚔️ Swordland — Three Balanced Teams")
    st.write("Upload player screenshots, verify names and power, then balance by total power only.")

    files = st.file_uploader(
        "Upload Swordland roster screenshots",
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=True,
        key="sword_files"
    )

    extracted = ""
    if files:
        try:
            import pytesseract
            for file in files:
                image = Image.open(file).convert("RGB")
                st.image(image, caption=file.name, use_container_width=True)
                extracted += "\n" + pytesseract.image_to_string(image)
        except:
            st.warning("OCR not available. Enter the roster manually below.")

    st.text_area("OCR text — check and correct it", value=extracted, height=120)
    roster = st.text_area(
        "Verified roster: Name | Power",
        placeholder="Ace | 79.1M\nArtic Shiftz | 50.8M\nChris | 27.5M",
        height=150
    )

    if st.button("Balance three Swordland teams"):
        data = parse_roster(roster)
        if len(data) < 3:
            st.error("Enter at least three verified players.")
        else:
            teams = [[], [], []]
            totals = [0, 0, 0]
            for player in sorted(data, key=lambda p: p["power"], reverse=True):
                index = totals.index(min(totals))
                teams[index].append(player)
                totals[index] += player["power"]

            st.session_state.swordland_teams = (teams, totals)

    if st.session_state.swordland_teams:
        teams, totals = st.session_state.swordland_teams
        for i, team in enumerate(teams):
            st.markdown(f"### Team {i+1} — {format_power(totals[i])}")
            st.dataframe(pd.DataFrame([
                {"Player": p["name"], "Power": format_power(p["power"])}
                for p in team
            ]), use_container_width=True)
        st.write("Team power difference:", format_power(max(totals) - min(totals)))

# ---------------- BEAR ----------------

elif page == "🐻 Bear Hunt":
    st.header("🐻 Bear Hunt Planner")
    st.write("Plan rally holders, joiners and troop formations.")

    names = [p["name"] for p in st.session_state.players]
    holder = st.selectbox("Rally holder", ["Select"] + names)
    joiners = st.multiselect("Rally joiners", names)

    st.subheader("Troop formation")
    infantry = st.number_input("Infantry %", 0, 100, 10)
    cavalry = st.number_input("Cavalry %", 0, 100, 10)
    archers = st.number_input("Archers %", 0, 100, 80)

    if infantry + cavalry + archers != 100:
        st.warning("Troop percentages must total 100%.")
    else:
        st.success(f"Formation: {infantry}% Infantry / {cavalry}% Cavalry / {archers}% Archers")

    notes = st.text_area("Bear Hunt instructions", value=st.session_state.bear_notes)
    if st.button("Save Bear setup"):
        st.session_state.bear_notes = notes
        st.success("Bear setup saved for this session.")

# ---------------- ALLIANCE ----------------

elif page == "👥 Alliance Management":
    st.header("👥 Alliance Player Database")

    with st.form("add_player"):
        name = st.text_input("Player name")
        power = st.text_input("Player power (example: 45.2M)")
        submitted = st.form_submit_button("Add player")

        if submitted:
            value = parse_power(power)
            if name.strip() and value and value > 0:
                if name.lower() not in [p["name"].lower() for p in st.session_state.players]:
                    st.session_state.players.append({"name": name.strip(), "power": value})
                    st.success("Player added.")
                else:
                    st.warning("That player is already in the database.")
            else:
                st.error("Check the player name and power.")

    if st.session_state.players:
        st.dataframe(pd.DataFrame([
            {"Player": p["name"], "Power": format_power(p["power"])}
            for p in st.session_state.players
        ]), use_container_width=True)

        if st.button("Clear player database"):
            st.session_state.players = []
            st.rerun()
    else:
        st.info("No players added yet.")

# ---------------- EVENTS ----------------

elif page == "📅 Event Centre":
    st.header("📅 Event Centre")
    st.write("Event planning workspace")
    st.info(
        "Future event planners: Mobilization Championship, Vikings, "
        "Alliance Brawl and other Kingshot events."
    )
    st.text_area("Event instructions / reminders", height=180)

st.sidebar.divider()
st.sidebar.caption("NCL WAR ROOM • Times are UTC")
