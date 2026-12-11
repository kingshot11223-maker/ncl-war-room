import streamlit as st
import pandas as pd
import math
import re
from io import BytesIO
from datetime import datetime
from PIL import Image, ImageOps, ImageEnhance, ImageFilter

st.set_page_config(page_title="NCL WAR ROOM", page_icon="⚔️", layout="wide")

# =========================================================
# DESIGN
# =========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Great+Vibes&family=Inter:wght@400;500;600;700;800;900&display=swap');
html, body, [class*="css"] {font-family:'Inter',sans-serif;}
.stApp {background:#fff;color:#111;}
header, footer {visibility:hidden;}
.block-container {max-width:1200px;padding-top:2rem;padding-bottom:4rem;}
.main-title {font-size:clamp(48px,9vw,105px);font-weight:900;letter-spacing:-5px;text-align:center;color:#111;line-height:1.05;margin-top:35px;}
.calligraphy {font-family:'Great Vibes',cursive;font-size:clamp(48px,7vw,72px);text-align:center;color:#222;margin-top:5px;}
.welcome {text-align:center;font-size:13px;letter-spacing:9px;font-weight:700;}
.subtitle {text-align:center;color:#555;font-size:12px;letter-spacing:4px;margin-top:20px;}
.hero {border:1px solid #ddd;border-radius:24px;padding:40px 25px;text-align:center;margin:25px 0;}
.section-title {font-size:30px;font-weight:900;letter-spacing:2px;}
.stButton>button,.stDownloadButton>button {background:#000!important;color:#fff!important;border:1px solid #000!important;border-radius:12px;min-height:50px;font-weight:800;letter-spacing:1px;}
.stButton>button:hover,.stButton>button:focus,.stDownloadButton>button:hover {background:#000!important;color:#fff!important;}
.stButton>button *, .stButton>button p,.stDownloadButton>button * {color:#fff!important;-webkit-text-fill-color:#fff!important;}
.stApp input,.stApp textarea,[data-baseweb="input"] input,[data-testid="stNumberInput"] input,[data-testid="stTextInput"] input {background:#000!important;color:#fff!important;-webkit-text-fill-color:#fff!important;caret-color:#fff!important;font-weight:800!important;opacity:1!important;}
div[data-testid="stNumberInput"] input {font-size:24px!important;border:1px solid #777!important;border-radius:10px!important;min-height:52px;}
div[data-testid="stNumberInput"] button {color:#fff!important;background:#222!important;}
div[data-testid="stMetric"] {background:#f2f2f2!important;padding:20px;border:1px solid #ddd;border-radius:16px;}
div[data-testid="stMetricValue"] {color:#111!important;font-size:30px!important;font-weight:900!important;}
div[data-testid="stMetricLabel"] {color:#333!important;font-weight:700!important;}
div[data-testid="stProgressBar"]>div {background:#ddd!important;height:14px;border-radius:20px;}
div[data-testid="stProgressBar"]>div>div {background:#222!important;border-radius:20px;}
.stMarkdown,label,p {color:#111;}
hr {border-color:#ddd;}
div[data-testid="stDataFrame"] {border:1px solid #ddd;border-radius:12px;}
div[data-testid="stAlert"],div[data-testid="stAlertContainer"],div[data-testid="stAlert"]>div {background:#000!important;border-radius:12px!important;}
div[data-testid="stAlert"] *,div[data-testid="stAlertContainer"] * {color:#fff!important;-webkit-text-fill-color:#fff!important;fill:#fff!important;font-weight:600!important;}
.stApp label,.stApp label p,.stApp h1,.stApp h2,.stApp h3,div[data-testid="stCaptionContainer"],div[data-testid="stCaptionContainer"] p,div[data-testid="stMetricLabel"] p {color:#111!important;-webkit-text-fill-color:#111!important;}
div[data-testid="stNumberInput"] button svg {fill:#fff!important;color:#fff!important;}
div[data-testid="stExpander"] details > summary,
div[data-testid="stExpander"] details > summary p,
div[data-testid="stExpander"] details > summary span,
div[data-testid="stExpander"] details > summary svg {
    color:#fff!important;-webkit-text-fill-color:#fff!important;fill:#fff!important;
}
div[data-testid="stExpander"] details > summary {background:#171717!important;}
div[data-testid="stExpander"] details > summary:hover {background:#292929!important;}
div[data-testid="stExpander"] details > div {background:#fff!important;color:#111!important;}
div[data-testid="stExpander"] details > div * {color:#111!important;-webkit-text-fill-color:#111!important;}
</style>
""", unsafe_allow_html=True)


# =========================================================
# SESSION STATE
# =========================================================
defaults = {
    "page": "Welcome",
    "bear_result": None,
    "ratio_result": None,
    "swordland_result": None,
    "swordland_players": [],
    "swordland_ocr_candidates": [],
    "swordland_ocr_warnings": [],
    "swordland_ocr_text": ""
}

for key, default in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = default


def go(page):
    st.session_state.page = page
    st.rerun()


# =========================================================
# SHARED CALCULATORS
# =========================================================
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
        group = [i for i in available if allocation[i] == lowest]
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

        weight_total = sum(current_weights[i] for i in active)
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
    infantry, cavalry, archers, capacity, marches,
    infantry_ratio, cavalry_ratio, archer_ratio
):
    available = [int(infantry), int(cavalry), int(archers)]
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
            target, weights, available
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


# =========================================================
# SWORDLAND BUILDINGS
# =========================================================
BUILDINGS = [
    {"name": "Sanctum 1", "type": "Sanctum", "phase": "Start", "first": 6000, "per_min": 1200, "priority": 2},
    {"name": "Sanctum 2", "type": "Sanctum", "phase": "Start", "first": 6000, "per_min": 1200, "priority": 2},
    {"name": "Abbey 1", "type": "Abbey", "phase": "Start", "first": 3000, "per_min": 600, "priority": 3},
    {"name": "Abbey 2", "type": "Abbey", "phase": "Start", "first": 3000, "per_min": 600, "priority": 3},
    {"name": "Abbey 3", "type": "Abbey", "phase": "Start", "first": 3000, "per_min": 600, "priority": 3},
    {"name": "Abbey 4", "type": "Abbey", "phase": "Start", "first": 3000, "per_min": 600, "priority": 3},
    {"name": "Stable", "type": "Stable", "phase": "Start", "first": 1200, "per_min": 240, "priority": 4},
    {"name": "Bell Tower", "type": "Bell Tower", "phase": "Start", "first": 1200, "per_min": 240, "priority": 4},
    {"name": "Swordshrine", "type": "Swordshrine", "phase": "20 min", "first": 9000, "per_min": 1800, "priority": 1},
    {"name": "Mercenary", "type": "Mercenary", "phase": "20 min", "first": 1200, "per_min": 240, "priority": 4},
    {"name": "Reformation", "type": "Reformation", "phase": "20 min", "first": 1200, "per_min": 240, "priority": 4},
]


# =========================================================
# SWORDLAND OCR
# =========================================================
def parse_power_token(token):
    """
    Supports values such as:
    79,100,000
    79100000
    79.1M
    50.8M
    950K
    """

    token = token.strip().upper()
    token = token.replace(",", "").replace(" ", "")
    token = token.replace("O", "0")

    match = re.search(r"(\d+(?:\.\d+)?)([KMB]?)", token)

    if not match:
        return None

    number = float(match.group(1))
    suffix = match.group(2)

    multiplier = {
        "": 1,
        "K": 1_000,
        "M": 1_000_000,
        "B": 1_000_000_000
    }.get(suffix, 1)

    value = int(number * multiplier)

    if value < 1000:
        return None

    return value


def clean_player_name(text):
    text = re.sub(r"[^A-Za-z0-9_\-\[\]\. ]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_roster_from_ocr_text(text):
    """
    Reads OCR text line by line.
    Looks for a player name and a power value on the same line.
    """

    candidates = []
    warnings = []

    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()

        if not line:
            continue

        # Find possible power values.
        tokens = re.findall(
            r"\d[\d,]*(?:\.\d+)?\s*[KMB]?",
            line,
            flags=re.IGNORECASE
        )

        powers = []

        for token in tokens:
            power = parse_power_token(token)
            if power:
                powers.append((token, power))

        if not powers:
            continue

        # Usually the largest number on a player row is the power.
        original_token, power = max(powers, key=lambda x: x[1])

        name_part = line

        # Remove the selected power token.
        name_part = re.sub(
            re.escape(original_token),
            " ",
            name_part,
            count=1,
            flags=re.IGNORECASE
        )

        # Remove remaining numeric fragments.
        name_part = re.sub(
            r"\d[\d,]*(?:\.\d+)?\s*[KMB]?",
            " ",
            name_part,
            flags=re.IGNORECASE
        )

        name = clean_player_name(name_part)

        # Remove common UI words.
        name = re.sub(
            r"\b(power|might|player|rank|total|troops|march)\b",
            "",
            name,
            flags=re.IGNORECASE
        ).strip()

        if len(name) < 2:
            warnings.append(
                f"Line {line_no}: power {power:,} detected, but player name was unclear."
            )
            continue

        if name.lower() in {
            "power", "might", "player", "rank",
            "total", "troops", "march"
        }:
            continue

        candidates.append({
            "Name": name,
            "Power": power
        })

    return candidates, warnings


def run_swordland_ocr(uploaded_files):
    """
    OCR requires pytesseract and a Tesseract installation.
    Each image is enlarged and enhanced before OCR.
    """

    try:
        import pytesseract
    except ImportError:
        raise RuntimeError(
            "The OCR package is missing. Install pytesseract and Tesseract OCR."
        )

    all_text = []
    all_candidates = []
    all_warnings = []

    for file in uploaded_files:
        try:
            image = Image.open(file).convert("RGB")

            # Enlarge screenshots for better text recognition.
            width, height = image.size
            image = image.resize(
                (width * 2, height * 2),
                Image.Resampling.LANCZOS
            )

            gray = ImageOps.grayscale(image)
            gray = ImageEnhance.Contrast(gray).enhance(2.0)
            gray = ImageEnhance.Sharpness(gray).enhance(2.0)
            gray = gray.filter(ImageFilter.SHARPEN)

            # OCR with a layout mode suitable for rows of text.
            text = pytesseract.image_to_string(
                gray,
                config="--oem 3 --psm 6"
            )

            all_text.append(
                f"--- {file.name} ---\n{text}"
            )

            candidates, warnings = extract_roster_from_ocr_text(text)

            all_candidates.extend(candidates)
            all_warnings.extend(warnings)

        except Exception as exc:
            all_warnings.append(
                f"{file.name}: Could not process screenshot: {exc}"
            )

    return all_candidates, all_warnings, "\n\n".join(all_text)


def merge_duplicate_players(players):
    """
    Removes duplicate names across screenshots.
    Keeps the highest detected power for a repeated name.
    """

    merged = {}
    duplicates = []

    for player in players:
        key = player["Name"].strip().lower()

        if key in merged:
            duplicates.append(player["Name"])

            if player["Power"] > merged[key]["Power"]:
                merged[key] = player
        else:
            merged[key] = player

    result = list(merged.values())
    result.sort(key=lambda p: p["Power"], reverse=True)

    return result, duplicates


# =========================================================
# SWORDLAND TEAM PLANNER
# =========================================================
def make_swordland_plan(players):
    teams = [[], [], []]
    powers = [0, 0, 0]

    sorted_players = sorted(
        players,
        key=lambda p: p["Power"],
        reverse=True
    )

    # Greedy balancing: strongest player goes to weakest team.
    for player in sorted_players:
        target = min(
            range(3),
            key=lambda i: (powers[i], len(teams[i]))
        )

        teams[target].append(player)
        powers[target] += player["Power"]

    # Allocate the 8 opening buildings.
    opening = [
        b for b in BUILDINGS
        if b["phase"] == "Start"
    ]

    opening.sort(
        key=lambda b: (b["priority"], -b["first"])
    )

    team_buildings = {
        0: [],
        1: [],
        2: []
    }

    for idx, building in enumerate(opening):
        team_buildings[idx % 3].append(building)

    # Allocate the 3 buildings that unlock after 20 minutes.
    late = [
        b for b in BUILDINGS
        if b["phase"] == "20 min"
    ]

    late.sort(
        key=lambda b: (b["priority"], -b["first"])
    )

    for idx, building in enumerate(late):
        team_buildings[idx % 3].append(building)

    assignments = []

    for team_index in range(3):
        members = sorted(
            teams[team_index],
            key=lambda p: p["Power"],
            reverse=True
        )

        buildings = team_buildings[team_index]

        for building_index, building in enumerate(buildings):
            if not members:
                assignments.append({
                    "Building": building["name"],
                    "Unlock": building["phase"],
                    "Team": f"TEAM {team_index + 1}",
                    "Leader": "UNASSIGNED",
                    "Joiners": [],
                    "First Control": building["first"],
                    "Points/min": building["per_min"]
                })
                continue

            leader_index = building_index % len(members)
            leader = members[leader_index]

            joiners = [
                p["Name"]
                for j, p in enumerate(members)
                if j != leader_index
            ]

            assignments.append({
                "Building": building["name"],
                "Unlock": building["phase"],
                "Team": f"TEAM {team_index + 1}",
                "Leader": leader["Name"],
                "Joiners": joiners,
                "First Control": building["first"],
                "Points/min": building["per_min"]
            })

    return teams, powers, assignments


# =========================================================
# COMPLETE WAR ROOM PDF
# =========================================================
def create_full_war_room_pdf(
    bear_result,
    ratio_result,
    swordland_result,
    swordland_players
):
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer,
        Table, TableStyle, PageBreak
    )
    from reportlab.lib import colors
    from reportlab.lib.styles import (
        getSampleStyleSheet, ParagraphStyle
    )
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.units import mm

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=12 * mm,
        leftMargin=12 * mm,
        topMargin=13 * mm,
        bottomMargin=13 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "NCLTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=26,
        alignment=TA_CENTER,
        textColor=colors.black,
        spaceAfter=5
    )

    subtitle_style = ParagraphStyle(
        "NCLSub",
        parent=styles["Normal"],
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.grey,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "NCLHeading",
        parent=styles["Heading2"],
        fontSize=14,
        leading=18,
        textColor=colors.black,
        spaceBefore=10,
        spaceAfter=7
    )

    small_style = ParagraphStyle(
        "NCLSmall",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11
    )

    story = [
        Paragraph("NCL WAR ROOM", title_style),
        Paragraph(
            "COMPLETE ALLIANCE OPERATIONS REPORT • KINGDOM 2080",
            subtitle_style
        ),
        Paragraph(
            "Generated " + datetime.now().strftime("%d %b %Y, %H:%M"),
            subtitle_style
        )
    ]

    def add_table(data, widths=None, font_size=8):
        table = Table(
            data,
            colWidths=widths,
            repeatRows=1
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.black),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("FONTSIZE", (0, 0), (-1, -1), font_size),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]))

        story.append(table)
        story.append(Spacer(1, 8))

    # ---------------- BEAR TRAP ----------------
    story.append(Paragraph("1. BEAR TRAP FORMATION", heading_style))

    if bear_result:
        bear_data = [[
            "March", "Archers", "Cavalry",
            "Infantry", "Total", "Free"
        ]]

        for row in bear_result["rows"]:
            bear_data.append([
                str(row["March"]),
                f'{row["Archers"]:,}',
                f'{row["Cavalry"]:,}',
                f'{row["Infantry"]:,}',
                f'{row["Total"]:,}',
                f'{row["Free Capacity"]:,}'
            ])

        add_table(
            bear_data,
            [18*mm, 27*mm, 27*mm, 27*mm, 27*mm, 25*mm]
        )

        story.append(Paragraph(
            f'<b>Total deployed:</b> {bear_result["deployed"]:,}',
            small_style
        ))

        remaining = bear_result["remaining"]

        story.append(Paragraph(
            f'<b>Remaining troops:</b> '
            f'Archers {remaining["Archers"]:,} • '
            f'Cavalry {remaining["Cavalry"]:,} • '
            f'Infantry {remaining["Infantry"]:,}',
            small_style
        ))
    else:
        story.append(Paragraph(
            "Bear Trap formation has not been calculated yet.",
            small_style
        ))

    # ---------------- RATIO FORMATION ----------------
    story.append(Paragraph("2. RATIO FORMATION", heading_style))

    if ratio_result:
        ratio_data = [[
            "March", "Infantry", "Cavalry",
            "Archers", "Total", "Free"
        ]]

        for row in ratio_result["rows"]:
            ratio_data.append([
                str(row["March"]),
                f'{row["Infantry"]:,}',
                f'{row["Cavalry"]:,}',
                f'{row["Archers"]:,}',
                f'{row["Total"]:,}',
                f'{row["Free Capacity"]:,}'
            ])

        add_table(
            ratio_data,
            [18*mm, 27*mm, 27*mm, 27*mm, 27*mm, 25*mm]
        )

        remaining = ratio_result["remaining"]

        story.append(Paragraph(
            f'<b>Total deployed:</b> {ratio_result["deployed"]:,}',
            small_style
        ))

        story.append(Paragraph(
            f'<b>Remaining troops:</b> '
            f'Infantry {remaining["Infantry"]:,} • '
            f'Cavalry {remaining["Cavalry"]:,} • '
            f'Archers {remaining["Archers"]:,}',
            small_style
        ))

        story.append(Paragraph(
            f'<b>Total available:</b> {ratio_result["total_available"]:,} '
            f'• <b>Total march capacity:</b> {ratio_result["total_capacity"]:,}',
            small_style
        ))
    else:
        story.append(Paragraph(
            "Ratio Formation has not been calculated yet.",
            small_style
        ))

    # ---------------- SWORDLAND ----------------
    story.append(PageBreak())
    story.append(Paragraph("3. SWORDLAND STRATEGY", heading_style))

    story.append(Paragraph(
        "Opening phase: 2 Sanctums, 4 Abbeys, Stable and Bell Tower. "
        "Swordshrine, Mercenary and Reformation unlock after 20 minutes. "
        "Prioritise Swordshrine, then Sanctums, then Abbeys.",
        small_style
    ))

    story.append(Spacer(1, 7))

    value_data = [
        ["Building", "First control", "Points/min"],
        ["Swordshrine", "9,000", "1,800"],
        ["Sanctum", "6,000", "1,200"],
        ["Abbey", "3,000", "600"],
        ["Small buildings", "1,200", "240"]
    ]

    add_table(
        value_data,
        [55*mm, 45*mm, 45*mm]
    )

    if swordland_result:
        teams, powers, assignments = swordland_result

        story.append(Paragraph("Balanced teams", heading_style))

        for i, team in enumerate(teams):
            names = ", ".join(
                f'{p["Name"]} ({p["Power"]:,})'
                for p in team
            ) or "No players"

            story.append(Paragraph(
                f'<b>TEAM {i+1} — {powers[i]:,} total power</b><br/>'
                f'{names}',
                small_style
            ))

            story.append(Spacer(1, 5))

        story.append(Paragraph(
            "Building leaders and joiners",
            heading_style
        ))

        assignment_data = [[
            "Building", "Unlock", "Team",
            "Leader", "Joiners", "First", "/min"
        ]]

        for assignment in assignments:
            joiners = ", ".join(
                assignment["Joiners"]
            ) if assignment["Joiners"] else "—"

            assignment_data.append([
                assignment["Building"],
                assignment["Unlock"],
                assignment["Team"],
                assignment["Leader"],
                Paragraph(joiners, small_style),
                f'{assignment["First Control"]:,}',
                f'{assignment["Points/min"]:,}'
            ])

        add_table(
            assignment_data,
            [
                24*mm, 17*mm, 17*mm, 24*mm,
                48*mm, 17*mm, 15*mm
            ],
            font_size=7
        )

    else:
        story.append(Paragraph(
            "Swordland strategy has not been generated yet.",
            small_style
        ))

        if swordland_players:
            story.append(Paragraph(
                f'{len(swordland_players)} OCR-detected players are loaded, '
                'but the team strategy has not been generated.',
                small_style
            ))

    story.append(Spacer(1, 10))

    story.append(Paragraph(
        "<b>Important:</b> This report is a planning document. "
        "Confirm attendance, march availability and battlefield conditions "
        "before deployment. Avoid assigning one player to multiple "
        "simultaneous rallies.",
        small_style
    ))

    doc.build(story)
    buffer.seek(0)

    return buffer.getvalue()


# =========================================================
# WELCOME
# =========================================================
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
        '<div class="hero"><div class="section-title">THE BATTLEFIELD</div></div>',
        unsafe_allow_html=True
    )

    _, center, _ = st.columns([1, 1, 1])

    with center:
        if st.button("ENTER WAR ROOM", use_container_width=True):
            go("Home")


# =========================================================
# HOME
# =========================================================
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
        ("BEAR TRAP", "Troop Deployment Centre", "OPEN BEAR TRAP", "Bear Trap"),
        ("RATIO-BASED TROOP FORMATION", "Custom Troop Ratio Calculator", "OPEN RATIO FORMATION", "Ratio Formation"),
        ("SWORDLAND", "Screenshot-based three-team battle planner", "OPEN SWORDLAND", "Swordland"),
        ("EVENT CALENDAR", "Kingdom 2080 event schedule", "OPEN EVENT CALENDAR", "Event Calendar")
    ]

    for title, desc, button, page in cards:
        st.markdown(
            f'<div class="hero"><div class="section-title">{title}</div>'
            f'<p style="color:#666;">{desc}</p></div>',
            unsafe_allow_html=True
        )

        if st.button(
            button,
            use_container_width=True,
            key="home_" + page
        ):
            go(page)

    # ONE COMPLETE PDF DOWNLOAD BUTTON ON HOME PAGE
    st.divider()
    st.markdown("## COMPLETE WAR ROOM REPORT")
    st.caption(
        "One PDF containing Bear Trap, Ratio Formation and Swordland results."
    )

    try:
        complete_pdf = create_full_war_room_pdf(
            st.session_state.bear_result,
            st.session_state.ratio_result,
            st.session_state.swordland_result,
            st.session_state.swordland_players
        )

        st.download_button(
            "DOWNLOAD COMPLETE WAR ROOM PDF",
            data=complete_pdf,
            file_name="NCL_Complete_War_Room_Report.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    except Exception as exc:
        st.error(f"Could not create complete PDF: {exc}")


# =========================================================
# BEAR TRAP
# =========================================================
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
    y.metric("TOTAL MARCH CAPACITY", f"{marches * capacity:,}")

    if st.button("CALCULATE MARCHES", use_container_width=True):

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


# =========================================================
# RATIO FORMATION
# =========================================================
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
            st.error("Please enter at least one positive ratio.")

        elif total_troops <= 0:
            st.session_state.ratio_result = None
            st.error("Please enter your available troops.")

        else:
            st.session_state.ratio_result = calculate_ratio_marches(
                int(infantry),
                int(cavalry),
                int(archers),
                int(capacity),
                int(marches),
                int(infantry_ratio),
                int(cavalry_ratio),
                int(archer_ratio)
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

            c1.metric("🛡️ INFANTRY", f"{row['Infantry']:,}")
            c2.metric("🐎 CAVALRY", f"{row['Cavalry']:,}")
            c3.metric("🏹 ARCHERS", f"{row['Archers']:,}")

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


# =========================================================
# EVENT CALENDAR
# =========================================================
elif st.session_state.page == "Event Calendar":

    if st.button("← MAIN MENU"):
        go("Home")

    st.markdown("""
    <style>
    .ks-calendar {background:#17191e;color:#f4f4f5;border:1px solid #33363d;border-radius:18px;padding:16px 14px;margin:8px 0 18px 0;}
    .ks-calendar * {box-sizing:border-box;}
    .ks-topline {display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:14px;}
    .ks-brand {font-size:22px;font-weight:900;letter-spacing:-.5px;color:#fff;}
    .ks-brand span {color:#45a7ff;}
    .ks-meta {font-size:11px;letter-spacing:1.5px;color:#a9adb5;font-weight:800;}
    .ks-week {display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:5px;background:#22252b;border-radius:13px;padding:6px;margin-bottom:14px;}
    .ks-day {text-align:center;padding:8px 2px;border-radius:9px;color:#b9bbc1;font-size:11px;font-weight:800;}
    .ks-day b {display:block;font-size:18px;color:#f4f4f5;margin-top:4px;}
    .ks-day.today {background:#2b83d5;color:#d9efff;}
    .ks-day.today b {color:#fff;}
    .ks-group {display:flex;align-items:center;justify-content:space-between;padding:12px 2px 9px;border-bottom:1px solid #34363b;margin-top:8px;font-size:17px;font-weight:900;color:#f6f6f7;}
    .ks-group small {font-size:11px;color:#aeb2b9;background:#25282e;padding:4px 8px;border-radius:8px;}
    .ks-event {padding:13px 0 14px;border-bottom:1px solid #303238;}
    .ks-event-head {display:flex;align-items:center;gap:9px;font-size:16px;font-weight:800;color:#f5f5f5;margin-bottom:8px;}
    .ks-event-icon {font-size:21px;width:27px;text-align:center;}
    .ks-status {margin-left:auto;font-size:10px;letter-spacing:.7px;color:#c7c9ce;background:#30333a;border:1px solid #444750;padding:3px 6px;border-radius:6px;white-space:nowrap;}
    .ks-timing {font-size:12px;color:#b4b7bf;margin-bottom:9px;}
    .ks-timing strong {color:#75ce83;font-weight:800;}
    .ks-bar-track {height:39px;background:#24272d;border:1px solid #393c43;border-radius:9px;padding:3px;overflow:hidden;}
    .ks-bar {height:100%;display:flex;align-items:center;justify-content:center;border-radius:7px;color:#202126;font-weight:900;font-size:13px;text-shadow:0 1px 0 rgba(255,255,255,.35);white-space:nowrap;overflow:hidden;padding:0 8px;}
    .ks-note {font-size:11px;color:#aeb2ba;line-height:1.5;margin-top:12px;}
    @media(max-width:520px){.ks-calendar{padding:12px 9px}.ks-event-head{font-size:14px}.ks-bar{font-size:11px}.ks-day{font-size:10px}.ks-day b{font-size:16px}}
    </style>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="calligraphy">Event Calendar</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">KINGDOM 2080 • KINGSHOT EVENT TIMELINE</div>',
        unsafe_allow_html=True
    )

    event_groups = {
        "Battle Events": [
            ("⚔️", "Kingdom of Power (KvK)", "#f2c83e", 100),
            ("🏰", "Castle Battle", "#f2c83e", 88),
            ("🛡️", "Stronghold Battle", "#f2c83e", 76),
            ("🏛️", "Sanctuary Battle", "#f2c83e", 68),
            ("⚔️", "Swordland Showdown", "#f2c83e", 92),
        ],
        "Alliance Events": [
            ("🐻", "Bear Hunt / Bear Trap", "#65c978", 82),
            ("🏆", "Alliance Brawl", "#65c978", 94),
            ("🤝", "Alliance Championship", "#65c978", 90),
            ("📜", "Alliance Mobilization", "#65c978", 78),
            ("⚔️", "Viking Vengeance", "#65c978", 84),
        ],
        "Growth & Special Events": [
            ("👑", "Strongest Governor", "#579bea", 92),
            ("🎡", "Hero Roulette / Lucky Wheel", "#579bea", 75),
            ("🛡️", "Armament Competition", "#579bea", 82),
            ("🌟", "Hall of Heroes", "#579bea", 68),
            ("🚩", "Hero Rally", "#579bea", 80),
            ("✊", "Officer Project", "#579bea", 70),
            ("🔮", "Mystic Divination", "#579bea", 72),
        ]
    }

    category = st.selectbox(
        "FILTER EVENTS",
        [
            "All Events",
            "Battle Events",
            "Alliance Events",
            "Growth & Special Events"
        ],
        key="event_calendar_category"
    )

    today = datetime.utcnow().date()
    monday = today.fromordinal(
        today.toordinal() - today.weekday()
    )

    day_labels = [
        "MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"
    ]

    week_html = '<div class="ks-week">'

    for i, label in enumerate(day_labels):
        d = monday.fromordinal(monday.toordinal() + i)
        cls = "ks-day today" if d == today else "ks-day"

        week_html += (
            f'<div class="{cls}">{label}<b>{d.day}</b></div>'
        )

    week_html += '</div>'

    st.markdown(
        '<div class="ks-calendar">'
        '<div class="ks-topline">'
        '<div class="ks-brand">NCL <span>WAR ROOM</span></div>'
        '<div class="ks-meta">KINGDOM 2080 • EVENT TIMELINE</div>'
        '</div>' + week_html,
        unsafe_allow_html=True
    )

    groups_to_show = (
        event_groups.items()
        if category == "All Events"
        else [(category, event_groups[category])]
    )

    for group_name, events in groups_to_show:

        st.markdown(
            f'<div class="ks-group">{group_name}'
            f'<small>{len(events)} EVENTS</small></div>',
            unsafe_allow_html=True
        )

        for icon, event_name, color, width in events:

            st.markdown(
                f'<div class="ks-event">'
                f'<div class="ks-event-head">'
                f'<span class="ks-event-icon">{icon}</span>'
                f'{event_name}'
                f'<span class="ks-status">SCHEDULE PENDING</span>'
                f'</div>'
                f'<div class="ks-timing">'
                f'Dates and countdown will appear when the '
                f'<strong>Kingdom 2080 schedule</strong> is connected.'
                f'</div>'
                f'<div class="ks-bar-track">'
                f'<div class="ks-bar" style="width:{width}%;background:{color};">'
                f'{event_name}</div></div></div>',
                unsafe_allow_html=True
            )

    st.markdown(
        '<div class="ks-note">Colour key: gold = battle events • '
        'green = alliance events • blue = growth and special events. '
        'Event bars are visual styling only; they do not represent '
        'confirmed event dates or durations yet.</div></div>',
        unsafe_allow_html=True
    )

    st.caption(
        "NCL WAR ROOM • KINGDOM 2080 • "
        "Confirm event dates in-game until schedule data is connected."
    )


# =========================================================
# SWORDLAND
# =========================================================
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
            "Points/min": f'{b["per_min"]:,}'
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
    st.markdown("## 1. UPLOAD SWORDLAND POWER SCREENSHOTS")

    st.write(
        "Upload the screenshots showing your players' names and power. "
        "The app will read the screenshots, combine the detected players, "
        "remove duplicate names and prepare the roster automatically."
    )

    uploads = st.file_uploader(
        "UPLOAD PLAYER POWER SCREENSHOTS",
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=True,
        key="swordland_uploads"
    )

    if uploads:

        st.success(
            f"{len(uploads)} screenshot(s) uploaded."
        )

        with st.expander("VIEW UPLOADED SCREENSHOTS"):

            for file in uploads:
                st.image(
                    file,
                    caption=file.name,
                    use_container_width=True
                )

        if st.button(
            "READ SCREENSHOTS & DETECT PLAYERS",
            use_container_width=True
        ):

            with st.spinner(
                "Reading player names and power from screenshots..."
            ):

                try:
                    candidates, warnings, raw_text = run_swordland_ocr(
                        uploads
                    )

                    merged, duplicates = merge_duplicate_players(
                        candidates
                    )

                    st.session_state.swordland_ocr_candidates = merged
                    st.session_state.swordland_ocr_warnings = warnings
                    st.session_state.swordland_ocr_text = raw_text
                    st.session_state.swordland_duplicates = duplicates

                    st.session_state.swordland_players = []
                    st.session_state.swordland_result = None

                    st.rerun()

                except Exception as exc:
                    st.error(str(exc))

    # ---------------- OCR RESULTS ----------------
    candidates = st.session_state.swordland_ocr_candidates

    if candidates:

        st.divider()
        st.markdown("## 2. DETECTED PLAYER ROSTER")

        st.success(
            f"{len(candidates)} unique players detected from screenshots."
        )

        duplicates = st.session_state.get(
            "swordland_duplicates", []
        )

        if duplicates:
            st.info(
                "Duplicate names found across screenshots and merged: "
                + ", ".join(sorted(set(duplicates)))
            )

        st.dataframe(
            pd.DataFrame(candidates).sort_values(
                "Power",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

        warnings = st.session_state.swordland_ocr_warnings

        if warnings:
            with st.expander("OCR WARNINGS — CHECK UNCLEAR READINGS"):
                for warning in warnings:
                    st.warning(warning)

        with st.expander("VIEW RAW OCR TEXT"):
            st.text(st.session_state.swordland_ocr_text)

        if len(candidates) >= 3:

            if st.button(
                "USE DETECTED PLAYERS & GENERATE STRATEGY",
                use_container_width=True
            ):

                st.session_state.swordland_players = candidates

                st.session_state.swordland_result = (
                    make_swordland_plan(candidates)
                )

                st.rerun()

        else:
            st.warning(
                "At least 3 players must be detected to create "
                "three balanced teams. Upload clearer screenshots."
            )

    elif uploads is None:
        st.info(
            "Upload your Swordland power screenshots to begin."
        )

    # ---------------- LOADED PLAYERS ----------------
    players = st.session_state.swordland_players

    if players:

        st.divider()
        st.markdown("## LOADED ROSTER")

        st.metric("PLAYERS", len(players))

        st.dataframe(
            pd.DataFrame(players).sort_values(
                "Power",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

        if st.button(
            "CLEAR ROSTER & START AGAIN",
            key="clear_sword_roster"
        ):

            st.session_state.swordland_players = []
            st.session_state.swordland_result = None
            st.session_state.swordland_ocr_candidates = []
            st.session_state.swordland_ocr_warnings = []
            st.session_state.swordland_ocr_text = ""

            st.rerun()

        # ---------------- STRATEGY ----------------
        result = st.session_state.swordland_result

        if result:

            teams, powers, assignments = result

            st.divider()
            st.markdown("## 3. TEAM POWER BALANCE")

            cols = st.columns(3)

            for i, col in enumerate(cols):

                col.metric(
                    f"TEAM {i+1}",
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
                f"Power difference between strongest and weakest team: "
                f"{spread:,}"
            )

            st.divider()
            st.markdown("## 4. BUILDING LEADERS & JOINERS")

            for assignment in sorted(
                assignments,
                key=lambda a: next(
                    b["priority"]
                    for b in BUILDINGS
                    if b["name"] == a["Building"]
                )
            ):

                with st.expander(
                    f'{assignment["Building"]} • '
                    f'{assignment["Team"]} • '
                    f'{assignment["Unlock"]}',
                    expanded=True
                ):

                    c1, c2 = st.columns(2)

                    c1.metric(
                        "LEADER",
                        assignment["Leader"]
                    )

                    c2.metric(
                        "JOINERS",
                        len(assignment["Joiners"])
                    )

                    st.write(
                        ", ".join(assignment["Joiners"])
                        if assignment["Joiners"]
                        else "No joiners assigned"
                    )

                    st.caption(
                        f'First control: {assignment["First Control"]:,} '
                        f'• Holding: {assignment["Points/min"]:,} points/min'
                    )

            st.success(
                "SWORDLAND STRATEGY GENERATED"
            )

            st.caption(
                "Review attendance and avoid assigning one player "
                "to multiple simultaneous rallies. "
                "Team/building assignments are a planning draft."
            )

    st.divider()
    st.caption("NCL WAR ROOM • ALLIANCE OPERATIONS")
