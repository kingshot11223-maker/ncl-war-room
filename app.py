import streamlit as st
import pandas as pd
import sqlite3
import re
import os
import json
import base64
import hashlib
from datetime import datetime, date, time, timedelta, timezone
from pathlib import Path
import streamlit.components.v1 as components

# ============================================================
# NCL WAR ROOM | Streamlit application
# ============================================================
st.set_page_config(
    page_title="NCL WAR ROOM",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

DB_PATH = Path(os.getenv("NCL_DB_PATH", "ncl_war_room.db"))
UTC = timezone.utc

# ---------------------------- DESIGN -------------------------
st.markdown("""
<style>
:root { color-scheme: dark; }
.stApp { background: #0b0d12; color: #edf0f5; }
[data-testid="stHeader"] { background: rgba(11,13,18,.95); }
.block-container { max-width: 1180px; padding-top: 2rem; padding-bottom: 3rem; }
h1,h2,h3 { color: #f4f0e6 !important; letter-spacing: .2px; }
p, label, span { color: #d7dbe3; }
.ncl-kicker { color:#c9a45c; font-size:.78rem; letter-spacing:3px; font-weight:800; }
.ncl-hero { padding: 2.2rem; border:1px solid #3c3425; border-radius:22px;
 background:linear-gradient(135deg,#171a22 0%,#101218 65%,#211b11 100%); }
.ncl-hero h1 { font-size: clamp(2.2rem,6vw,4.1rem); margin:.4rem 0; }
.ncl-sub { color:#aeb5c2; font-size:1.05rem; }
.ncl-card { background:#141821; border:1px solid #2b303b; padding:1.1rem;
 border-radius:16px; min-height:112px; }
.ncl-card-title { color:#e6c477; font-weight:800; font-size:1.05rem; }
.ncl-muted { color:#9da6b5; font-size:.9rem; }
div.stButton > button { border-radius:11px; border:1px solid #806b3e;
 background:#c6a45d; color:#111318; font-weight:800; min-height:2.7rem; }
div.stButton > button:hover { background:#e0bf78; color:#111318; border-color:#e0bf78; }
div[data-testid="stMetric"] { background:#141821; border:1px solid #2b303b;
 padding:12px; border-radius:13px; }
hr { border-color:#2b303b; }
section[data-testid="stSidebar"] { background:#10131a; }
</style>
""", unsafe_allow_html=True)

# ---------------------------- DATABASE -----------------------
def db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player TEXT NOT NULL, power REAL DEFAULT 0, event TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(player,event)
        );
        CREATE TABLE IF NOT EXISTS calendar_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, start_utc TEXT NOT NULL,
            end_utc TEXT, kingdom TEXT DEFAULT 'All',
            description TEXT DEFAULT '', source TEXT DEFAULT 'Manual'
        );
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player TEXT NOT NULL UNIQUE, power REAL DEFAULT 0,
            role TEXT DEFAULT 'Member', notes TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, body TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS officer_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, body TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """)
init_db()

# ---------------------------- HELPERS ------------------------
def now_utc():
    return datetime.now(UTC)

def parse_power(value):
    s = str(value).strip().upper().replace(",", "").replace(" ", "")
    m = re.fullmatch(r"([0-9]*\.?[0-9]+)([KMB]?)", s)
    if not m:
        raise ValueError("Power must be a number, optionally with K, M or B.")
    n = float(m.group(1))
    mult = {"": 1, "K": 1_000, "M": 1_000_000, "B": 1_000_000_000}[m.group(2)]
    return n * mult

def fmt_power(n):
    n = float(n or 0)
    if n >= 1_000_000_000: return f"{n/1_000_000_000:.2f}B"
    if n >= 1_000_000: return f"{n/1_000_000:.2f}M"
    if n >= 1_000: return f"{n/1_000:.1f}K"
    return f"{n:,.0f}"

def go(page):
    st.session_state.page = page
    st.rerun()

def header(title, subtitle=""):
    st.markdown(f'<div class="ncl-kicker">NCL ALLIANCE • COMMAND CENTRE</div>', unsafe_allow_html=True)
    st.title(title)
    if subtitle: st.caption(subtitle)

def back_button():
    if st.button("← Main Menu", key=f"back_{st.session_state.get('page','')}"):
        go("Main Menu")

def require_officer():
    if not st.session_state.get("officer_ok", False):
        st.warning("Officer access is locked. Enter the officer password to continue.")
        pw = st.text_input("Officer password", type="password", key="officer_pw")
        if st.button("Unlock Officer Dashboard"):
            expected = st.secrets.get("OFFICER_PASSWORD", os.getenv("OFFICER_PASSWORD", "CHANGE-ME"))
            if pw and pw == expected:
                st.session_state.officer_ok = True
                st.rerun()
            else:
                st.error("Incorrect password.")
        st.caption("Set OFFICER_PASSWORD in Streamlit Secrets before deployment. The default CHANGE-ME is only a placeholder.")
        return False
    return True

def get_openai_settings():
    key = os.getenv("OPENAI_API_KEY", "")
    model = os.getenv("HUMAN_MODEL", "gpt-4.1-mini")
    vision_model = os.getenv("HUMAN_VISION_MODEL", "gpt-4.1-mini")
    try:
        key = st.secrets.get("OPENAI_API_KEY", key)
        model = st.secrets.get("HUMAN_MODEL", model)
        vision_model = st.secrets.get("HUMAN_VISION_MODEL", vision_model)
    except Exception:
        pass
    return key, model, vision_model

def human_client():
    key, model, vision_model = get_openai_settings()
    if not key:
        return None, model, vision_model
    from openai import OpenAI
    return OpenAI(api_key=key), model, vision_model

def human_voice_control(message, element_id):
    safe_message = json.dumps(str(message))
    components.html(f"""
    <div style="display:flex;gap:8px;align-items:center;font-family:Arial;color:#eee">
      <button id="{element_id}" style="background:#c6a45d;color:#111;border:0;border-radius:10px;padding:9px 14px;font-weight:700">🔊 Hear HUMAN</button>
      <button id="{element_id}_stop" style="background:#30343d;color:#fff;border:0;border-radius:10px;padding:9px 14px">Stop</button>
      <span id="{element_id}_status" style="font-size:12px;color:#c8cbd2"></span>
    </div>
    <script>
      const speechText = {safe_message};
      const speakBtn = document.getElementById('{element_id}');
      const stopBtn = document.getElementById('{element_id}_stop');
      speakBtn.addEventListener('click', () => {{
        if (!('speechSynthesis' in window)) {{ document.getElementById('{element_id}_status').textContent='Voice is not supported in this browser'; return; }}
        window.speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(speechText);
        u.lang='en-IN'; u.rate=0.92; u.pitch=1.12;
        window.speechSynthesis.speak(u);
      }});
      stopBtn.addEventListener('click', () => window.speechSynthesis.cancel());
    </script>
    """, height=48)

HUMAN_SYSTEM = """You are HUMAN, the warm, cute, cheerful but highly capable AI teammate inside NCL WAR ROOM, a Kingshot alliance command centre. Speak naturally and kindly, with a little playful warmth and occasional tasteful emojis (not too many). Never be childish, patronising, or overly verbose. Help every player with KvK, Swordland, Bear Hunt, sign-ups, event calendar, alliance management, and general Kingshot questions. Explain calculations step by step when asked. All alliance battle times must be UTC and include seconds when timing matters. Use only facts supplied in the conversation or verified reference material; do not invent current event schedules, game mechanics, or player stats. If something depends on current Kingshot mechanics, clearly say you need a source or ask the player to share the details. Never expose API keys, secrets, or private officer notes. For actions requiring officer authority, explain that an officer must approve them. Be supportive and concise. If the player gives their name, greet them by name."""

def ask_human(question, page_context="General NCL WAR ROOM", history=None):
    client, model, _ = human_client()
    if client is None:
        return "I'm here! 💛 My AI brain needs the OpenAI API key to be connected first. An officer can add OPENAI_API_KEY in Streamlit Cloud → Manage app → Settings → Secrets."
    player_name = st.session_state.get("last_registered_player", "")
    messages = (history or [])[-8:] + [{"role":"user", "content":f"Current website section: {page_context}. Player name: {player_name or 'not provided'}. Help with this section and explain relevant controls/calculations. Player's question: {question}"}]
    try:
        response = client.responses.create(model=model, instructions=HUMAN_SYSTEM, input=messages, max_output_tokens=650)
        return response.output_text.strip() or "Oops, I couldn't form a reply just now. Try asking me again? 💛"
    except Exception as exc:
        return "Oopsie, I could not reach my AI brain just now. 💛 Please ask an officer to check the OpenAI API key, API billing, and HUMAN_MODEL setting in Streamlit Secrets. The recommended model is gpt-4.1-mini."

# ---------------------------- NAVIGATION ---------------------
if "page" not in st.session_state:
    st.session_state.page = "Welcome"
if "officer_ok" not in st.session_state:
    st.session_state.officer_ok = False

PAGES = [
    ("KvK Command Centre", "Rally timing and battle plans"),
    ("Swordland", "Automatically balance three teams"),
    ("Player Sign-Up", "Register for alliance events"),
    ("Bear Hunt", "Build troop marches"),
    ("Alliance Management", "Member records and announcements"),
    ("Officer Dashboard", "Restricted officer tools"),
    ("Event Centre", "Built-in Kingshot event calendar"),
    ("HUMAN AI Assistant", "Your friendly NCL teammate"),
]

# Sidebar quick navigation
with st.sidebar:
    st.markdown("## ⚔️ NCL WAR ROOM")
    st.caption("Alliance Command Centre")
    if st.button("Welcome", use_container_width=True): go("Welcome")
    if st.button("Main Menu", use_container_width=True): go("Main Menu")
    st.divider()
    for p, _ in PAGES:
        if st.button(p, key=f"side_{p}", use_container_width=True):
            go(p)
    st.divider()
    st.caption("All battle times are UTC.")

# ---------------------------- WELCOME ------------------------
if st.session_state.page == "Welcome":
    hero_path = Path(__file__).parent / "assets" / "ncl_welcome_banner.png"
    if hero_path.exists():
        hero_b64 = base64.b64encode(hero_path.read_bytes()).decode("ascii")
        st.markdown(f"""
        <div style="position:relative;overflow:hidden;border:1px solid #65502c;border-radius:22px;min-height:390px;background:#10131a">
          <img src="data:image/png;base64,{hero_b64}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.78" />
          <div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(7,10,16,.94) 0%,rgba(7,10,16,.66) 48%,rgba(7,10,16,.12) 100%)"></div>
          <div style="position:relative;padding:clamp(28px,6vw,64px);max-width:780px">
            <div style="color:#e4c477;font-size:.78rem;letter-spacing:3px;font-weight:800">EXCLUSIVE ALLIANCE COMMAND CENTRE</div>
            <h1 style="font-size:clamp(2.4rem,7vw,4.7rem);line-height:1.02;margin:.65rem 0;color:#fff">⚔️ NCL<br>WAR ROOM</h1>
            <div style="font-size:1.15rem;color:#f0dfb7;font-weight:600">One platform. Every event. One alliance.</div>
            <p style="color:#e0e3e9;margin-top:1.2rem;max-width:560px">Coordinate KvK rallies, organise Swordland teams, prepare Bear Hunt marches, register for events and manage alliance operations in one place.</p>
            <div style="display:inline-block;margin-top:8px;padding:8px 13px;border:1px solid rgba(226,193,122,.6);border-radius:30px;color:#f3d99e;font-size:.8rem;letter-spacing:1px">NCL ALLIANCE • BATTLE READY</div>
          </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown('<div class="ncl-hero"><div class="ncl-kicker">EXCLUSIVE ALLIANCE COMMAND CENTRE</div><h1>⚔️ NCL WAR ROOM</h1><div class="ncl-sub">One platform. Every event. One alliance.</div></div>', unsafe_allow_html=True)
    st.write("")
    if st.button("ENTER WAR ROOM  →", type="primary", use_container_width=True):
        go("Main Menu")
    st.caption("Alliance Command Centre • All battle timings in UTC")
    st.info("👋 Hi! I’m HUMAN, your NCL assistant. Welcome to the WAR ROOM!")
    welcome_text = json.dumps("Hiii! Welcome to NCL WAR ROOM! 💛 I'm HUMAN, your friendly alliance teammate. What can I help you with today?")
    components.html(f"""
    <div style="font-family:Arial;color:#eee">
      <button id="humanWelcomeSpeak" style="background:#c6a45d;color:#111;border:0;border-radius:9px;padding:10px 15px;font-weight:bold">🔊 Hear HUMAN welcome</button>
    </div>
    <script>
      const welcome = {welcome_text};
      document.getElementById('humanWelcomeSpeak').addEventListener('click', () => {{
        if (!('speechSynthesis' in window)) {{ alert('Voice playback is not supported in this browser.'); return; }}
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(welcome);
        utterance.lang = 'en-IN'; utterance.rate = 0.95;
        window.speechSynthesis.speak(utterance);
      }});
    </script>
    """, height=55)
    if st.session_state.get("last_registered_player"):
        st.success(f"Hi {st.session_state.last_registered_player}! Welcome back to NCL WAR ROOM.")

