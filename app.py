
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="NCL WAR ROOM",
    page_icon="⚔️",
    layout="wide",
)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
:root { color-scheme: dark; }
.stApp { background: #0b0d12; color: #edf0f5; }
.block-container {
    max-width: 1180px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}
h1,h2,h3 { color: #f4f0e6 !important; }
p,label,span { color: #d7dbe3; }
.ncl-kicker {
    color:#c9a45c;
    font-size:.78rem;
    letter-spacing:3px;
    font-weight:800;
}
div.stButton > button {
    border-radius:11px;
    border:1px solid #806b3e;
    background:#c6a45d;
    color:#111318;
    font-weight:800;
    min-height:2.7rem;
}
div[data-testid="stMetric"] {
    background:#141821;
    border:1px solid #2b303b;
    padding:12px;
    border-radius:13px;
}
</style>
""", unsafe_allow_html=True)


def header(title, subtitle=""):
    st.markdown(
        '<div class="ncl-kicker">NCL ALLIANCE • COMMAND CENTRE</div>',
        unsafe_allow_html=True
    )
    st.title(title)
    if subtitle:
        st.caption(subtitle)


def back_button():
    pass


# ---------------- BEAR HUNT ----------------

header("🐻 Bear Hunt March Builder",
       "NCL WAR ROOM • Bear Trap")

st.markdown("---")

st.info("Bear Trap calculator")

c1,c2,c3=st.columns(3)

with c1:
    archers=st.number_input("Total archers",min_value=0,step=1000,value=0,key="bear_archers_v3")

with c2:
    cavalry=st.number_input("Total cavalry",min_value=0,step=1000,value=0,key="bear_cavalry_v3")

with c3:
    infantry=st.number_input("Total infantry",min_value=0,step=1000,value=0,key="bear_infantry_v3")

marches=st.number_input("Number of marches",min_value=1,max_value=20,value=1,step=1,key="bear_marches_v3")

capacity=95000

st.metric("Maximum capacity per march",f"{capacity:,}")

if st.button("CALCULATE MARCHES",type="primary",use_container_width=True):
    remaining={"Archers":int(archers),"Cavalry":int(cavalry),"Infantry":int(infantry)}
    rows=[]

    for i in range(int(marches)):
        room=capacity
        row={"March":i+1}

        for troop in ("Archers","Cavalry","Infantry"):
            take=min(remaining[troop],room)
            row[troop]=take
            remaining[troop]-=take
            room-=take

        row["Total"]=capacity-room
        row["Free capacity"]=room
        rows.append(row)

    deployed=sum(r["Total"] for r in rows)

    st.session_state.bear_result_v3={
        "rows":rows,
        "deployed":deployed,
        "leftover":sum(remaining.values()),
        "remaining":remaining,
        "capacity":capacity*int(marches)
    }

result=st.session_state.get("bear_result_v3")

if result:
    st.subheader("Your march setup")

    st.dataframe(
        pd.DataFrame(result["rows"]),
        use_container_width=True,
        hide_index=True
    )

    a,b,c=st.columns(3)

    a.metric("Troops deployed",f"{result['deployed']:,}")
    b.metric("Troops remaining",f"{result['leftover']:,}")
    c.metric("Combined capacity",f"{result['capacity']:,}")

    st.caption(
        "Remaining by type: "+
        " • ".join(
            f"{k}: {v:,}"
            for k,v in result["remaining"].items()
        )
    )

    if all(r["Total"]<=95000 for r in result["rows"]):
        st.success("Capacity check passed — every march is within 95,000.")
    else:
        st.error("Capacity check failed. Please report this calculation issue.")

st.markdown("---")
st.caption("NCL WAR ROOM • Bear Trap Only")
