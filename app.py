import streamlit as st
import pandas as pd
import math
from io import BytesIO
from datetime import datetime

st.set_page_config(page_title="NCL WAR ROOM", page_icon="⚔️", layout="wide")

# ================= DESIGN =================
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
/* Keep dark expander headers readable on the white app theme. */
div[data-testid="stExpander"] details > summary,
div[data-testid="stExpander"] details > summary p,
div[data-testid="stExpander"] details > summary span,
div[data-testid="stExpander"] details > summary svg {
    color:#fff!important;
    -webkit-text-fill-color:#fff!important;
    fill:#fff!important;
}
div[data-testid="stExpander"] details > summary {background:#171717!important;}
div[data-testid="stExpander"] details > summary:hover {background:#292929!important;}
div[data-testid="stExpander"] details > div {background:#fff!important;color:#111!important;}
div[data-testid="stExpander"] details > div * {color:#111!important;-webkit-text-fill-color:#111!important;}
</style>
""", unsafe_allow_html=True)

# ================= SESSION =================
for key, default in {
    "page":"Welcome", "bear_result":None, "ratio_result":None,
    "swordland_result":None, "swordland_players":[]
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

def go(page):
    st.session_state.page = page
    st.rerun()

# ================= SHARED CALCULATORS =================
def distribute_evenly(amount, capacities):
    allocation=[0]*len(capacities)
    remaining=max(0,int(amount))
    while remaining>0:
        available=[i for i in range(len(capacities)) if allocation[i]<capacities[i]]
        if not available: break
        lowest=min(allocation[i] for i in available)
        group=[i for i in available if allocation[i]==lowest]
        share=max(1,remaining//len(group))
        for i in group:
            take=min(share,capacities[i]-allocation[i],remaining)
            allocation[i]+=take
            remaining-=take
            if remaining==0: break
    return allocation,remaining

def allocate_by_ratio(target, weights, available):
    allocation=[0,0,0]
    remaining=int(target)
    while remaining>0:
        active=[i for i in range(3) if weights[i]>0 and allocation[i]<available[i]]
        current_weights=weights
        if not active:
            active=[i for i in range(3) if allocation[i]<available[i]]
            current_weights=[1,1,1]
            if not active: break
        weight_total=sum(current_weights[i] for i in active)
        if weight_total<=0: break
        exact={i:remaining*current_weights[i]/weight_total for i in active}
        assigned=0
        for i in active:
            take=min(math.floor(exact[i]),available[i]-allocation[i])
            allocation[i]+=take
            assigned+=take
        remaining-=assigned
        if remaining<=0: break
        if assigned==0:
            candidates=[i for i in active if allocation[i]<available[i]]
            if not candidates: break
            candidates.sort(key=lambda i:exact[i]-math.floor(exact[i]),reverse=True)
            for i in candidates:
                if remaining<=0: break
                allocation[i]+=1
                remaining-=1
    return allocation

def calculate_ratio_marches(infantry,cavalry,archers,capacity,marches,infantry_ratio,cavalry_ratio,archer_ratio):
    available=[int(infantry),int(cavalry),int(archers)]
    weights=[int(infantry_ratio),int(cavalry_ratio),int(archer_ratio)]
    total_available=sum(available)
    total_capacity=int(capacity)*int(marches)
    total_to_deploy=min(total_available,total_capacity)
    base=total_to_deploy//marches
    extra=total_to_deploy%marches
    rows=[]
    for idx in range(marches):
        target=base+(1 if idx<extra else 0)
        formation=allocate_by_ratio(target,weights,available)
        available=[available[i]-formation[i] for i in range(3)]
        total=sum(formation)
        rows.append({"March":idx+1,"Infantry":formation[0],"Cavalry":formation[1],"Archers":formation[2],"Total":total,"Free Capacity":capacity-total})
    return {"rows":rows,"deployed":sum(r["Total"] for r in rows),"remaining":{"Infantry":available[0],"Cavalry":available[1],"Archers":available[2]},"capacity":capacity,"total_capacity":total_capacity,"total_available":total_available}

# ================= SWORDLAND ENGINE =================
BUILDINGS = [
    {"name":"Sanctum 1","type":"Sanctum","phase":"Start","first":6000,"per_min":1200,"priority":2},
    {"name":"Sanctum 2","type":"Sanctum","phase":"Start","first":6000,"per_min":1200,"priority":2},
    {"name":"Abbey 1","type":"Abbey","phase":"Start","first":3000,"per_min":600,"priority":3},
    {"name":"Abbey 2","type":"Abbey","phase":"Start","first":3000,"per_min":600,"priority":3},
    {"name":"Abbey 3","type":"Abbey","phase":"Start","first":3000,"per_min":600,"priority":3},
    {"name":"Abbey 4","type":"Abbey","phase":"Start","first":3000,"per_min":600,"priority":3},
    {"name":"Stable","type":"Stable","phase":"Start","first":1200,"per_min":240,"priority":4},
    {"name":"Bell Tower","type":"Bell Tower","phase":"Start","first":1200,"per_min":240,"priority":4},
    {"name":"Swordshrine","type":"Swordshrine","phase":"20 min","first":9000,"per_min":1800,"priority":1},
    {"name":"Mercenary","type":"Mercenary","phase":"20 min","first":1200,"per_min":240,"priority":4},
    {"name":"Reformation","type":"Reformation","phase":"20 min","first":1200,"per_min":240,"priority":4},
]

def make_swordland_plan(players):
    """Greedy power-balanced split into 3 teams, then distribute each team across its objectives."""
    teams=[[],[],[]]
    powers=[0,0,0]
    sorted_players=sorted(players,key=lambda p:p["Power"],reverse=True)
    for player in sorted_players:
        target=min(range(3),key=lambda i:(powers[i],len(teams[i])))
        teams[target].append(player)
        powers[target]+=player["Power"]
    # Give each team three opening buildings (9 opening objectives).
    opening=[b for b in BUILDINGS if b["phase"]=="Start"]
    opening.sort(key=lambda b:(b["priority"],-b["first"]))
    team_buildings={0:[],1:[],2:[]}
    for idx,b in enumerate(opening):
        team_buildings[idx%3].append(b)
    # Unlock phase: add one late building to each team.
    late=[b for b in BUILDINGS if b["phase"]=="20 min"]
    late.sort(key=lambda b:(b["priority"],-b["first"]))
    for idx,b in enumerate(late):
        team_buildings[idx%3].append(b)
    assignments=[]
    for ti in range(3):
        members=sorted(teams[ti],key=lambda p:p["Power"],reverse=True)
        buildings=team_buildings[ti]
        # Strongest available player leads each assigned building; rotate members as joiners.
        for bi,b in enumerate(buildings):
            if not members:
                assignments.append({"Building":b["name"],"Unlock":b["phase"],"Team":f"TEAM {ti+1}","Leader":"UNASSIGNED","Joiners":[],"First Control":b["first"],"Points/min":b["per_min"]})
                continue
            leader=members[bi % len(members)]
            joiners=[p for j,p in enumerate(members) if j!=bi%len(members)]
            assignments.append({"Building":b["name"],"Unlock":b["phase"],"Team":f"TEAM {ti+1}","Leader":leader["Name"],"Joiners":[p["Name"] for p in joiners],"First Control":b["first"],"Points/min":b["per_min"]})
    return teams,powers,assignments

def create_strategy_pdf(teams,powers,assignments):
    # ReportLab is included in standard Streamlit deployments.
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.units import mm
    buffer=BytesIO()
    doc=SimpleDocTemplate(buffer,pagesize=A4,rightMargin=14*mm,leftMargin=14*mm,topMargin=14*mm,bottomMargin=14*mm)
    styles=getSampleStyleSheet()
    title=ParagraphStyle("NCLTitle",parent=styles["Title"],fontName="Helvetica-Bold",fontSize=22,leading=26,alignment=TA_CENTER,textColor=colors.black,spaceAfter=5)
    subtitle=ParagraphStyle("NCLSub",parent=styles["Normal"],fontSize=9,alignment=TA_CENTER,textColor=colors.grey,spaceAfter=14)
    story=[Paragraph("NCL WAR ROOM — SWORDLAND STRATEGY",title),Paragraph("Three-team deployment • Generated "+datetime.now().strftime("%d %b %Y, %H:%M"),subtitle)]
    story.append(Paragraph("<b>Battle plan</b>",styles["Heading2"]))
    story.append(Paragraph("Opening phase: capture the 2 Sanctums, 4 Abbeys, Stable and Bell Tower. Swordshrine, Mercenary and Reformation unlock after 20 minutes. At unlock, redeploy according to the assignments below. Prioritise Swordshrine, then Sanctums, then Abbeys; use small buildings as early points and keep spare/weak marches for undercellars.",styles["BodyText"]))
    story.append(Spacer(1,8))
    story.append(Paragraph("<b>Building value reference</b>",styles["Heading2"]))
    value_data=[["Building","First control","Per minute"],["Swordshrine","9,000","1,800"],["Sanctum","6,000","1,200"],["Abbey","3,000","600"],["Small buildings","1,200","240"]]
    vt=Table(value_data,colWidths=[65*mm,45*mm,45*mm])
    vt.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.black),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.4,colors.grey),("PADDING",(0,0),(-1,-1),6)]))
    story += [vt,Spacer(1,10),Paragraph("<b>Balanced teams</b>",styles["Heading2"])]
    for i,team in enumerate(teams):
        names=", ".join(f'{p["Name"]} ({p["Power"]:,})' for p in team) or "No players entered"
        story.append(Paragraph(f"<b>TEAM {i+1} — {powers[i]:,} total power</b><br/>{names}",styles["BodyText"]))
        story.append(Spacer(1,5))
    story.append(Spacer(1,8))
    story.append(Paragraph("<b>Building leaders and joiners</b>",styles["Heading2"]))
    data=[["Building","Unlock","Team","Leader","Joiners","First","/min"]]
    for a in assignments:
        joiners=", ".join(a["Joiners"]) if a["Joiners"] else "—"
        data.append([a["Building"],a["Unlock"],a["Team"],a["Leader"],joiners,f'{a["First Control"]:,}',f'{a["Points/min"]:,}'])
    table=Table(data,colWidths=[25*mm,18*mm,17*mm,25*mm,48*mm,18*mm,15*mm],repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.black),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.35,colors.grey),("VALIGN",(0,0),(-1,-1),"TOP"),("FONTSIZE",(0,0),(-1,-1),7),("PADDING",(0,0),(-1,-1),4)]))
    story.append(table)
    story.append(Spacer(1,10))
    story.append(Paragraph("<b>Important:</b> Assignments are a draft based on entered player power. Confirm attendance, march availability and actual battlefield conditions before deployment. Each team's members are shown as joiners for its assigned buildings; do not send the same player to multiple simultaneous rallies.",styles["BodyText"]))
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

# ================= WELCOME =================
if st.session_state.page=="Welcome":
    st.markdown('<div class="welcome">WELCOME TO</div>',unsafe_allow_html=True)
    st.markdown('<div class="main-title">NCL WAR ROOM</div>',unsafe_allow_html=True)
    st.markdown('<div class="calligraphy">I am Human</div>',unsafe_allow_html=True)
    st.markdown('<div class="subtitle">ALLIANCE COMMAND CENTRE</div>',unsafe_allow_html=True)
    st.markdown('<div class="hero"><div class="section-title">THE BATTLEFIELD</div></div>',unsafe_allow_html=True)
    _,center,_=st.columns([1,1,1])
    with center:
        if st.button("ENTER WAR ROOM",use_container_width=True): go("Home")

# ================= HOME =================
elif st.session_state.page=="Home":
    st.markdown('<div class="main-title">NCL WAR ROOM</div>',unsafe_allow_html=True)
    st.markdown('<div class="calligraphy">I am Human</div>',unsafe_allow_html=True)
    st.markdown('<div class="subtitle">BATTLEFIELD OPERATIONS</div>',unsafe_allow_html=True)
    st.divider()
    st.markdown("## AVAILABLE OPERATIONS")
    cards=[("BEAR TRAP","Troop Deployment Centre","OPEN BEAR TRAP","Bear Trap"),
           ("RATIO-BASED TROOP FORMATION","Custom Troop Ratio Calculator","OPEN RATIO FORMATION","Ratio Formation"),
           ("SWORDLAND","Three-team battle planner","OPEN SWORDLAND","Swordland"),
           ("EVENT CALENDAR","Kingdom 2080 event schedule","OPEN EVENT CALENDAR","Event Calendar")]
    for title,desc,button,page in cards:
        st.markdown(f'<div class="hero"><div class="section-title">{title}</div><p style="color:#666;">{desc}</p></div>',unsafe_allow_html=True)
        if st.button(button,use_container_width=True,key="home_"+page): go(page)

# ================= BEAR TRAP (PRESERVED LOGIC) =================
elif st.session_state.page=="Bear Trap":
    if st.button("← MAIN MENU"): go("Home")
    st.markdown('<div class="calligraphy">Bear Trap</div>',unsafe_allow_html=True)
    st.markdown('<div class="subtitle">TROOP DEPLOYMENT CENTRE</div>',unsafe_allow_html=True)
    st.divider()
    st.markdown("## MARCH CONFIGURATION")
    st.info("Priority: Archers first → Cavalry second → Up to 1,000 Infantry per march.")
    a,b,c=st.columns(3)
    with a: archers=st.number_input("🏹 ARCHERS",min_value=0,value=0,step=1000,key="bear_archers")
    with b: cavalry=st.number_input("🐎 CAVALRY",min_value=0,value=0,step=1000,key="bear_cavalry")
    with c: infantry=st.number_input("🛡️ INFANTRY",min_value=0,value=0,step=1000,key="bear_infantry")
    d,e=st.columns(2)
    with d: marches=st.number_input("NUMBER OF MARCHES",min_value=1,max_value=20,value=1,step=1,key="bear_marches")
    with e: capacity=st.number_input("CUSTOM MARCH CAPACITY",min_value=1000,max_value=500000,value=95000,step=1000,key="bear_capacity")
    st.divider()
    total=archers+cavalry+infantry
    x,y=st.columns(2); x.metric("TOTAL TROOPS",f"{total:,}"); y.metric("TOTAL MARCH CAPACITY",f"{marches*capacity:,}")
    if st.button("CALCULATE MARCHES",use_container_width=True):
        count=int(marches); cap=int(capacity)
        aa,al=distribute_evenly(int(archers),[cap]*count)
        room=[cap-aa[i] for i in range(count)]
        ca,cl=distribute_evenly(int(cavalry),room)
        room=[room[i]-ca[i] for i in range(count)]
        ia=[0]*count; il=int(infantry)
        for i in range(count):
            take=min(1000,room[i],il); ia[i]=take; il-=take
        rows=[]
        for i in range(count):
            total_row=aa[i]+ca[i]+ia[i]
            rows.append({"March":i+1,"Archers":aa[i],"Cavalry":ca[i],"Infantry":ia[i],"Total":total_row,"Free Capacity":cap-total_row})
        st.session_state.bear_result={"rows":rows,"deployed":sum(r["Total"] for r in rows),"remaining":{"Archers":al,"Cavalry":cl,"Infantry":il},"capacity":cap}
    result=st.session_state.bear_result
    if result:
        st.divider(); st.markdown("## YOUR MARCH FORMATION")
        for row in result["rows"]:
            st.markdown(f"### MARCH {row['March']}")
            st.progress(row["Total"]/result["capacity"])
            st.metric("TOTAL TROOPS",f"{row['Total']:,}")
            c1,c2,c3=st.columns(3)
            c1.metric("ARCHERS",f"{row['Archers']:,}"); c2.metric("CAVALRY",f"{row['Cavalry']:,}"); c3.metric("INFANTRY",f"{row['Infantry']:,}")
            st.caption(f"Free capacity: {row['Free Capacity']:,}"); st.divider()
        st.markdown("## FINAL SUMMARY")
        s1,s2=st.columns(2); s1.metric("TOTAL DEPLOYED",f"{result['deployed']:,}"); s2.metric("TOTAL REMAINING",f"{sum(result['remaining'].values()):,}")
        r1,r2,r3=st.columns(3); r1.metric("ARCHERS LEFT",f"{result['remaining']['Archers']:,}"); r2.metric("CAVALRY LEFT",f"{result['remaining']['Cavalry']:,}"); r3.metric("INFANTRY LEFT",f"{result['remaining']['Infantry']:,}")
        st.dataframe(pd.DataFrame(result["rows"]),use_container_width=True,hide_index=True)
        st.success("FORMATION CALCULATED")
    st.divider(); st.caption("NCL WAR ROOM • ALLIANCE OPERATIONS")

# ================= RATIO FORMATION (PRESERVED LOGIC) =================
elif st.session_state.page=="Ratio Formation":
    if st.button("← MAIN MENU"): go("Home")
    st.markdown('<div class="calligraphy">Ratio Formation</div>',unsafe_allow_html=True)
    st.markdown('<div class="subtitle">CUSTOM TROOP FORMATION CENTRE</div>',unsafe_allow_html=True)
    st.divider(); st.markdown("## 1. YOUR AVAILABLE TROOPS")
    st.caption("Enter your total troop inventory, just like Bear Trap.")
    a,b,c=st.columns(3)
    with a: archers=st.number_input("🏹 TOTAL ARCHERS",min_value=0,value=0,step=1000,key="ratio_available_archers")
    with b: cavalry=st.number_input("🐎 TOTAL CAVALRY",min_value=0,value=0,step=1000,key="ratio_available_cavalry")
    with c: infantry=st.number_input("🛡️ TOTAL INFANTRY",min_value=0,value=0,step=1000,key="ratio_available_infantry")
    total_troops=int(archers+cavalry+infantry); st.metric("TOTAL AVAILABLE TROOPS",f"{total_troops:,}")
    st.divider(); st.markdown("## 2. CUSTOM MARCH SETTINGS")
    a,b=st.columns(2)
    with a: capacity=st.number_input("CUSTOM MARCH CAPACITY",min_value=1,max_value=500000,value=95000,step=1000,key="ratio_capacity")
    with b: marches=st.number_input("NUMBER OF MARCHES",min_value=1,max_value=20,value=1,step=1,key="ratio_marches")
    st.metric("TOTAL MARCH CAPACITY",f"{int(capacity)*int(marches):,}")
    st.divider(); st.markdown("## 3. CUSTOM TROOP RATIO")
    st.info("Set any ratio you want. If one troop type runs short, its share will be redistributed among the other available troops.")
    a,b,c=st.columns(3)
    with a: infantry_ratio=st.number_input("🛡️ INFANTRY RATIO",min_value=0,max_value=10000,value=10,step=1,key="ratio_infantry")
    with b: cavalry_ratio=st.number_input("🐎 CAVALRY RATIO",min_value=0,max_value=10000,value=20,step=1,key="ratio_cavalry")
    with c: archer_ratio=st.number_input("🏹 ARCHER RATIO",min_value=0,max_value=10000,value=70,step=1,key="ratio_archers")
    total_ratio=infantry_ratio+cavalry_ratio+archer_ratio; st.caption(f"Combined ratio: {total_ratio}")
    st.divider()
    if st.button("CALCULATE TROOP FORMATION",use_container_width=True):
        if total_ratio<=0: st.session_state.ratio_result=None; st.error("Please enter at least one positive ratio.")
        elif total_troops<=0: st.session_state.ratio_result=None; st.error("Please enter your available troops.")
        else: st.session_state.ratio_result=calculate_ratio_marches(int(infantry),int(cavalry),int(archers),int(capacity),int(marches),int(infantry_ratio),int(cavalry_ratio),int(archer_ratio))
    result=st.session_state.ratio_result
    if result:
        st.divider(); st.markdown("## YOUR MARCH FORMATION")
        st.metric("TOTAL DEPLOYED",f"{result['deployed']:,}")
        st.caption(f"Available troops: {result['total_available']:,} • Total march capacity: {result['total_capacity']:,}")
        for row in result["rows"]:
            st.markdown(f"### MARCH {row['March']}"); st.progress(row["Total"]/result["capacity"]); st.metric("TOTAL TROOPS",f"{row['Total']:,}")
            c1,c2,c3=st.columns(3); c1.metric("🛡️ INFANTRY",f"{row['Infantry']:,}"); c2.metric("🐎 CAVALRY",f"{row['Cavalry']:,}"); c3.metric("🏹 ARCHERS",f"{row['Archers']:,}")
            st.caption(f"Free capacity: {row['Free Capacity']:,}"); st.divider()
        st.markdown("## FINAL SUMMARY")
        s1,s2=st.columns(2); s1.metric("TOTAL DEPLOYED",f"{result['deployed']:,}"); s2.metric("TOTAL REMAINING",f"{sum(result['remaining'].values()):,}")
        r1,r2,r3=st.columns(3); r1.metric("INFANTRY LEFT",f"{result['remaining']['Infantry']:,}"); r2.metric("CAVALRY LEFT",f"{result['remaining']['Cavalry']:,}"); r3.metric("ARCHERS LEFT",f"{result['remaining']['Archers']:,}")
        st.markdown("### COMPLETE FORMATION"); st.dataframe(pd.DataFrame(result["rows"]),use_container_width=True,hide_index=True)
        if result["deployed"]<result["total_available"]: st.info("Some troops remain because total march capacity is lower than available troops.")
        st.success("RATIO FORMATION CALCULATED")
    st.divider(); st.caption("NCL WAR ROOM • ALLIANCE OPERATIONS")

# ================= EVENT CALENDAR =================
elif st.session_state.page=="Event Calendar":
    if st.button("← MAIN MENU"):
        go("Home")

    # Calendar-only styling: the rest of NCL WAR ROOM keeps its monochrome theme.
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

    st.markdown('<div class="calligraphy">Event Calendar</div>',unsafe_allow_html=True)
    st.markdown('<div class="subtitle">KINGDOM 2080 • KINGSHOT EVENT TIMELINE</div>',unsafe_allow_html=True)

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
        ["All Events", "Battle Events", "Alliance Events", "Growth & Special Events"],
        key="event_calendar_category"
    )

    today = datetime.utcnow().date()
    monday = today.fromordinal(today.toordinal() - today.weekday())
    day_labels = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    week_html = '<div class="ks-week">'
    for i, label in enumerate(day_labels):
        d = monday.fromordinal(monday.toordinal() + i)
        cls = "ks-day today" if d == today else "ks-day"
        week_html += f'<div class="{cls}">{label}<b>{d.day}</b></div>'
    week_html += '</div>'

    st.markdown('<div class="ks-calendar"><div class="ks-topline"><div class="ks-brand">NCL <span>WAR ROOM</span></div><div class="ks-meta">KINGDOM 2080 • EVENT TIMELINE</div></div>' + week_html, unsafe_allow_html=True)

    groups_to_show = event_groups.items() if category == "All Events" else [(category, event_groups[category])]
    for group_name, events in groups_to_show:
        st.markdown(f'<div class="ks-group">{group_name}<small>{len(events)} EVENTS</small></div>', unsafe_allow_html=True)
        for icon, event_name, color, width in events:
            st.markdown(
                f'<div class="ks-event">'
                f'<div class="ks-event-head"><span class="ks-event-icon">{icon}</span>{event_name}<span class="ks-status">SCHEDULE PENDING</span></div>'
                f'<div class="ks-timing">Dates and countdown will appear when the <strong>Kingdom 2080 schedule</strong> is connected.</div>'
                f'<div class="ks-bar-track"><div class="ks-bar" style="width:{width}%;background:{color};">{event_name}</div></div>'
                f'</div>',
                unsafe_allow_html=True
            )
    st.markdown('<div class="ks-note">Colour key: gold = battle events • green = alliance events • blue = growth and special events. Event bars are visual styling only; they do not represent confirmed event dates or durations yet.</div></div>', unsafe_allow_html=True)
    st.caption("NCL WAR ROOM • KINGDOM 2080 • Confirm event dates in-game until schedule data is connected.")

# ================= SWORDLAND =================
elif st.session_state.page=="Swordland":
    if st.button("← MAIN MENU"): go("Home")
    st.markdown('<div class="calligraphy">Swordland</div>',unsafe_allow_html=True)
    st.markdown('<div class="subtitle">THREE-TEAM BATTLE PLANNER</div>',unsafe_allow_html=True)
    st.divider()
    st.markdown("## BATTLEFIELD OBJECTIVES")
    st.caption("11 buildings • 8 available at the start • 3 unlock after 20 minutes.")
    building_df=pd.DataFrame([{"Building":b["name"],"Unlock":b["phase"],"First control":f'{b["first"]:,}',"Points/min":f'{b["per_min"]:,}'} for b in BUILDINGS])
    st.dataframe(building_df,use_container_width=True,hide_index=True)
    st.info("Priority: Swordshrine (9,000 + 1,800/min) → Sanctums (6,000 + 1,200/min) → Abbeys (3,000 + 600/min) → small buildings (1,200 + 240/min). Swordshrine, Mercenary and Reformation unlock at 20 minutes. Undercellars are side work for spare marches.")
    st.divider()
    st.markdown("## 1. ADD YOUR PLAYERS")
    st.write("Upload Swordland roster screenshots for reference, then enter the names and power below. This version does not automatically read text from screenshots yet.")
    uploads=st.file_uploader("UPLOAD PLAYER SCREENSHOTS",type=["png","jpg","jpeg"],accept_multiple_files=True,key="swordland_uploads")
    if uploads:
        st.success(f"{len(uploads)} screenshot(s) uploaded for this session.")
        with st.expander("View uploaded screenshots"):
            for file in uploads:
                st.image(file,caption=file.name,use_container_width=True)
    st.caption("Manual entry format: one player per line — Name,Power. Example: Ace,79500000")
    roster_text=st.text_area("PLAYER ROSTER",height=180,placeholder="Ace,79500000\nChris,27500000\nArtic,50800000",key="swordland_roster")
    if st.button("LOAD PLAYER ROSTER",use_container_width=True):
        parsed=[]; errors=[]
        for line_no,line in enumerate(roster_text.splitlines(),start=1):
            line=line.strip()
            if not line: continue
            parts=[x.strip() for x in line.rsplit(",",1)]
            if len(parts)!=2:
                errors.append(f"Line {line_no}: use Name,Power")
                continue
            name=parts[0]
            try: power=int(parts[1].replace(",","").replace(" ",""))
            except ValueError:
                errors.append(f"Line {line_no}: power must be a number")
                continue
            if not name or power<0: errors.append(f"Line {line_no}: invalid name or power")
            else: parsed.append({"Name":name,"Power":power})
        if errors:
            for error in errors: st.error(error)
        elif len(parsed)<3:
            st.error("Enter at least 3 players to create 3 teams.")
        elif len({p["Name"].lower() for p in parsed})!=len(parsed):
            st.error("Player names must be unique.")
        else:
            st.session_state.swordland_players=parsed
            st.session_state.swordland_result=None
            st.success(f"{len(parsed)} players loaded.")
    players=st.session_state.swordland_players
    if players:
        st.markdown("### LOADED ROSTER")
        st.metric("PLAYERS",len(players))
        st.dataframe(pd.DataFrame(players).sort_values("Power",ascending=False),use_container_width=True,hide_index=True)
        if st.button("CLEAR ROSTER",key="clear_sword_roster"):
            st.session_state.swordland_players=[]; st.session_state.swordland_result=None; st.rerun()
        st.divider()
        st.markdown("## 2. BALANCE THREE TEAMS")
        st.caption("The strongest players are distributed one by one to the currently lowest-power team.")
        if st.button("GENERATE SWORDLAND STRATEGY",use_container_width=True):
            st.session_state.swordland_result=make_swordland_plan(players)
        result=st.session_state.swordland_result
        if result:
            teams,powers,assignments=result
            st.markdown("## TEAM POWER BALANCE")
            cols=st.columns(3)
            for i,col in enumerate(cols):
                col.metric(f"TEAM {i+1}",f"{powers[i]:,}",f"{len(teams[i])} players")
                names=", ".join(p["Name"] for p in teams[i])
                col.caption(names if names else "No players")
            spread=max(powers)-min(powers)
            st.caption(f"Power difference between strongest and weakest team: {spread:,}")
            st.divider()
            st.markdown("## 3. BUILDING LEADERS & JOINERS")
            for assignment in sorted(assignments,key=lambda a:next(b["priority"] for b in BUILDINGS if b["name"]==a["Building"])):
                with st.expander(f'{assignment["Building"]}  •  {assignment["Team"]}  •  {assignment["Unlock"]}',expanded=True):
                    c1,c2=st.columns(2)
                    c1.metric("LEADER",assignment["Leader"])
                    c2.metric("JOINERS",len(assignment["Joiners"]))
                    st.write(", ".join(assignment["Joiners"]) if assignment["Joiners"] else "No joiners assigned")
                    st.caption(f'First control: {assignment["First Control"]:,} • Holding: {assignment["Points/min"]:,} points/min')
            st.divider()
            st.markdown("## 4. DOWNLOAD YOUR STRATEGY")
            try:
                pdf=create_strategy_pdf(teams,powers,assignments)
                st.download_button("DOWNLOAD SWORDLAND STRATEGY PDF",data=pdf,file_name="NCL_Swordland_Strategy.pdf",mime="application/pdf",use_container_width=True)
            except Exception as exc:
                st.error(f"PDF generation failed: {exc}")
            st.caption("Review attendance and avoid assigning one player to multiple simultaneous rallies. Team/building assignments are a planning draft.")
    else:
        st.info("Add at least 3 players above to unlock team balancing and the strategy PDF.")
    st.divider(); st.caption("NCL WAR ROOM • ALLIANCE OPERATIONS")