# ---------------------------- MAIN MENU ----------------------
elif st.session_state.page == "Main Menu":
    header("Main Menu", "Select a command centre module.")
    if st.session_state.get("last_registered_player"):
        st.success(f"👋 Hi {st.session_state.last_registered_player}! Welcome to NCL WAR ROOM.")
    st.caption("HUMAN says: Hi! Welcome, alliance member. I’m here if you need help.")
    for start in range(0, len(PAGES), 2):
        cols = st.columns(2)
        for j, (name, desc) in enumerate(PAGES[start:start+2]):
            with cols[j]:
                st.markdown(f'<div class="ncl-card"><div class="ncl-card-title">{name}</div><div class="ncl-muted">{desc}</div></div>', unsafe_allow_html=True)
                if st.button(f"Open {name} →", key=f"open_{name}", use_container_width=True):
                    go(name)

# ---------------------------- PLAYER SIGN-UP -----------------
elif st.session_state.page == "Player Sign-Up":
    header("Player Sign-Up", "Register yourself for upcoming alliance events.")
    with st.form("registration_form"):
        player = st.text_input("Player name")
        power_text = st.text_input("Player power (example: 85M)")
        event = st.selectbox("Event", ["Swordland", "Bear Hunt", "KvK"])
        submitted = st.form_submit_button("Register")
    if submitted:
        try:
            if not player.strip(): raise ValueError("Enter your player name.")
            power = parse_power(power_text) if power_text.strip() else 0
            with db() as c:
                c.execute("INSERT INTO registrations(player,power,event,created_at) VALUES(?,?,?,?)",
                          (player.strip(), power, event, now_utc().isoformat()))
                c.execute("INSERT OR IGNORE INTO members(player,power) VALUES(?,?)", (player.strip(), power))
                c.execute("UPDATE members SET power=? WHERE player=?", (power, player.strip()))
            st.session_state.last_registered_player = player.strip()
            st.success(f"👋 Hi {player.strip()}! Welcome to NCL WAR ROOM. Your registration for {event} has been received.")
        except sqlite3.IntegrityError:
            st.error("This player is already registered for this event.")
        except Exception as e:
            st.error(str(e))
    st.subheader("Withdraw registration")
    with st.form("withdraw_form"):
        withdraw_name = st.text_input("Player name", key="withdraw_name")
        withdraw_event = st.selectbox("Event to withdraw from", ["Swordland", "Bear Hunt", "KvK"], key="withdraw_event")
        withdraw = st.form_submit_button("Withdraw")
    if withdraw:
        with db() as c:
            cur = c.execute("DELETE FROM registrations WHERE lower(player)=lower(?) AND event=?",
                            (withdraw_name.strip(), withdraw_event))
        st.success("Registration withdrawn." if cur.rowcount else "No matching registration found.")
    st.subheader("Current registrations")
    with db() as c:
        regs = pd.read_sql_query("SELECT player AS Player, power AS Power, event AS Event, created_at AS 'Registered (UTC)' FROM registrations ORDER BY event, player", c)
    if regs.empty: st.info("No registrations yet.")
    else:
        regs["Power"] = regs["Power"].apply(fmt_power)
        st.dataframe(regs, use_container_width=True, hide_index=True)
    back_button()

