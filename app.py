
import streamlit as st
from datetime import time

st.set_page_config(
    page_title="NCL WAR ROOM",
    page_icon="⚔️",
    layout="wide"
)

st.title("⚔️ NCL WAR ROOM")
st.subheader("Kingshot Alliance Command Centre")

st.info("NCL • ARA + NCL • OMG + NCL")

# Shared player database for this session
if "players" not in st.session_state:
    st.session_state.players = []

if "plans" not in st.session_state:
    st.session_state.plans = {
        "NCL Only": [],
        "ARA + NCL": [],
        "OMG + NCL": []
    }

st.divider()

module = st.sidebar.selectbox(
    "SELECT MODULE",
    [
        "🏰 KvK Command Centre",
        "⚔️ Swordland",
        "🐻 Bear Hunt",
        "👥 Alliance Management",
        "📅 Event Centre"
    ]
)

if module == "🏰 KvK Command Centre":

    st.header("🏰 KvK Command Centre")

    alliance = st.selectbox(
        "Select Battle Combination",
        ["NCL Only", "ARA + NCL", "OMG + NCL"]
    )

    st.subheader("📋 Shared Player Database")

    with st.form("add_player"):
        player = st.text_input("Player name")
        power = st.number_input(
            "Player power (millions)",
            min_value=0.0,
            step=0.1
        )
        add = st.form_submit_button("Add Player")

        if add and player.strip():
            if player.strip() not in [
                p["name"] for p in st.session_state.players
            ]:
                st.session_state.players.append({
                    "name": player.strip(),
                    "power": power
                })
                st.success("Player added!")
            else:
                st.warning("Player already exists.")

    if st.session_state.players:
        st.dataframe(
            st.session_state.players,
            use_container_width=True
        )
    else:
        st.caption("No players added yet.")

    st.divider()
    st.subheader(f"⚔️ {alliance} Battle Planner")

    with st.form("battle_plan"):
        rally_name = st.text_input("Rally / Battle name")

        rally_time = st.time_input(
            "Rally calling time",
            value=time(12, 0)
        )

        arrival_time = st.time_input(
            "Expected arrival time",
            value=time(12, 5)
        )

        player_names = [
            p["name"] for p in st.session_state.players
        ]

        assigned = st.multiselect(
            "Assign players",
            player_names
        )

        save = st.form_submit_button("Save Battle Plan")

        if save and rally_name.strip():
            st.session_state.plans[alliance].append({
                "rally": rally_name,
                "call": str(rally_time),
                "arrival": str(arrival_time),
                "players": assigned
            })
            st.success("Battle plan saved!")

    st.divider()
    st.subheader(f"📜 {alliance} Rally Timeline")

    plans = st.session_state.plans[alliance]

    if plans:
        for i, plan in enumerate(plans, 1):
            with st.expander(
                f"{i}. {plan['rally']}"
            ):
                st.write("Call time:", plan["call"])
                st.write("Arrival time:", plan["arrival"])
                st.write("Assigned players:", ", ".join(
                    plan["players"]
                ) or "No players assigned")
    else:
        st.info("No battle plans yet.")

elif module == "⚔️ Swordland":
    st.header("⚔️ Swordland Manager")
    st.write("Three-team balancing will be added here.")

elif module == "🐻 Bear Hunt":
    st.header("🐻 Bear Hunt Optimizer")
    st.write("Rally holder and joiner planning will be added here.")

elif module == "👥 Alliance Management":
    st.header("👥 Alliance Management")
    st.write("Player database and officer management.")

elif module == "📅 Event Centre":
    st.header("📅 Event Centre")
    st.write("Event schedules and reminders.")

st.divider()
st.caption("NCL WAR ROOM | Version 0.2")
