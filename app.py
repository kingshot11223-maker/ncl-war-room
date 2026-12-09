import streamlit as st
import pandas as pd
import sqlite3
import re
import os
import json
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

# ---- Cute HUMAN voice (browser text-to-speech) ----
def cute_voice(message, element_id, autoplay=False, label="🔊 Speak HUMAN", height=48):
    """Shows a Speak/Stop control. If autoplay=True, HUMAN speaks as soon as it appears.
    Uses a high-pitched, friendly female voice when the browser has one."""
    clean = re.sub(r"[*_`#>]", "", str(message))
    safe_message = json.dumps(clean)
    auto = "true" if autoplay else "false"
    components.html(f"""
    <div style="display:flex;gap:8px;align-items:center;font-family:Arial;color:#eee">
      <button id="{element_id}" style="background:#c6a45d;color:#111;border:0;border-radius:9px;padding:9px 14px;font-weight:bold">{label}</button>
      <button id="{element_id}_stop" style="background:#30343d;color:#fff;border:0;border-radius:9px;padding:9px 14px">Stop</button>
      <span id="{element_id}_status" style="font-size:12px"></span>
    </div>
    <script>
    (function() {{
      const text = {safe_message};
      const autoplay = {auto};
      const status = document.getElementById('{element_id}_status');
      let host = window;
      try {{ if (window.parent && window.parent.speechSynthesis) host = window.parent; }} catch (e) {{}}
      const synth = host.speechSynthesis;
      const Utter = host.SpeechSynthesisUtterance || window.SpeechSynthesisUtterance;
      let spoken = false;

      function pickVoice() {{
        const voices = synth.getVoices();
        const prefs = ['Samantha','Google UK English Female','Microsoft Aria','Aria','Zira','Google US English','Karen','Tessa','Veena','Heera','Female'];
        for (const p of prefs) {{
          const v = voices.find(v => v.name.indexOf(p) !== -1);
          if (v) return v;
        }}
        return voices.find(v => v.lang && v.lang.indexOf('en') === 0) || null;
      }}

      function speak() {{
        if (!synth || !Utter) {{ status.textContent = 'Voice not supported by this browser'; return; }}
        spoken = true;
        synth.cancel();
        const u = new Utter(text);
        const v = pickVoice();
        if (v) {{ u.voice = v; u.lang = v.lang; }} else {{ u.lang = 'en-IN'; }}
        u.pitch = 1.7;   // higher pitch = cute voice
        u.rate = 1.05;
        u.volume = 1;
        synth.speak(u);
      }}

      document.getElementById('{element_id}').addEventListener('click', speak);
      document.getElementById('{element_id}_stop').addEventListener('click', () => {{ if (synth) synth.cancel(); }});

      if (autoplay && synth) {{
        if (synth.getVoices().length === 0) {{
          synth.onvoiceschanged = () => {{ if (!spoken) speak(); }};
          setTimeout(() => {{ if (!spoken) speak(); }}, 700);
        }} else {{
          speak();
        }}
      }}
    }})();
    </script>
    """, height=height)

# ---- Swordland helpers ----
@st.cache_data(show_spinner="Reading screenshots...")
def ocr_roster(file_bytes_list):
    """Returns a list of {'Player','Power'} rows, or None if OCR is unavailable."""
    try:
        import pytesseract
        from PIL import Image
        import io
    except Exception:
        return None
    rows = []
    for data in file_bytes_list:
        img = Image.open(io.BytesIO(data)).convert("RGB")
        raw = pytesseract.image_to_string(img)
        for line in raw.splitlines():
            line = line.strip()
            # Best-effort pattern: player name followed by a power-like value
            match = re.search(r"(.+?)\s+([0-9][0-9,.]*\s*[KMB]?)\s*$", line, re.I)
            if match:
                name = re.sub(r"^[^A-Za-z0-9]+", "", match.group(1)).strip()
                try:
                    power = parse_power(match.group(2))
                    if name and len(name) <= 40:
                        rows.append({"Player": name, "Power": power})
                except Exception:
                    pass
    return rows