# ---------------------------- SWORDLAND ----------------------
elif st.session_state.page == "Swordland":
    header("Swordland Team Builder", "Upload screenshots • HUMAN reads both power values • automatic three-team balance")
    st.markdown("Upload one or more Swordland roster screenshots. HUMAN reads player name, individual power, squad power and the selected Join / Substitute status. Teams are generated automatically after reading.")
    uploads = st.file_uploader(
        "Upload Swordland roster screenshot(s)",
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=True,
        key="sword_uploads_auto_v5",
    )
    if "sword_roster_rows_v5" not in st.session_state:
        st.session_state.sword_roster_rows_v5 = []
    if "sword_upload_signature_v5" not in st.session_state:
        st.session_state.sword_upload_signature_v5 = ""

    def _power_num(value):
        try:
            return max(0, int(parse_power(value)))
        except Exception:
            return 0

    def _team_objective(teams, target_individual, target_squad, target_count):
        # Both power totals matter equally after normalization; player count is a smaller tie-breaker.
        score = 0.0
        for team in teams:
            ti = sum(x["Individual Power"] for x in team)
            ts = sum(x["Squad Power"] for x in team)
            n = len(team)
            score += ((ti - target_individual) / max(target_individual, 1)) ** 2
            score += ((ts - target_squad) / max(target_squad, 1)) ** 2
            score += 0.12 * ((n - target_count) / max(target_count, 1)) ** 2
        return score

    def _balance_both_power(join_rows):
        players = join_rows.to_dict("records")
        if not players:
            return [[], [], []]
        total_i = sum(int(x["Individual Power"]) for x in players)
        total_s = sum(int(x["Squad Power"]) for x in players)
        target_i, target_s, target_n = total_i / 3, total_s / 3, len(players) / 3
        # Start with the strongest combined profiles, then choose the team that best reduces
        # the two normalized power gaps and player-count gap.
        players.sort(key=lambda x: (
            int(x["Individual Power"]) / max(total_i, 1) + int(x["Squad Power"]) / max(total_s, 1)
        ), reverse=True)
        teams = [[], [], []]
        for player in players:
            choices = []
            for idx in range(3):
                trial = [list(t) for t in teams]
                trial[idx].append(player)
                choices.append((_team_objective(trial, target_i, target_s, target_n), len(teams[idx]), idx))
            teams[min(choices)[2]].append(player)
        # Improve the initial allocation with pair-swaps between teams.
        improved = True
        passes = 0
        while improved and passes < 8:
            improved = False
            passes += 1
            base = _team_objective(teams, target_i, target_s, target_n)
            best = (base, None)
            for a in range(3):
                for b in range(a + 1, 3):
                    for ia in range(len(teams[a])):
                        for ib in range(len(teams[b])):
                            trial = [list(t) for t in teams]
                            trial[a][ia], trial[b][ib] = trial[b][ib], trial[a][ia]
                            score = _team_objective(trial, target_i, target_s, target_n)
                            if score + 1e-12 < best[0]:
                                best = (score, (a, b, ia, ib))
            if best[1] is not None:
                a, b, ia, ib = best[1]
                teams[a][ia], teams[b][ib] = teams[b][ib], teams[a][ia]
                improved = True
        return teams

    # Run image reading once for each newly selected set of screenshots, not on every rerun.
    if uploads:
        signature = hashlib.sha256(b"".join(u.getvalue() for u in uploads)).hexdigest()
        if signature != st.session_state.sword_upload_signature_v5:
            client, _, vision_model = human_client()
            if client is None:
                st.error("HUMAN needs the OpenAI connection to read screenshots. Add OPENAI_API_KEY in Streamlit Secrets and ensure the openai package is installed.")
            else:
                extracted = []
                try:
                    progress = st.progress(0, text="HUMAN is reading your Swordland screenshots...")
                    for image_index, up in enumerate(uploads):
                        raw_image = up.getvalue()
                        mime = up.type or "image/png"
                        b64 = base64.b64encode(raw_image).decode("ascii")
                        prompt = (
                            "Read this Kingshot Swordland roster screenshot carefully. Each player is one row. "
                            "Extract the exact player name, INDIVIDUAL POWER and SQUAD POWER as separate numeric values, "
                            "and registration status. The individual power is the player's own account/player power; "
                            "the squad power is the troop/squad power shown for Swordland. Do not confuse them. "
                            "Status is Join only when the green Join tick is selected, Substitute only when the yellow "
                            "Substitute tick is selected, otherwise Unknown. Convert K/M/B suffixes to full numbers. "
                            "Never invent unreadable values; use 0 and explain in note. Return only JSON with this schema: "
                            "{\"players\":[{\"name\":\"...\",\"individual_power\":123,\"squad_power\":456,"
                            "\"status\":\"Join|Substitute|Unknown\",\"confidence\":0.0,\"note\":\"...\"}]}"
                        )
                        response = client.responses.create(
                            model=vision_model,
                            input=[{"role": "user", "content": [
                                {"type": "input_text", "text": prompt},
                                {"type": "input_image", "image_url": f"data:{mime};base64,{b64}"},
                            ]}],
                            max_output_tokens=3500,
                        )
                        output_text = response.output_text.strip()
                        output_text = re.sub(r"^```(?:json)?\s*|\s*```$", "", output_text, flags=re.I | re.M).strip()
                        match = re.search(r"\{.*\}", output_text, flags=re.S)
                        parsed = json.loads(match.group(0) if match else output_text)
                        extracted.extend(parsed.get("players", []))
                        progress.progress((image_index + 1) / len(uploads), text=f"Read screenshot {image_index + 1} of {len(uploads)}")
                    # Merge duplicate names. Keep the row with the most complete/high-confidence data.
                    merged = {}
                    for item in extracted:
                        name = str(item.get("name", "")).strip()
                        if not name:
                            continue
                        row = {
                            "Player": name,
                            "Individual Power": _power_num(item.get("individual_power", 0)),
                            "Squad Power": _power_num(item.get("squad_power", item.get("power", 0))),
                            "Status": str(item.get("status", "Unknown")).title(),
                            "Confidence": float(item.get("confidence", 0) or 0),
                            "Review note": str(item.get("note", "")),
                        }
                        if row["Status"] not in ("Join", "Substitute"):
                            row["Status"] = "Unknown"
                        key = name.casefold()
                        old = merged.get(key)
                        if old is None or (row["Confidence"], row["Individual Power"] > 0, row["Squad Power"] > 0) > (old["Confidence"], old["Individual Power"] > 0, old["Squad Power"] > 0):
                            merged[key] = row
                        else:
                            # Fill any missing value from another screenshot of the same player.
                            for field in ("Individual Power", "Squad Power"):
                                if old[field] == 0 and row[field] > 0:
                                    old[field] = row[field]
                            if old["Status"] == "Unknown" and row["Status"] != "Unknown":
                                old["Status"] = row["Status"]
                    st.session_state.sword_roster_rows_v5 = list(merged.values())
                    st.session_state.sword_upload_signature_v5 = signature
                    st.success(f"HUMAN read {len(merged)} unique players from {len(uploads)} screenshot(s). Team balancing is automatic below.")
                except Exception as exc:
                    st.error(f"HUMAN couldn't read the screenshots reliably: {exc}")
                    st.info("Check the API key, API billing and HUMAN_VISION_MODEL. You can also correct the roster below.")

    st.subheader("Detected roster")
    initial = pd.DataFrame(st.session_state.sword_roster_rows_v5, columns=[
        "Player", "Individual Power", "Squad Power", "Status", "Confidence", "Review note"
    ])
    edited = st.data_editor(
        initial,
        num_rows="dynamic",
        use_container_width=True,
        key="sword_editor_auto_v5",
        column_config={
            "Individual Power": st.column_config.NumberColumn("Individual power (full number)", min_value=0, step=1000000, format="%d"),
            "Squad Power": st.column_config.NumberColumn("Squad power (full number)", min_value=0, step=1000000, format="%d"),
            "Status": st.column_config.SelectboxColumn("Registration", options=["Join", "Substitute", "Unknown"], required=True),
            "Confidence": st.column_config.NumberColumn("AI confidence", min_value=0, max_value=1, format="%.2f"),
        },
    )
    st.caption("Only Join players enter the three teams. Substitute players stay in reserves. Both individual power and squad power are balanced. Unknown or unreadable values are flagged instead of guessed.")

    if not edited.empty:
        roster = edited.copy()
        roster["Player"] = roster["Player"].fillna("").astype(str).str.strip()
        for field in ("Individual Power", "Squad Power"):
            roster[field] = pd.to_numeric(roster[field], errors="coerce").fillna(0).astype(int)
        roster["Status"] = roster["Status"].fillna("Unknown").astype(str)
        roster = roster[roster["Player"] != ""].drop_duplicates(subset=["Player"], keep="first")
        unknown = roster[roster["Status"] == "Unknown"]
        if not unknown.empty:
            st.warning(f"{len(unknown)} player(s) have an unclear Join/Substitute status. Confirm these entries in the table; they are not assigned automatically.")
            st.dataframe(unknown[["Player", "Individual Power", "Squad Power", "Status", "Review note"]], use_container_width=True, hide_index=True)
        join = roster[(roster["Status"] == "Join") & (roster["Individual Power"] > 0) & (roster["Squad Power"] > 0)]
        reserves = roster[roster["Status"] == "Substitute"].sort_values("Squad Power", ascending=False)
        if len(join) >= 3:
            teams = _balance_both_power(join)
            team_totals = []
            cols = st.columns(3)
            for idx, col in enumerate(cols):
                individual_total = sum(x["Individual Power"] for x in teams[idx])
                squad_total = sum(x["Squad Power"] for x in teams[idx])
                team_totals.append((individual_total, squad_total))
                with col:
                    st.markdown(f"### TEAM {idx + 1}")
                    st.metric("Individual power", fmt_power(individual_total))
                    st.metric("Squad power", fmt_power(squad_total))
                    team_df = pd.DataFrame(teams[idx])
                    if not team_df.empty:
                        for field in ("Individual Power", "Squad Power"):
                            team_df[field] = team_df[field].apply(fmt_power)
                    st.dataframe(team_df, use_container_width=True, hide_index=True)
            individual_gap = max(x[0] for x in team_totals) - min(x[0] for x in team_totals)
            squad_gap = max(x[1] for x in team_totals) - min(x[1] for x in team_totals)
            a, b = st.columns(2)
            a.metric("Individual power gap", fmt_power(individual_gap))
            b.metric("Squad power gap", fmt_power(squad_gap))
            st.caption("Allocation is automatically optimized across both power totals and player counts. Small differences may remain when player powers cannot be divided exactly.")
            if not reserves.empty:
                st.subheader(f"Substitute reserve ({len(reserves)})")
                reserve_view = reserves[["Player", "Individual Power", "Squad Power"]].copy()
                for field in ("Individual Power", "Squad Power"):
                    reserve_view[field] = reserve_view[field].apply(fmt_power)
                st.dataframe(reserve_view, use_container_width=True, hide_index=True)
            else:
                st.info("No substitute players detected.")
            export_rows = []
            for team_index, team in enumerate(teams, start=1):
                for player in team:
                    export_rows.append({"Team": f"Team {team_index}", **player})
            st.download_button("Download team allocation CSV", pd.DataFrame(export_rows).to_csv(index=False), "swordland_teams.csv", "text/csv")
        else:
            st.info("Upload screenshots or add at least three complete Join players to generate the three teams automatically.")
    else:
        st.info("Upload one or more screenshots to let HUMAN read the roster and build the teams automatically.")
    back_button()

