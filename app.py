
import streamlit as st
import pandas as pd
import math
from io import BytesIO
from datetime import datetime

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
    background: #fff;
    color: #111;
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
    font-size: clamp(48px,9vw,105px);
    font-weight: 900;
    letter-spacing: -5px;
    text-align: center;
    color: #111;
    line-height: 1.05;
    margin-top: 35px;
}
.calligraphy {
    font-family: 'Great Vibes', cursive;
    font-size: clamp(48px,7vw,72px);
    text-align: center;
    color: #222;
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
    color: #555;
    font-size: 12px;
    letter-spacing: 4px;
    margin-top: 20px;
}
.hero {
    border: 1px solid #ddd;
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
.stButton>button,
.stDownloadButton>button {
    background: #000 !important;
    color: #fff !important;
    border: 1px solid #000 !important;
    border-radius: 12px;
    min-height: 50px;
    font-weight: 800;
    letter-spacing: 1px;
}
.stButton>button:hover,
.stButton>button:focus,
.stDownloadButton>button:hover {
    background: #000 !important;
    color: #fff !important;
}
.stButton>button *,
.stButton>button p,
.stDownloadButton>button * {
    color: #fff !important;
    -webkit-text-fill-color: #fff !important;
}
.stApp input,
.stApp textarea,
[data-baseweb="input"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextInput"] input {
    background: #000 !important;
    color: #fff !important;
    -webkit-text-fill-color: #fff !important;
    caret-color: #fff !important;
    font-weight: 800 !important;
    opacity: 1 !important;
}
div[data-testid="stNumberInput"] input {
    font-size: 24px !important;
    border: 1px solid #777 !important;
    border-radius: 10px !important;
    min-height: 52px;
}
div[data-testid="stNumberInput"] button {
    color: #fff !important;
    background: #222 !important;
}
div[data-testid="stMetric"] {
    background: #f2f2f2 !important;
    padding: 20px;
    border: 1px solid #ddd;
    border-radius: 16px;
}
div[data-testid="stMetricValue"] {
    color: #111 !important;
    font-size: 30px !important;
    font-weight: 900 !important;
}
div[data-testid="stMetricLabel"] {
    color: #333 !important;
    font-weight: 700 !important;
}
div[data-testid="stProgressBar"]>div {
    background: #ddd !important;
    height: 14px;
    border-radius: 20px;
}
div[data-testid="stProgressBar"]>div>div {
    background: #222 !important;
    border-radius: 20px;
}
.stMarkdown, label, p {
    color: #111;
}
hr {
    border-color: #ddd;
}
div[data-testid="stDataFrame"] {
    border: 1px solid #ddd;
    border-radius: 12px;
}
div[data-testid="stAlert"],
div[data-testid="stAlertContainer"],
div[data-testid="stAlert"]>div {
    background: #000 !important;
    border-radius: 12px !important;
}
div[data-testid="stAlert"] *,
div[data-testid="stAlertContainer"] * {
    color: #fff !important;
    -webkit-text-fill-color: #fff !important;
    fill: #fff !important;
    font-weight: 600 !important;
}
.stApp label,
.stApp label p,
.stApp h1,
.stApp h2,
.stApp h3,
div[data-testid="stCaptionContainer"],
div[data-testid="stCaptionContainer"] p,
div[data-testid="stMetricLabel"] p {
    color: #111 !important;
    -webkit-text-fill-color: #111 !important;
}
div[data-testid="stNumberInput"] button svg {
    fill: #fff !important;
    color: #fff !important;
}
</style>
""", unsafe_allow_html=True)


# ================= SESSION =================

for key, default in {
    "page": "Welcome",
    "bear_result": None,
    "ratio_result": None,
    "swordland_result": None,
    "swordland_players": []
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def go(page):
    st.session_state.page = page
    st.rerun()


# ================= SHARED CALCULATORS =================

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


def allocate_by_ratio(target, weights, available):
    allocation = [0, 0, 0]
    remaining = int(target)

    while remaining > 0:
        active = [
            i for i in range(3)
            if weights[i] > 0 and allocation[i] < available[i]
        ]

        current_weights = weights

        if not active:
            active = [
                i for i in range(3)
                if allocation[i] < available[i]
            ]
            current_weights = [1, 1, 1]

            if not active:
                break

        weight_total = sum(
            current_weights[i] for i in active
        )

        if weight_total <= 0:
            break

        exact = {
            i: remaining * current_weights[i] / weight_total
            for i in active
        }

        assigned = 0

        for i in active:
            take = min(
                math.floor(exact[i]),
                available[i] - allocation[i]
            )
            allocation[i] += take
            assigned += take

        remaining -= assigned

        if remaining <= 0:
            break

        if assigned == 0:
            candidates = [
                i for i in active
                if allocation[i] < available[i]
            ]

            if not candidates:
                break

            candidates.sort(
                key=lambda i: exact[i] - math.floor(exact[i]),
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

    base = total_to_deploy // marches
    extra = total_to_deploy % marches

    rows = []

    for idx in range(marches):
        target = base + (1 if idx < extra else 0)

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
            "March": idx + 1,
            "Infantry": formation[0],
            "Cavalry": formation[1],
            "Archers": formation[2],
            "Total": total,
            "Free Capacity": capacity - total
        })

    return {
        "rows": rows,
        "deployed": sum(r["Total"] for r in rows),
        "remaining": {
            "Infantry": available[0],
            "Cavalry": available[1],
            "Archers": available[2]
        },
        "capacity": capacity,
        "total_capacity": total_capacity,
        "total_available": total_available
    }


# ================= SWORDLAND BUILDINGS =================

BUILDINGS = [
    {
        "name": "Sanctum 1",
        "type": "Sanctum",
        "phase": "Start",
        "first": 6000,
        "per_min": 1200,
        "priority": 2
    },
    {
        "name": "Sanctum 2",
        "type": "Sanctum",
        "phase": "Start",
        "first": 6000,
        "per_min": 1200,
        "priority": 2
    },
    {
        "name": "Abbey 1",
        "type": "Abbey",
        "phase": "Start",
        "first": 3000,
        "per_min": 600,
        "priority": 3
    },
    {
        "name": "Abbey 2",
        "type": "Abbey",
        "phase": "Start",
        "first": 3000,
        "per_min": 600,
        "priority": 3
    },
    {
        "name": "Abbey 3",
        "type": "Abbey",
        "phase": "Start",
        "first": 3000,
        "per_min": 600,
        "priority": 3
    },
    {
        "name": "Abbey 4",
        "type": "Abbey",
        "phase": "Start",
        "first": 3000,
        "per_min": 600,
        "priority": 3
    },
    {
        "name": "Stable",
        "type": "Stable",
        "phase": "Start",
        "first": 1200,
        "per_min": 240,
        "priority": 4
    },
    {
        "name": "Bell Tower",
        "type": "Bell Tower",
        "phase": "Start",
        "first": 1200,
        "per_min": 240,
        "priority": 4
    },
    {
        "name": "Swordshrine",
        "type": "Swordshrine",
        "phase": "20 min",
        "first": 9000,
        "per_min": 1800,
        "priority": 1
    },
    {
        "name": "Mercenary",
        "type": "Mercenary",
        "phase": "20 min",
        "first": 1200,
        "per_min": 240,
        "priority": 4
    },
    {
        "name": "Reformation",
        "type": "Reformation",
        "phase": "20 min",
        "first": 1200,
        "per_min": 240,
        "priority": 4
    }
]


# ================= SWORDLAND TEAM ENGINE =================

def make_swordland_plan(players):
    """
    Balance players into three teams.
    In the opening phase, each player is assigned to only
    one opening building.
    After 20 minutes, teams redeploy to the three unlocked
    buildings. The later phase is a separate deployment.
    """

    teams = [[], [], []]
    powers = [0, 0, 0]

    sorted_players = sorted(
        players,
        key=lambda p: p["Power"],
        reverse=True
    )

    # Balance the three teams by total player power.
    for player in sorted_players:
        target = min(
            range(3),
            key=lambda i: (powers[i], len(teams[i]))
        )

        teams[target].append(player)
        powers[target] += player["Power"]

    opening_buildings = [
        b for b in BUILDINGS
        if b["phase"] == "Start"
    ]

    opening_buildings.sort(
        key=lambda b: (b["priority"], -b["first"])
    )

    late_buildings = [
        b for b in BUILDINGS
        if b["phase"] == "20 min"
    ]

    late_buildings.sort(
        key=lambda b: (b["priority"], -b["first"])
    )

    assignments = []

    # Each team is responsible for its allocated opening buildings.
    # Team members are split between those buildings so that one
    # player is not assigned to multiple opening objectives.
    team_buildings = {
        0: [],
        1: [],
        2: []
    }

    for index, building in enumerate(opening_buildings):
        team_buildings[index % 3].append(building)

    for team_index in range(3):
        members = sorted(
            teams[team_index],
            key=lambda p: p["Power"],
            reverse=True
        )

        buildings = team_buildings[team_index]
        groups = [[] for _ in buildings]

        # Spread members across their team's opening buildings.
        for member_index, member in enumerate(members):
            if groups:
                groups[member_index % len(groups)].append(member)

        for building_index, building in enumerate(buildings):
            group = sorted(
                groups[building_index],
                key=lambda p: p["Power"],
                reverse=True
            )

            leader = group[0] if group else None
            joiners = group[1:] if len(group) > 1 else []

            assignments.append({
                "Building": building["name"],
                "Unlock": "Start",
                "Team": f"TEAM {team_index + 1}",
                "Leader": leader["Name"] if leader else "UNASSIGNED",
                "Leader Power": leader["Power"] if leader else 0,
                "Joiners": [p["Name"] for p in joiners],
                "Member Count": len(group),
                "First Control": building["first"],
                "Points/min": building["per_min"]
            })

    # After 20 minutes, all three teams redeploy.
    # This is a new phase, so players can move from their opening
    # assignment to their late-game assignment.
    for team_index, building in enumerate(late_buildings):
        members = sorted(
            teams[team_index],
            key=lambda p: p["Power"],
            reverse=True
        )

        leader = members[0] if members else None
        joiners = members[1:] if len(members) > 1 else []

        assignments.append({
            "Building": building["name"],
            "Unlock": "20 min",
            "Team": f"TEAM {team_index + 1}",
            "Leader": leader["Name"] if leader else "UNASSIGNED",
            "Leader Power": leader["Power"] if leader else 0,
            "Joiners": [p["Name"] for p in joiners],
            "Member Count": len(members),
            "First Control": building["first"],
            "Points/min": building["per_min"]
        })

    return teams, powers, assignments


# ================= PDF GENERATOR =================

def create_strategy_pdf(teams, powers, assignments):
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
        PageBreak
    )
    from reportlab.lib import colors
    from reportlab.lib.styles import (
        getSampleStyleSheet,
        ParagraphStyle
    )
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.units import mm
    from xml.sax.saxutils import escape

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=10 * mm,
        leftMargin=10 * mm,
        topMargin=12 * mm,
        bottomMargin=12 * mm
    )

    styles = getSampleStyleSheet()

    title = ParagraphStyle(
        "NCLTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=19,
        leading=23,
        alignment=TA_CENTER,
        textColor=colors.black,
        spaceAfter=5
    )

    subtitle = ParagraphStyle(
        "NCLSub",
        parent=styles["Normal"],
        fontSize=8,
        alignment=TA_CENTER,
        textColor=colors.grey,
        spaceAfter=14
    )

    small_style = ParagraphStyle(
        "NCLSmall",
        parent=styles["BodyText"],
        fontSize=7,
        leading=9
    )

    story = [
        Paragraph(
            "NCL WAR ROOM — SWORDLAND STRATEGY",
            title
        ),
        Paragraph(
            "Three-team deployment • Generated "
            + datetime.now().strftime("%d %b %Y, %H:%M"),
            subtitle
        )
    ]

    story.append(
        Paragraph("BATTLE PLAN", styles["Heading2"])
    )

    story.append(
        Paragraph(
            "Opening phase: capture the 2 Sanctums, 4 Abbeys, "
            "Stable and Bell Tower. Swordshrine, Mercenary and "
            "Reformation unlock after 20 minutes. At unlock, "
            "redeploy the three teams. Prioritise Swordshrine, "
            "then Sanctums, then Abbeys. Use small buildings for "
            "early points and spare marches for undercellars.",
            styles["BodyText"]
        )
    )

    story.append(Spacer(1, 8))

    story.append(
        Paragraph("BUILDING VALUE REFERENCE", styles["Heading2"])
    )

    value_data = [
        ["Building", "First control", "Points/min"],
        ["Swordshrine", "9,000", "1,800"],
        ["Sanctum", "6,000", "1,200"],
        ["Abbey", "3,000", "600"],
        ["Small buildings", "1,200", "240"]
    ]

    value_table = Table(
        value_data,
        colWidths=[65 * mm, 45 * mm, 45 * mm]
    )

    value_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.black),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 6),
            ("FONTSIZE", (0, 0), (-1, -1), 8)
        ])
    )

    story.extend([
        value_table,
        Spacer(1, 10),
        Paragraph("THREE BALANCED TEAMS", styles["Heading2"])
    ])

    for i, team in enumerate(teams):
        names = ", ".join(
            f'{escape(p["Name"])} ({p["Power"]:,})'
            for p in team
        ) or "No players"

        story.append(
            Paragraph(
                f"<b>TEAM {i + 1} — {powers[i]:,} total power</b><br/>"
                f"{names}",
                styles["BodyText"]
            )
        )
        story.append(Spacer(1, 5))

    story.append(PageBreak())

    story.append(
        Paragraph("BUILDING LEADERS & JOINERS", styles["Heading2"])
    )

    for phase in ["Start", "20 min"]:
        phase_title = (
            "OPENING PHASE — AVAILABLE FROM START"
            if phase == "Start"
            else "UNLOCK PHASE — AFTER 20 MINUTES"
        )

        story.append(
            Paragraph(phase_title, styles["Heading3"])
        )

        phase_assignments = [
            a for a in assignments
            if a["Unlock"] == phase
        ]

        data = [[
            "Building",
            "Team",
            "Leader",
            "Joiners",
            "First",
            "/min"
        ]]

        for assignment in phase_assignments:
            joiners = ", ".join(
                escape(name)
                for name in assignment["Joiners"]
            ) or "—"

            data.append([
                assignment["Building"],
                assignment["Team"],
                assignment["Leader"],
                Paragraph(joiners, small_style),
                f'{assignment["First Control"]:,}',
                f'{assignment["Points/min"]:,}'
            ])

        table = Table(
            data,
            colWidths=[
                29 * mm,
                19 * mm,
                29 * mm,
                69 * mm,
                18 * mm,
                18 * mm
            ],
            repeatRows=1
        )

        table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.black),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("PADDING", (0, 0), (-1, -1), 4)
            ])
        )

        story.append(table)
        story.append(Spacer(1, 12))

    story.append(
        Paragraph(
            "<b>Deployment note:</b> Opening assignments split each "
            "team's members between its allocated buildings, so a "
            "player is not listed at multiple simultaneous opening "
            "objectives. After the 20-minute unlock, teams redeploy "
            "to the three late buildings. Confirm attendance, march "
            "availability and battlefield conditions before deployment.",
            styles["BodyText"]
        )
    )

    doc.build(story)
    buffer.seek(0)

    return buffer.getvalue()


# ================= WELCOME =================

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

    st.markdown(
        '<div class="hero"><div class="section-title">'
        'THE BATTLEFIELD</div></div>',
        unsafe_allow_html=True
    )

    _, center, _ = st.columns([1, 1, 1])

    with center:
        if st.button(
            "ENTER WAR ROOM",
            use_container_width=True
        ):
            go("Home")


# ================= HOME =================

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

    cards = [
        (
            "BEAR TRAP",
            "Troop Deployment Centre",
            "OPEN BEAR TRAP",
            "Bear Trap"
        ),
        (
            "RATIO-BASED TROOP FORMATION",
            "Custom Troop Ratio Calculator",
            "OPEN RATIO FORMATION",
            "Ratio Formation"
        ),
        (
            "SWORDLAND",
            "Three-team battle planner",
            "OPEN SWORDLAND",
            "Swordland"
        )
    ]

    for title_text, desc, button_text, page in cards:

        st.markdown(
            f'<div class="hero">'
            f'<div class="section-title">{title_text}</div>'
            f'<p style="color:#666;">{desc}</p>'
            f'</div>',
            unsafe_allow_html=True
        )

        if st.button(
            button_text,
            use_container_width=True,
            key="home_" + page
        ):
            go(page)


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

    total = archers + cavalry + infantry

    x, y = st.columns(2)
    x.metric("TOTAL TROOPS", f"{total:,}")
    y.metric(
        "TOTAL MARCH CAPACITY",
        f"{marches * capacity:,}"
    )

    if st.button(
        "CALCULATE MARCHES",
        use_container_width=True
    ):

        count = int(marches)
        cap = int(capacity)

        aa, al = distribute_evenly(
            int(archers),
            [cap] * count
        )

        room = [
            cap - aa[i]
            for i in range(count)
        ]

        ca, cl = distribute_evenly(
            int(cavalry),
            room
        )

        room = [
            room[i] - ca[i]
            for i in range(count)
        ]

        ia = [0] * count
        il = int(infantry)

        for i in range(count):
            take = min(1000, room[i], il)
            ia[i] = take
            il -= take

        rows = []

        for i in range(count):
            total_row = aa[i] + ca[i] + ia[i]

            rows.append({
                "March": i + 1,
                "Archers": aa[i],
                "Cavalry": ca[i],
                "Infantry": ia[i],
                "Total": total_row,
                "Free Capacity": cap - total_row
            })

        st.session_state.bear_result = {
            "rows": rows,
            "deployed": sum(r["Total"] for r in rows),
            "remaining": {
                "Archers": al,
                "Cavalry": cl,
                "Infantry": il
            },
            "capacity": cap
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

            c1, c2, c3 = st.columns(3)

            c1.metric("ARCHERS", f"{row['Archers']:,}")
            c2.metric("CAVALRY", f"{row['Cavalry']:,}")
            c3.metric("INFANTRY", f"{row['Infantry']:,}")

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

        st.dataframe(
            pd.DataFrame(result["rows"]),
            use_container_width=True,
            hide_index=True
        )

        st.success("FORMATION CALCULATED")

    st.divider()
    st.caption("NCL WAR ROOM • ALLIANCE OPERATIONS")


# ================= RATIO FORMATION =================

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
        infantry_ratio +
        cavalry_ratio +
        archer_ratio
    )

    st.caption(f"Combined ratio: {total_ratio}")

    st.divider()

    if st.button(
        "CALCULATE TROOP FORMATION",
        use_container_width=True
    ):

        if total_ratio <= 0:
            st.session_state.ratio_result = None
            st.error(
                "Please enter at least one positive ratio."
            )

        elif total_troops <= 0:
            st.session_state.ratio_result = None
            st.error(
                "Please enter your available troops."
            )

        else:
            st.session_state.ratio_result = (
                calculate_ratio_marches(
                    int(infantry),
                    int(cavalry),
                    int(archers),
                    int(capacity),
                    int(marches),
                    int(infantry_ratio),
                    int(cavalry_ratio),
                    int(archer_ratio)
                )
            )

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

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "🛡️ INFANTRY",
                f"{row['Infantry']:,}"
            )

            c2.metric(
                "🐎 CAVALRY",
                f"{row['Cavalry']:,}"
            )

            c3.metric(
                "🏹 ARCHERS",
                f"{row['Archers']:,}"
            )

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
                "Some troops remain because total march capacity "
                "is lower than available troops."
            )

        st.success("RATIO FORMATION CALCULATED")

    st.divider()
    st.caption("NCL WAR ROOM • ALLIANCE OPERATIONS")


# ================= SWORDLAND =================

elif st.session_state.page == "Swordland":

    if st.button("← MAIN MENU"):
        go("Home")

    st.markdown(
        '<div class="calligraphy">Swordland</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">THREE-TEAM BATTLE PLANNER</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("## BATTLEFIELD OBJECTIVES")

    st.caption(
        "11 buildings • 8 available at the start • "
        "3 unlock after 20 minutes."
    )

    building_df = pd.DataFrame([
        {
            "Building": b["name"],
            "Unlock": b["phase"],
            "First control": f'{b["first"]:,}',
            "Points/min": f'{b["per_min"]:,}',
            "Priority": b["priority"]
        }
        for b in BUILDINGS
    ])

    st.dataframe(
        building_df,
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Priority: Swordshrine (9,000 + 1,800/min) → "
        "Sanctums (6,000 + 1,200/min) → "
        "Abbeys (3,000 + 600/min) → "
        "small buildings (1,200 + 240/min). "
        "Swordshrine, Mercenary and Reformation unlock at 20 minutes. "
        "Undercellars are side work for spare marches."
    )

    st.divider()

    st.markdown("## AUTOMATIC PLAYER RECOGNITION")

    st.write(
        "Upload your Kingshot Swordland roster screenshots. "
        "The app is being prepared to recognise player names and "
        "power automatically, combine multiple screenshots and "
        "remove duplicate players."
    )

    uploads = st.file_uploader(
        "UPLOAD PLAYER SCREENSHOTS",
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=True,
        key="swordland_uploads"
    )

    if uploads:

        st.success(
            f"{len(uploads)} screenshot(s) uploaded for this session."
        )

        with st.expander("VIEW UPLOADED SCREENSHOTS"):

            for file in uploads:
                st.image(
                    file,
                    caption=file.name,
                    use_container_width=True
                )

        st.warning(
            "Automatic screenshot reading is not connected yet. "
            "The sample screenshot is needed to configure and test OCR."
        )

    else:
        st.info(
            "Upload your Swordland roster screenshots here. "
            "No manual player entry is required."
        )

    # The OCR connection will populate this list after it is added.
    players = st.session_state.swordland_players

    if players and len(players) >= 3:

        st.divider()
        st.markdown("## RECOGNISED PLAYERS")

        st.metric("TOTAL PLAYERS", len(players))

        player_df = pd.DataFrame(players).sort_values(
            "Power",
            ascending=False
        )

        st.dataframe(
            player_df,
            use_container_width=True,
            hide_index=True
        )

        if st.button(
            "GENERATE SWORDLAND STRATEGY",
            use_container_width=True
        ):
            st.session_state.swordland_result = (
                make_swordland_plan(players)
            )

        result = st.session_state.swordland_result

        if result:

            teams, powers, assignments = result

            st.divider()
            st.markdown("## THREE-TEAM POWER BALANCE")

            cols = st.columns(3)

            for i, col in enumerate(cols):

                col.metric(
                    f"TEAM {i + 1}",
                    f"{powers[i]:,}",
                    f"{len(teams[i])} players"
                )

                names = ", ".join(
                    p["Name"] for p in teams[i]
                )

                col.caption(
                    names if names else "No players"
                )

            spread = max(powers) - min(powers)

            st.caption(
                "Power difference between strongest and weakest team: "
                f"{spread:,}"
            )

            st.divider()
            st.markdown("## BUILDING ASSIGNMENTS")

            for phase in ["Start", "20 min"]:

                if phase == "Start":
                    st.markdown("### OPENING PHASE")
                    st.caption("Available from the start.")

                else:
                    st.markdown("### 20-MINUTE UNLOCK PHASE")
                    st.caption(
                        "Redeploy after Swordshrine, Mercenary "
                        "and Reformation unlock."
                    )

                phase_assignments = [
                    a for a in assignments
                    if a["Unlock"] == phase
                ]

                for assignment in phase_assignments:

                    with st.expander(
                        f'{assignment["Building"]} • '
                        f'{assignment["Team"]}',
                        expanded=True
                    ):

                        c1, c2 = st.columns(2)

                        c1.metric(
                            "LEADER",
                            assignment["Leader"]
                        )

                        c2.metric(
                            "ASSIGNED PLAYERS",
                            assignment["Member Count"]
                        )

                        st.write(
                            "Joiners: "
                            + (
                                ", ".join(assignment["Joiners"])
                                if assignment["Joiners"]
                                else "No joiners assigned"
                            )
                        )

                        st.caption(
                            f'First control: '
                            f'{assignment["First Control"]:,} • '
                            f'Holding: '
                            f'{assignment["Points/min"]:,} points/min'
                        )

            st.divider()
            st.markdown("## DOWNLOAD YOUR STRATEGY")

            try:

                pdf = create_strategy_pdf(
                    teams,
                    powers,
                    assignments
                )

                st.download_button(
                    "DOWNLOAD SWORDLAND STRATEGY PDF",
                    data=pdf,
                    file_name="NCL_Swordland_Strategy.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

            except Exception as exc:
                st.error(
                    f"PDF generation failed: {exc}"
                )

            st.caption(
                "Review attendance, march availability and "
                "battlefield conditions before deployment."
            )

    else:

        st.info(
            "The player recognition system is waiting for the "
            "sample screenshots. Once OCR is connected and the "
            "players are recognised, team balancing, assignments "
            "and PDF download will become available."
        )

    st.divider()
    st.caption("NCL WAR ROOM • ALLIANCE OPERATIONS")