def balance_teams(df):
    """Split players into 3 teams with the closest possible total power."""
    work = df.copy()
    if work.empty:
        return None
    work["Player"] = work["Player"].astype(str).str.strip()
    work["Power"] = pd.to_numeric(work["Power"], errors="coerce").fillna(0)
    work = work[(work["Player"] != "") & (work["Power"] > 0)].sort_values("Power", ascending=False)
    if work.empty:
        return None
    teams = [[], [], []]
    totals = [0.0, 0.0, 0.0]
    for _, row in work.iterrows():
        idx = totals.index(min(totals))
        teams[idx].append((row["Player"], float(row["Power"])))
        totals[idx] += float(row["Power"])
    return teams, totals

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
    ("HUMAN AI Assistant", "Your NCL alliance assistant"),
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
    st.markdown("""
    <div class="ncl-hero">
      <div class="ncl-kicker">EXCLUSIVE ALLIANCE COMMAND CENTRE</div>
      <h1>⚔️ NCL WAR ROOM</h1>
      <div class="ncl-sub">One platform. Every event. One alliance.</div>
      <p style="color:#b8bec9;margin-top:1.2rem;max-width:650px">
      Coordinate KvK rallies, organise Swordland teams, prepare Bear Hunt marches,
      register for events and manage alliance operations in one place.
      </p>
    </div>
    """, unsafe_allow_html=True)
    st.write("")
    if st.button("ENTER WAR ROOM  →", type="primary", use_container_width=True):
        go("Main Menu")
    st.caption("Alliance Command Centre • All battle timings in UTC")
    st.info("👋 Hi! I’m HUMAN, your NCL assistant. Welcome to the WAR ROOM!")
    cute_voice("Hi! Welcome to NCL WAR ROOM. I'm HUMAN, your alliance assistant. How can I help you today?",
               "humanWelcomeSpeak", autoplay=False, label="🔊 Hear HUMAN welcome", height=55)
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
    header("Swordland", "Upload roster screenshots and the 3 balanced teams are created automatically.")
    st.info("OCR accuracy depends on screenshot clarity. Review and correct the table below — the teams update automatically.")
    uploads = st.file_uploader("Upload one or more Swordland roster screenshots", type=["png","jpg","jpeg"], accept_multiple_files=True)

    extracted = []
    upload_sig = "none"
    if uploads:
        file_bytes = tuple(up.getvalue() for up in uploads)
        upload_sig = hashlib.md5(b"".join(file_bytes)).hexdigest()[:10]
        rows = ocr_roster(file_bytes)
        if rows is None:
            st.warning("OCR is not available in this deployment yet. Use the table below to add players manually.")
        elif rows:
            extracted = rows
            st.success(f"Extracted {len(rows)} possible player rows. Please review them.")
        else:
            st.warning("No reliable player rows were detected. Try clearer screenshots or add players in the table.")

    st.subheader("Review detected players")
    if extracted:
        df = pd.DataFrame(extracted).drop_duplicates(subset=["Player"], keep="last")
    else:
        df = pd.DataFrame(columns=["Player","Power"])
    edited = st.data_editor(df, num_rows="dynamic", use_container_width=True, key=f"sword_editor_{upload_sig}",
                            column_config={"Power": st.column_config.NumberColumn("Power (raw)", min_value=0, format="%.0f")})
    st.caption("Optional fallback: add or correct rows in the table above. Power should be entered as a full number, e.g. 85000000.")

    # AUTO-GENERATE: as soon as screenshots are uploaded (and whenever the table is edited)
    if uploads:
        result = balance_teams(edited)
        if result:
            st.session_state.swordland_teams = result
        else:
            st.session_state.pop("swordland_teams", None)

    # Manual button still works for table-only entry (no screenshots)
    if st.button("GENERATE 3 BALANCED TEAMS", type="primary", use_container_width=True):
        result = balance_teams(edited)
        if result:
            st.session_state.swordland_teams = result
        else:
            st.error("Upload a screenshot or add players with a power value using the table.")

    if st.session_state.get("swordland_teams"):
        teams, totals = st.session_state.swordland_teams
        st.subheader("Balanced team results")
        cols = st.columns(3)
        for i, col in enumerate(cols):
            with col:
                st.markdown(f'<div class="ncl-card"><div class="ncl-card-title">TEAM {i+1}</div><div class="ncl-muted">Total power: {fmt_power(totals[i])}</div><h3>{len(teams[i])} players</h3></div>', unsafe_allow_html=True)
                st.dataframe(pd.DataFrame(teams[i], columns=["Player","Power"]).assign(Power=lambda x:x["Power"].apply(fmt_power)),
                             use_container_width=True, hide_index=True)
        st.metric("Difference between strongest and weakest team", fmt_power(max(totals)-min(totals)))
    back_button()

