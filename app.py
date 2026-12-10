
import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="NCL WAR ROOM",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- SESSION ----------------
if "page" not in st.session_state:
    st.session_state.page = "Welcome"

def go(page):
    st.session_state.page = page
    st.rerun()

def header(title, subtitle=""):
    st.markdown(
        '<div class="kicker">NCL ALLIANCE • COMMAND CENTRE</div>',
        unsafe_allow_html=True
    )
    st.title(title)
    if subtitle:
        st.caption(subtitle)

def back_button():
    if st.button("← Main Menu", key=f"back_{st.session_state.get('page','')}"):
        go("Main Menu")


# ---------------- PREMIUM DESIGN ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700;800&family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background:
        radial-gradient(ellipse at 50% 0%, #3c3020 0%, transparent 48%),
        linear-gradient(145deg, #090d12, #151b23 55%, #090b10);
    color: #f4ead5;
    font-family: 'Inter', sans-serif;
}

.block-container {
    max-width: 1150px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #f4dfb2 !important;
    font-family: 'Cinzel', serif !important;
}

p, label, span {
    color: #d7d0c2;
}

.kicker {
    color: #c9a45e;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 4px;
    margin-bottom: 12px;
}

.welcome {
    text-align: center;
    padding: 55px 22px;
    border: 1px solid #927344;
    border-radius: 22px;
    background:
        radial-gradient(ellipse at center, #3b3020 0%, #171b20 65%, #10141a 100%);
    box-shadow: 0 15px 50px #0009;
}

.welcome-logo {
    font-size: 65px;
    margin-bottom: 8px;
}

.welcome h1 {
    font-size: clamp(30px, 6vw, 54px);
    letter-spacing: 3px;
    margin: 5px 0;
}

.welcome-sub {
    color: #d8b875;
    letter-spacing: 3px;
    font-size: 12px;
    font-weight: 800;
}

.welcome-description {
    max-width: 650px;
    margin: 22px auto;
    line-height: 1.8;
    color: #d0c7b7;
}

.battlefield {
    text-align: center;
    padding: 48px 20px;
    border: 1px solid #927344;
    border-radius: 20px;
    background:
        radial-gradient(ellipse at 50% 100%, #604329 0%, transparent 55%),
        linear-gradient(145deg, #25313a, #111820 65%, #211b16);
    box-shadow: 0 15px 45px #0009;
    position: relative;
    overflow: hidden;
}

.battlefield h1 {
    font-size: clamp(30px, 6vw, 52px);
    letter-spacing: 3px;
}

.battlefield-sub {
    color: #d6b36f;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 4px;
}

.battle-icon {
    font-size: 48px;
    margin-bottom: 10px;
}

.feature {
    padding: 22px;
    min-height: 180px;
    border: 1px solid #665333;
    border-radius: 17px;
    background: linear-gradient(145deg, #252a30, #131820);
    box-shadow: 0 8px 25px #0006;
}

.feature-title {
    color: #e9c77f;
    font-family: 'Cinzel', serif;
    font-size: 22px;
    font-weight: 800;
}

.feature-description {
    color: #b9b5aa;
    font-size: 14px;
    margin-top: 8px;
}

div.stButton > button {
    width: 100%;
    min-height: 48px;
    border-radius: 11px;
    border: 1px solid #b18b4b;
    background: linear-gradient(110deg, #d3ad66, #a77d3d);
    color: #15120c;
    font-weight: 900;
    letter-spacing: 1px;
    transition: .2s;
}

div.stButton > button:hover {
    background: linear-gradient(110deg, #f0d18f, #c49b55);
    color: #100e0a;
    border-color: #f0d18f;
    transform: translateY(-2px);
}

div[data-testid="stMetric"] {
    background: #171d25;
    border: 1px solid #55472f;
    padding: 14px;
    border-radius: 12px;
}

hr {
    border-color: #55472f;
}

[data-testid="stHeader"] {
    background: transparent;
}
</style>
""", unsafe_allow_html=True)


# ---------------- WELCOME PAGE ----------------
if st.session_state.page == "Welcome":

    st.write("")

    st.markdown('<div class="welcome">', unsafe_allow_html=True)

    # Add your actual logo file to the GitHub repository as kingshot_logo.png
    if Path("kingshot_logo.png").exists():
        st.image("kingshot_logo.png", width=230)
    else:
        st.markdown('<div class="welcome-logo">🛡️</div>',
                    unsafe_allow_html=True)

    st.markdown("""
    <h1>NCL WAR ROOM</h1>
    <div class="welcome-sub">THE ALLIANCE BATTLE COMMAND CENTRE</div>

    <div class="welcome-description">
        Welcome, warrior.<br>
        This is where NCL prepares, organises and gets ready for battle.
        Every march matters. Every decision matters.
        Stand together. Fight together.
    </div>
    """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    st.write("")
    st.info(
        "👋 Hi! I'm HUMAN — your AI teammate inside NCL WAR ROOM. "
        "I'm here to help your alliance prepare for battle."
    )

    st.write("")
    if st.button("⚔️ ENTER THE WAR ROOM", type="primary"):
        go("Main Menu")

    st.caption("EXCLUSIVE FOR NCL ALLIANCE")


# ---------------- MAIN BATTLEFIELD ----------------
elif st.session_state.page == "Main Menu":

    st.markdown("""
    <div class="battlefield">
        <div class="battle-icon">🏰 ⚔️ 🏰</div>
        <h1>NCL WAR ROOM</h1>
        <div class="battlefield-sub">ALLIANCE BATTLEFIELD</div>
        <p style="margin-top:20px;color:#d0c8b9">
            Plan your marches. Prepare your troops. Fight as one.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.markdown("### ⚔️ BATTLE COMMAND")

    c1, c2 = st.columns([1, 1])

    with c1:
        st.markdown("""
        <div class="feature">
            <div style="font-size:38px">🐻</div>
            <div class="feature-title">BEAR TRAP</div>
            <div class="feature-description">
                Build and calculate your troop marches.
                95,000 troop capacity per march.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("OPEN BEAR TRAP →", type="primary"):
            go("Bear Hunt")

    with c2:
        st.markdown("""
        <div class="feature">
            <div style="font-size:38px">🛡️</div>
            <div class="feature-title">NCL COMMAND</div>
            <div class="feature-description">
                Your alliance battlefield.
                More command tools can be added later.
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.button("COMING SOON", disabled=True)

    st.write("")
    st.divider()
    st.caption("HUMAN • Your NCL AI teammate")
    st.caption("NCL WAR ROOM • BUILT FOR BATTLE")


# ---------------- ORIGINAL BEAR TRAP ----------------
elif st.session_state.page == "Bear Hunt":

    header("Bear Hunt", "95,000 troops maximum per march • Archer → Cavalry → Infantry")
    st.info("Each march is filled in your chosen priority: Archers first, then Cavalry, then Infantry. No player names are needed.")
    c1,c2,c3=st.columns(3)
    with c1: archers=st.number_input("Total archers",min_value=0,step=1000,value=0,key="bear_archers_v3")
    with c2: cavalry=st.number_input("Total cavalry",min_value=0,step=1000,value=0,key="bear_cavalry_v3")
    with c3: infantry=st.number_input("Total infantry",min_value=0,step=1000,value=0,key="bear_infantry_v3")
    marches=st.number_input("Number of marches",min_value=1,max_value=20,value=1,step=1,key="bear_marches_v3")
    capacity=95000
    st.metric("Maximum capacity per march",f"{capacity:,}")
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
        if all(r["Total"]<=95000 for r in result["rows"]): st.success("Capacity check passed — every march is within 95,000.")
        else: st.error("Capacity check failed. Please report this calculation issue.")
    back_button()

else:
    go("Welcome")