# ---------------------------- BEAR HUNT ----------------------
elif st.session_state.page == "Bear Hunt":
    header("Bear Hunt March Builder", "Set your own march capacity • Archer → Cavalry → Infantry")
    st.info("Choose the march capacity shown in your own game. HUMAN will use that limit for every march. Priority: Archers → Cavalry → Infantry. No player names are needed.")
    c1,c2,c3=st.columns(3)
    with c1: archers=st.number_input("Total archers",min_value=0,step=1000,value=0,key="bear_archers_v3")
    with c2: cavalry=st.number_input("Total cavalry",min_value=0,step=1000,value=0,key="bear_cavalry_v3")
    with c3: infantry=st.number_input("Total infantry",min_value=0,step=1000,value=0,key="bear_infantry_v3")
    marches=st.number_input("Number of marches",min_value=1,max_value=20,value=1,step=1,key="bear_marches_v3")
    capacity=st.number_input("Your march capacity (set it yourself)",min_value=1,max_value=2_000_000,value=95000,step=1000,help="Enter the maximum troop count your own march can carry. This is not fixed at 95,000.",key="bear_custom_capacity_v4")
    st.metric("Your selected capacity per march",f"{int(capacity):,}")
    if st.button("CALCULATE MARCHES",type="primary",use_container_width=True):
        remaining={"Archers":int(archers),"Cavalry":int(cavalry),"Infantry":int(infantry)}
        rows=[]
        for i in range(int(marches)):
            room=capacity; row={"March":i+1}
            for troop in ("Archers","Cavalry","Infantry"):
                take=min(remaining[troop],room)
                row[troop]=take; remaining[troop]-=take; room-=take
            row["Total"]=capacity-room; row["Free capacity"]=room
            rows.append(row)
        deployed=sum(r["Total"] for r in rows)
        st.session_state.bear_result_v3={"rows":rows,"deployed":deployed,"leftover":sum(remaining.values()),"remaining":remaining,"capacity":capacity*int(marches)}
    result=st.session_state.get("bear_result_v3")
    if result:
        st.subheader("Your march setup")
        st.dataframe(pd.DataFrame(result["rows"]),use_container_width=True,hide_index=True)
        a,b,c=st.columns(3)
        a.metric("Troops deployed",f"{result['deployed']:,}")
        b.metric("Troops remaining",f"{result['leftover']:,}")
        c.metric("Combined capacity",f"{result['capacity']:,}")
        st.caption("Remaining by type: "+" • ".join(f"{k}: {v:,}" for k,v in result["remaining"].items()))
        if all(r["Total"]<=result["capacity"]//len(result["rows"]) for r in result["rows"]): st.success(f"Capacity check passed — every march is within your selected limit of {result['capacity']//len(result['rows']):,}.")
        else: st.error("Capacity check failed. Please report this calculation issue.")
    back_button()

# ---------------------------- KVK ----------------------------
elif st.session_state.page == "KvK Command Centre":
    header("KvK Command Centre", "Castle • Turrets • Rally leaders • Joiners • Enemy arrival watch • UTC")
    combination=st.selectbox("Alliance battle plan",["NCL Only","ARA + NCL","NCL + OMG"],key="kvk_plan_v3")
    st.markdown(f"### {combination}")
    st.caption("This restores the fuller battle-planning workflow: roster, rally setup, timing, timeline, enemy watch and battle orders.")
    st.subheader("1. Upload battlefield / player screenshots")
    shots=st.file_uploader("Upload map, roster, joiner or enemy screenshots",type=["png","jpg","jpeg"],accept_multiple_files=True,key=f"kvkshots_v3_{combination}")
    if shots:
        for shot in shots: st.image(shot,caption=shot.name,use_container_width=True)
    st.subheader("2. Rally leaders and joiners")
    roster_input=st.text_area("Manual roster: Player | TG level | Power (optional)",placeholder="PlayerA | TG5 | 80M\nPlayerB | TG4 | 65M\nPlayerC | TG3 | 40M",key=f"kvkroster_v3_{combination}",height=120)
    roster_key=f"kvk_roster_{combination}"
    if st.button("PARSE AND SAVE KVK ROSTER",key=f"kvkparse_v3_{combination}"):
        parsed=[]
        for line in roster_input.splitlines():
            bits=[x.strip() for x in line.split("|")]
            if len(bits)>=2:
                tg_match=re.search(r"(\d+)",bits[1].upper().replace("TG",""))
                power=parse_power(bits[2]) if len(bits)>2 and bits[2] else 0
                if tg_match: parsed.append({"Player":bits[0],"TG":int(tg_match.group(1)),"Power":power or 0})
        st.session_state[roster_key]=parsed
        st.success(f"Saved {len(parsed)} roster entries for {combination}.")
    roster=st.session_state.get(roster_key,[])
    if roster:
        st.dataframe(pd.DataFrame(roster),use_container_width=True,hide_index=True)
        castle=[p for p in roster if p["TG"] in (4,5)]
        turret=[p for p in roster if p["TG"] in (2,3)]
        c1,c2=st.columns(2)
        with c1:
            st.markdown("**Castle rally leader candidates — TG4 / TG5**")
            st.dataframe(pd.DataFrame(castle),use_container_width=True,hide_index=True)
        with c2:
            st.markdown("**Turret rally leader candidates — TG2 / TG3**")
            st.dataframe(pd.DataFrame(turret),use_container_width=True,hide_index=True)
    st.subheader("3. Castle rally setup")
    a,b=st.columns(2)
    with a: castle_rallies=st.number_input("Number of castle rallies",min_value=1,max_value=30,value=2,key=f"castlecount_v3_{combination}")
    with b: castle_leaders=st.text_area("Castle rally leaders (TG4/TG5)",placeholder="One leader per line",key=f"castleleaders_v3_{combination}",height=90)
    castle_joiners=st.text_area("Castle joiners",placeholder="Enter joiners or notes",key=f"castlejoiners_v3_{combination}",height=80)
    turret_leaders=st.text_area("Turret rally leaders (TG2/TG3)",placeholder="One leader per line",key=f"turretleaders_v3_{combination}",height=80)
    st.subheader("4. Rally timing — default march duration 05:10")
    d1,d2=st.columns(2)
    with d1: march_minutes=st.number_input("March minutes",0,120,5,key=f"mm_v3_{combination}")
    with d2: march_seconds=st.number_input("March seconds",0,59,10,key=f"ms_v3_{combination}")
    duration=timedelta(minutes=int(march_minutes),seconds=int(march_seconds))
    st.caption(f"Current march duration: {int(duration.total_seconds())//60:02d}:{int(duration.total_seconds())%60:02d}")
    mode=st.radio("Timing calculator",["Arrival from call time","Call time from desired arrival"],horizontal=True,key=f"mode_v3_{combination}")
    if mode=="Arrival from call time":
        call=st.text_input("Rally call time (HH:MM:SS UTC)","12:00:00",key=f"call_v3_{combination}")
        if st.button("CALCULATE ARRIVAL",key=f"arr_v3_{combination}"):
            try: st.success("Expected arrival: "+(datetime.strptime(call.strip(),"%H:%M:%S")+duration).strftime("%H:%M:%S UTC"))
            except ValueError: st.error("Use HH:MM:SS, for example 12:05:30.")
    else:
        arrive=st.text_input("Desired arrival (HH:MM:SS UTC)","12:05:10",key=f"arrive_v3_{combination}")
        if st.button("CALCULATE CALL TIME",key=f"callcalc_v3_{combination}"):
            try: st.success("Call rally at: "+(datetime.strptime(arrive.strip(),"%H:%M:%S")-duration).strftime("%H:%M:%S UTC"))
            except ValueError: st.error("Use HH:MM:SS, for example 12:05:30.")
    st.subheader("5. Multiple rally timeline")
    st.caption("One line per rally: Call time | Target | Leader. Example: 12:00:00 | Castle | PlayerA")
    rally_text=st.text_area("Rally schedule",height=120,key=f"rallytext_v3_{combination}")
    if st.button("BUILD UTC ARRIVAL TIMELINE",key=f"timeline_v3_{combination}"):
        timeline=[]; errors=[]
        for line in rally_text.splitlines():
            bits=[x.strip() for x in line.split("|")]
            if len(bits)!=3: errors.append(line); continue
            try:
                called=datetime.strptime(bits[0],"%H:%M:%S"); arrival=called+duration
                timeline.append({"Call UTC":called.strftime("%H:%M:%S"),"Arrival UTC":arrival.strftime("%H:%M:%S"),"Target":bits[1],"Leader":bits[2],"_arrival":arrival})
            except ValueError: errors.append(line)
        timeline.sort(key=lambda x:x["_arrival"])
        rows=[]
        for i,item in enumerate(timeline):
            gap="—" if i==0 else str(item["_arrival"]-timeline[i-1]["_arrival"])
            rows.append({k:v for k,v in item.items() if k!="_arrival"}|{"Gap from previous":gap})
        if rows: st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
        if errors: st.warning("Please correct these lines: "+"; ".join(errors))
    st.subheader("6. Enemy rally watch and counter-planning")
    ec1,ec2=st.columns(2)
    with ec1: enemy_call=st.text_input("Observed enemy call time (HH:MM:SS UTC)","12:05:00",key=f"enemycall_v3_{combination}")
    with ec2: enemy_duration=st.text_input("Enemy march duration (MM:SS)","05:10",key=f"enemydur_v3_{combination}")
    our_action=st.selectbox("Our response",["Reinforce castle before arrival","Intercept with counter-rally","Hold turret and pressure enemy","Rotate reserve to threatened building","Wait for confirmed target"],key=f"ouraction_v3_{combination}")
    if st.button("ESTIMATE ENEMY ARRIVAL",key=f"enemycalc_v3_{combination}"):
        try:
            mm,ss=[int(x) for x in enemy_duration.split(":")]
            enemy_arrival=datetime.strptime(enemy_call.strip(),"%H:%M:%S")+timedelta(minutes=mm,seconds=ss)
            st.warning(f"Estimated enemy arrival: {enemy_arrival.strftime('%H:%M:%S UTC')}")
            st.info(f"Suggested response selected: {our_action}. Confirm live target, march duration and rally size before issuing orders.")
        except Exception: st.error("Enter enemy duration as MM:SS and call time as HH:MM:SS.")
    st.caption("The tool estimates arrival only after an enemy call is observed; it cannot predict an unknown future call.")
    st.subheader("7. Battle orders")
    objectives=st.text_area("Objectives / map notes",key=f"obj_v3_{combination}",height=80)
    orders=st.text_area("Final orders for this alliance combination",key=f"orders_v3_{combination}",height=100)
    if st.button("SHOW BATTLE PLAN",key=f"showplan_v3_{combination}"):
        st.markdown(f"### {combination} battle plan")
        st.write("Castle rallies:",castle_rallies)
        st.write("Castle leaders:",castle_leaders or "Not assigned")
        st.write("Castle joiners:",castle_joiners or "Not assigned")
        st.write("Turret leaders:",turret_leaders or "Not assigned")
        st.write("Objectives:",objectives or "Not entered")
        st.write("Orders:",orders or "Not entered")
    back_button()

# ---------------------------- EVENT CENTRE -------------------
elif st.session_state.page == "Event Centre":
    header("Kingshot Event Calendar", "Built into NCL WAR ROOM • All event times are UTC.")
    kingdom = st.text_input("Kingdom number", value="2080")
    st.caption("Event dates are not invented or automatically verified. Add confirmed schedules below or import a CSV from a trusted source.")
    with st.form("add_event"):
        title = st.text_input("Event name")
        event_date = st.date_input("Start date (UTC)", value=date.today())
        event_time = st.time_input("Start time (UTC)", value=time(12,0))
        end_date = st.date_input("End date (UTC)", value=date.today())
        end_time = st.time_input("End time (UTC)", value=time(13,0))
        desc = st.text_area("Description / reminder")
        add = st.form_submit_button("Add event")
    if add:
        if not title.strip(): st.error("Enter an event name.")
        else:
            start_dt=datetime.combine(event_date,event_time,tzinfo=UTC).isoformat()
            end_dt=datetime.combine(end_date,end_time,tzinfo=UTC).isoformat()
            with db() as c:
                c.execute("INSERT INTO calendar_events(title,start_utc,end_utc,kingdom,description) VALUES(?,?,?,?,?)",
                          (title.strip(),start_dt,end_dt,kingdom.strip(),desc.strip()))
            st.success("Event added to the built-in calendar.")
    st.subheader("Import calendar CSV")
    st.caption("CSV columns: title,start_utc,end_utc,kingdom,description. Times should be ISO format with UTC, for example 2026-12-10T12:00:00+00:00.")
    csv_file=st.file_uploader("Upload event CSV",type=["csv"],key="calendar_csv")
    if csv_file:
        try:
            imp=pd.read_csv(csv_file)
            required={"title","start_utc"}
            if not required.issubset(set(imp.columns)): st.error("CSV must include title and start_utc columns.")
            elif st.button("Import CSV events"):
                with db() as c:
                    for _,r in imp.iterrows():
                        c.execute("INSERT INTO calendar_events(title,start_utc,end_utc,kingdom,description,source) VALUES(?,?,?,?,?,?)",
                                  (str(r["title"]),str(r["start_utc"]),str(r.get("end_utc","")),str(r.get("kingdom","All")),str(r.get("description","")),"CSV"))
                st.success(f"Imported {len(imp)} events.")
        except Exception as e: st.error(f"Could not read CSV: {e}")
    with db() as c:
        events=pd.read_sql_query("SELECT * FROM calendar_events WHERE kingdom IN (?, 'All') ORDER BY start_utc",c,params=(kingdom.strip(),))
    if not events.empty:
        events["Start (UTC)"]=pd.to_datetime(events["start_utc"],utc=True,errors="coerce")
        events["End (UTC)"]=pd.to_datetime(events["end_utc"],utc=True,errors="coerce")
        view=st.radio("Calendar view",["Upcoming list","Monthly"],horizontal=True)
        if view=="Upcoming list":
            upcoming=events[events["Start (UTC)"]>=pd.Timestamp.now(tz="UTC")]
            for _,e in upcoming.iterrows():
                st.markdown(f'<div class="ncl-card"><div class="ncl-card-title">{e["title"]}</div><div class="ncl-muted">{e["Start (UTC)"].strftime("%d %b %Y • %H:%M UTC") if pd.notna(e["Start (UTC)"]) else e["start_utc"]}</div><p>{e["description"]}</p></div>',unsafe_allow_html=True)
                st.write("")
        else:
            month=st.date_input("Choose month",value=date.today().replace(day=1),key="calendar_month")
            month_events=events[(events["Start (UTC)"].dt.month==month.month)&(events["Start (UTC)"].dt.year==month.year)]
            st.dataframe(month_events[["title","Start (UTC)","End (UTC)","description"]],use_container_width=True,hide_index=True)
        with st.expander("Delete an event"):
            choices={f'{r["title"]} | {r["start_utc"]}':int(r["id"]) for _,r in events.iterrows()}
            if choices:
                selected=st.selectbox("Select event",list(choices.keys()))
                if st.button("Delete selected event"):
                    with db() as c: c.execute("DELETE FROM calendar_events WHERE id=?",(choices[selected],))
                    st.rerun()
    else: st.info("No events saved for this kingdom yet. Add a confirmed event or import a schedule.")
    back_button()

# ---------------------------- ALLIANCE MANAGEMENT ------------
elif st.session_state.page == "Alliance Management":
    header("Alliance Management", "Member records and alliance announcements.")
    with st.form("member_form"):
        mname=st.text_input("Player name")
        mpower=st.text_input("Power (example: 85M)")
        mrole=st.selectbox("Role",["Member","R4","R5"])
        mnotes=st.text_input("Notes")
        save_member=st.form_submit_button("Save member")
    if save_member:
        try:
            power=parse_power(mpower) if mpower.strip() else 0
            with db() as c:
                c.execute("""INSERT INTO members(player,power,role,notes) VALUES(?,?,?,?)
                ON CONFLICT(player) DO UPDATE SET power=excluded.power,role=excluded.role,notes=excluded.notes""",
                (mname.strip(),power,mrole,mnotes))
            st.success("Member record saved.")
        except Exception as e: st.error(str(e))
    with db() as c:
        members=pd.read_sql_query("SELECT player AS Player,power AS Power,role AS Role,notes AS Notes FROM members ORDER BY power DESC",c)
    if not members.empty:
        members["Power"]=members["Power"].apply(fmt_power)
        st.subheader("Alliance roster")
        st.dataframe(members,use_container_width=True,hide_index=True)
    st.subheader("Announcements")
    with st.form("announcement_form"):
        atitle=st.text_input("Announcement title")
        abody=st.text_area("Announcement")
        post=st.form_submit_button("Publish announcement")
    if post and atitle.strip() and abody.strip():
        with db() as c:
            c.execute("INSERT INTO announcements(title,body,created_at) VALUES(?,?,?)",
                      (atitle.strip(),abody.strip(),now_utc().isoformat()))
        st.success("Announcement saved.")
    with db() as c:
        anns=pd.read_sql_query("SELECT title,body,created_at FROM announcements ORDER BY id DESC",c)
    for _,a in anns.iterrows():
        st.markdown(f"**{a['title']}**")
        st.write(a["body"])
        st.caption(a["created_at"]+" UTC")
        st.divider()
    back_button()

# ---------------------------- OFFICER DASHBOARD --------------
elif st.session_state.page == "Officer Dashboard":
    header("Officer Dashboard", "Restricted tools for authorised R4/R5 officers.")
    if require_officer():
        with db() as c:
            regs=pd.read_sql_query("SELECT player,power,event,created_at FROM registrations ORDER BY event,player",c)
        st.subheader("Event registrations")
        if regs.empty: st.info("No registrations yet.")
        else:
            regs["power"]=regs["power"].apply(fmt_power)
            st.dataframe(regs,use_container_width=True,hide_index=True)
            st.download_button("Download registrations CSV",regs.to_csv(index=False).encode("utf-8"),"ncl_registrations.csv","text/csv")
        st.subheader("Officer notes")
        with st.form("officer_note"):
            nt=st.text_input("Note title")
            nb=st.text_area("Private officer note")
            save_note=st.form_submit_button("Save note")
        if save_note and nt.strip() and nb.strip():
            with db() as c:
                c.execute("INSERT INTO officer_notes(title,body,created_at) VALUES(?,?,?)",
                          (nt.strip(),nb.strip(),now_utc().isoformat()))
            st.success("Note saved.")
        with db() as c:
            notes=pd.read_sql_query("SELECT title,body,created_at FROM officer_notes ORDER BY id DESC",c)
        for _,n in notes.iterrows():
            st.markdown(f"**{n['title']}**")
            st.write(n["body"])
            st.caption(n["created_at"]+" UTC")
            st.divider()
        if st.button("Lock Officer Dashboard"):
            st.session_state.officer_ok=False
            st.rerun()
    back_button()

# ---------------------------- HUMAN AI ASSISTANT -------------
elif st.session_state.page == "HUMAN AI Assistant":
    header("Meet HUMAN", "Your friendly, always-ready NCL teammate")
    st.markdown("""
    <div class="ncl-hero">
      <div class="ncl-kicker">YOUR ALLIANCE COMPANION</div>
      <h1>Hi there! I'm HUMAN 💛</h1>
      <div class="ncl-sub">A little kindness, a lot of strategy. Ask me anything about your WAR ROOM.</div>
      <p style="color:#c8cbd2;margin-top:1rem">I can help explain KvK timings, check your Swordland team setup, calculate Bear Hunt marches, guide sign-ups, and answer alliance questions. If I don't know something, I'll tell you honestly.</p>
    </div>
    """,unsafe_allow_html=True)
    if "human_messages" not in st.session_state:
        st.session_state.human_messages=[{"role":"assistant","content":"Hiii! Welcome to NCL WAR ROOM! 💛 I'm HUMAN. Tell me what's confusing you and we'll figure it out together."}]
    st.subheader("Your conversation with HUMAN")
    for i,msg in enumerate(st.session_state.human_messages):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"]=="assistant": human_voice_control(msg["content"],f"human_full_voice_{i}")
    client,model,_=human_client()
    if not client: st.warning("AI replies and voice transcription need OPENAI_API_KEY in Streamlit Cloud → Manage app → Settings → Secrets. The welcome greeting and browser voice playback work without it.")
    if st.button("Clear conversation",key="human_clear_v3"):
        st.session_state.human_messages=[]; st.rerun()
    back_button()

# ---------------------------- FALLBACK -----------------------
else:
    st.error("Page not found.")
    if st.button("Return to Welcome"): go("Welcome")

# ---------------------------- HUMAN QUICK HELP (ALL SECTIONS) -----------------
if st.session_state.page != "HUMAN AI Assistant":
    st.markdown("---")
    st.markdown("### 💛 Need a hand? Ask HUMAN")
    st.caption(f"HUMAN is ready to help with this section: {st.session_state.page}.")
    if "human_messages" not in st.session_state:
        st.session_state.human_messages=[{"role":"assistant","content":"Hiii! I'm HUMAN 💛 Ask me anything about NCL WAR ROOM."}]
    for i,msg in enumerate(st.session_state.human_messages[-4:]):
        with st.chat_message(msg["role"]): st.markdown(msg["content"])
    question=st.chat_input(f"Ask HUMAN about {st.session_state.page}…",key="human_global_chat")
    if question:
        st.session_state.human_messages.append({"role":"user","content":question})
        answer=ask_human(question,st.session_state.page,st.session_state.human_messages[:-1])
        st.session_state.human_messages.append({"role":"assistant","content":answer})
        st.rerun()

# On the dedicated HUMAN page, accept chat and optional voice input.
if st.session_state.page == "HUMAN AI Assistant":
    q=st.chat_input("Tell HUMAN what's on your mind…",key="human_dedicated_chat")
    if q:
        st.session_state.human_messages.append({"role":"user","content":q})
        answer=ask_human(q,"HUMAN AI Assistant",st.session_state.human_messages[:-1])
        st.session_state.human_messages.append({"role":"assistant","content":answer})
        st.rerun()
    audio=st.audio_input("Or record a voice question for HUMAN")
    if audio is not None and st.session_state.get("human_audio_hash") != str(hash(audio.getvalue())):
        st.session_state.human_audio_hash=str(hash(audio.getvalue()))
        client,_,_=human_client()
        if client:
            try:
                transcript=client.audio.transcriptions.create(model="gpt-4o-mini-transcribe",file=("human_question.wav",audio.getvalue(),audio.type or "audio/wav"))
                q=transcript.text.strip()
                if q:
                    st.info(f"I heard: {q}")
                    st.session_state.human_messages.append({"role":"user","content":q})
                    answer=ask_human(q,"HUMAN AI Assistant",st.session_state.human_messages[:-1])
                    st.session_state.human_messages.append({"role":"assistant","content":answer})
                    st.rerun()
            except Exception as exc: st.error(f"Voice input didn't work this time: {exc}")
        else: st.warning("Add OPENAI_API_KEY to enable voice questions.")


st.markdown("---")
st.caption("NCL WAR ROOM • Kingshot Alliance Command Centre • All battle timings in UTC")