# ---------------------------- BEAR HUNT ----------------------
elif st.session_state.page == "Bear Hunt":
    header("Bear Hunt", "Troop distribution calculator • adjustable march capacity.")
    capacity = int(st.number_input("Capacity per march (troops)", min_value=1000, max_value=1_000_000,
                                   value=95000, step=1000, key="bear_capacity",
                                   help="Default is 95,000. Change this if your march capacity is different."))
    st.info(f"Each march is capped at {capacity:,} troops. Troop priority: Archers → Cavalry → Infantry.")
    c1,c2,c3 = st.columns(3)
    with c1: archers = st.number_input("Total archers", min_value=0, step=1000, value=0, key="bear_archers")
    with c2: cavalry = st.number_input("Total cavalry", min_value=0, step=1000, value=0, key="bear_cavalry")
    with c3: infantry = st.number_input("Total infantry", min_value=0, step=1000, value=0, key="bear_infantry")
    marches = st.number_input("Number of marches", min_value=1, max_value=20, value=1, step=1, key="bear_marches")
    st.metric("Capacity per march", f"{capacity:,}")

    if st.button("CALCULATE BEAR MARCHES", type="primary", use_container_width=True):
        counts = {"Archers": int(archers), "Cavalry": int(cavalry), "Infantry": int(infantry)}
        total = sum(counts.values())
        total_capacity = int(marches) * capacity
        remaining_capacity = total_capacity
        selected = {}
        # Apply priority across the total capacity, not just the troop total.
        for troop_type in ("Archers", "Cavalry", "Infantry"):
            take = min(counts[troop_type], remaining_capacity)
            selected[troop_type] = take
            remaining_capacity -= take

        # Spread each troop type over the least-loaded marches while never
        # allowing a march to exceed its capacity.
        rows = [{"March": i + 1, "Archers": 0, "Cavalry": 0, "Infantry": 0} for i in range(int(marches))]
        loads = [0] * int(marches)
        for troop_type in ("Archers", "Cavalry", "Infantry"):
            amount = selected[troop_type]
            while amount > 0:
                order = sorted(range(int(marches)), key=lambda i: (loads[i], i))
                lowest = loads[order[0]]
                group = [i for i in order if loads[i] == lowest and loads[i] < capacity]
                if not group:
                    break
                next_level = min([loads[i] for i in order if loads[i] > lowest] + [capacity])
                per_march_room = next_level - lowest
                if per_march_room <= 0:
                    per_march_room = 1
                batch = min(amount, per_march_room * len(group))
                each, extra = divmod(batch, len(group))
                for pos, idx in enumerate(group):
                    add = each + (1 if pos < extra else 0)
                    add = min(add, capacity - loads[idx])
                    rows[idx][troop_type] += add
                    loads[idx] += add
                    amount -= add
                if batch == 0:
                    break
        for row in rows:
            row["Total"] = row["Archers"] + row["Cavalry"] + row["Infantry"]
            row["Free capacity"] = capacity - row["Total"]
        deployed = sum(loads)
        st.session_state.bear_result = {
            "rows": rows, "total": total, "deployed": deployed,
            "leftover": total - deployed, "capacity": total_capacity,
            "per_march": capacity, "selected": selected,
        }

    result = st.session_state.get("bear_result")
    if result:
        used_capacity = result.get("per_march", capacity)
        st.subheader("Your Bear Hunt marches")
        st.dataframe(pd.DataFrame(result["rows"]), use_container_width=True, hide_index=True)
        a,b,c = st.columns(3)
        a.metric("Troops deployed", f"{result['deployed']:,}")
        b.metric("Troops remaining", f"{result['leftover']:,}")
        c.metric("Total march capacity", f"{result['capacity']:,}")
        st.caption("Selected by priority: " + " • ".join(f"{k}: {v:,}" for k,v in result["selected"].items()))
        if any(row["Total"] > used_capacity for row in result["rows"]):
            st.error("Safety check failed: a march exceeds capacity. Please report this issue.")
        else:
            st.success(f"Capacity check passed: every march is at or below {used_capacity:,} troops.")
        if used_capacity != capacity:
            st.warning("You changed the capacity after calculating. Press CALCULATE BEAR MARCHES again to update the results.")
    back_button()

# ---------------------------- KVK ----------------------------
elif st.session_state.page == "KvK Command Centre":
    header("KvK Command Centre", "Rally coordination tools • All times UTC.")
    plan = st.selectbox("Battle plan", ["NCL Only","ARA + NCL","NCL + OMG"])
    st.markdown(f"### {plan}")
    default_duration = 310
    duration = st.number_input("March duration (seconds)", min_value=1, value=default_duration, step=1,
                               help="Default 310 seconds = 5 minutes 10 seconds.")
    st.caption(f"Current march duration: {int(duration)//60}:{int(duration)%60:02d}")
    tab1,tab2,tab3 = st.tabs(["Call → Arrival","Desired Arrival → Call","Rally Timeline"])
    with tab1:
        call_time = st.time_input("Rally call time (UTC)", value=time(12,0,0), key="call_time")
        call_date = st.date_input("Call date (UTC)", value=date.today(), key="call_date")
        dt = datetime.combine(call_date,call_time,tzinfo=UTC)
        arrival = dt+timedelta(seconds=int(duration))
        st.success(f"Expected arrival: {arrival.strftime('%Y-%m-%d %H:%M:%S')} UTC")
    with tab2:
        desired_time = st.time_input("Desired arrival time (UTC)", value=time(12,5,10), key="desired_time")
        desired_date = st.date_input("Arrival date (UTC)", value=date.today(), key="desired_date")
        target = datetime.combine(desired_date,desired_time,tzinfo=UTC)
        call = target-timedelta(seconds=int(duration))
        st.success(f"Call rally at: {call.strftime('%Y-%m-%d %H:%M:%S')} UTC")
    with tab3:
        st.caption("Enter rally call times, one per line, using HH:MM:SS. Each arrival is calculated automatically.")
        raw = st.text_area("Rally call times (UTC)", value="12:00:00\n12:01:00\n12:02:00", height=110)
        base_date = st.date_input("Timeline date (UTC)", value=date.today(), key="timeline_date")
        entries=[]
        for line in raw.splitlines():
            s=line.strip()
            if not s: continue
            try:
                t=datetime.strptime(s,"%H:%M:%S").time()
                called=datetime.combine(base_date,t,tzinfo=UTC)
                entries.append(called+timedelta(seconds=int(duration)))
            except ValueError:
                st.warning(f"Could not read time: {s}")
        entries.sort()
        if entries:
            timeline=[]
            previous=None
            for i,arr in enumerate(entries,1):
                gap=(arr-previous).total_seconds() if previous else None
                timeline.append({"Rally":i,"Arrival (UTC)":arr.strftime("%H:%M:%S"),"Gap from previous (sec)":gap})
                previous=arr
            st.dataframe(pd.DataFrame(timeline),use_container_width=True,hide_index=True)
    st.subheader("Enemy rally arrival estimator")
    ec1,ec2=st.columns(2)
    with ec1: enemy_call = st.time_input("Observed enemy call time (UTC)", value=time(12,0), key="enemy_call")
    with ec2: enemy_duration = st.number_input("Estimated enemy march duration (seconds)", min_value=1, value=310, key="enemy_duration")
    enemy_dt=datetime.combine(date.today(),enemy_call,tzinfo=UTC)+timedelta(seconds=int(enemy_duration))
    st.info(f"Estimated enemy arrival: {enemy_dt.strftime('%H:%M:%S')} UTC (based on the times entered).")
    st.caption("This estimates arrival from an observed call; it cannot predict an enemy rally call that has not happened.")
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
    header("HUMAN AI", "Your friendly NCL WAR ROOM assistant.")
    st.markdown("### 👋 Hi! Welcome to NCL WAR ROOM.")
    st.write("I'm **HUMAN**. You can type a message or record your voice. HUMAN replies in text and **speaks automatically** in a cute voice.")

    auto_speak = st.toggle("🔊 Auto-speak HUMAN's replies", value=True, key="human_autospeak")

    api_key = os.getenv("OPENAI_API_KEY", "")
    model = "gpt-6-luna"
    try:
        api_key = st.secrets.get("OPENAI_API_KEY", api_key)
        model = st.secrets.get("HUMAN_MODEL", model)
    except Exception:
        pass

    GREETING = "Hi! Welcome to NCL WAR ROOM. I'm HUMAN, your alliance assistant. How can I help you today?"
    if "human_messages" not in st.session_state:
        st.session_state.human_messages = [{"role": "assistant", "content": GREETING}]

    # HUMAN greets out loud the first time this page opens
    if not st.session_state.get("human_greeted"):
        st.session_state.human_speak_idx = 0
        st.session_state.human_greeted = True

    speak_idx = st.session_state.pop("human_speak_idx", None)

    for idx, msg in enumerate(st.session_state.human_messages):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant":
                cute_voice(msg["content"], f"human_voice_{idx}",
                           autoplay=bool(auto_speak and speak_idx == idx))

    if not api_key:
        st.warning("HUMAN's greeting and voice playback are available. To activate AI replies and voice input, add OPENAI_API_KEY in Streamlit Cloud → Manage app → Settings → Secrets.")
    else:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            typed_prompt = st.chat_input("Type a message to HUMAN...")
            voice_file = st.audio_input("Or record a voice message")
            prompt = typed_prompt
            if voice_file is not None and st.session_state.get("human_audio_bytes") != voice_file.getvalue():
                st.session_state.human_audio_bytes = voice_file.getvalue()
                try:
                    transcript = client.audio.transcriptions.create(
                        model="gpt-transcribe",
                        file=("human_voice.wav", voice_file.getvalue(), "audio/wav"),
                    )
                    prompt = transcript.text.strip()
                    if prompt:
                        st.info(f"You said: {prompt}")
                except Exception as e:
                    st.error(f"Voice transcription failed: {e}")

            if prompt:
                st.session_state.human_messages.append({"role": "user", "content": prompt})
                instructions = (
                    "You are HUMAN, the friendly AI assistant inside NCL WAR ROOM, a Kingshot alliance command centre. "
                    "Greet users warmly, be concise and practical, explain game strategy clearly, and never invent live game schedules or facts. "
                    "When unsure, say so. All alliance battle timings should be expressed in UTC unless asked otherwise. "
                    "Help with KvK, Swordland, Bear Hunt troop planning, registrations and alliance organisation."
                )
                with st.chat_message("assistant"):
                    with st.spinner("HUMAN is thinking..."):
                        response = client.responses.create(
                            model=model,
                            instructions=instructions,
                            input=[{"role": m["role"], "content": m["content"]} for m in st.session_state.human_messages[-12:]],
                            max_output_tokens=500,
                        )
                        answer = response.output_text or "Sorry, I couldn't create a reply. Please try again."
                        st.markdown(answer)
                        st.session_state.human_messages.append({"role": "assistant", "content": answer})
                # After the rerun, the newest reply is spoken automatically
                st.session_state.human_speak_idx = len(st.session_state.human_messages) - 1
                st.rerun()
        except Exception as e:
            st.error(f"HUMAN could not start: {e}")

    if st.button("Clear HUMAN chat"):
        st.session_state.human_messages = [{"role": "assistant", "content": GREETING}]
        st.session_state.pop("human_audio_bytes", None)
        st.rerun()
    back_button()

# ---------------------------- FALLBACK -----------------------
else:
    st.error("Page not found.")
    if st.button("Return to Welcome"): go("Welcome")

st.markdown("---")
st.caption("NCL WAR ROOM • Kingshot Alliance Command Centre • All battle timings in UTC")
