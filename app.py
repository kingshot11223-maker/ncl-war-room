
import streamlit as st

st.set_page_config(
    page_title="NCL WAR ROOM",
    page_icon="⚔️",
    layout="wide"
)

# ---------- SESSION ----------
if "page" not in st.session_state:
    st.session_state.page = "Welcome"

# ---------- STYLE ----------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(160deg, #101820, #243746, #111820);
    color: white;
}
.welcome-box {
    text-align: center;
    padding: 55px 20px;
    border: 1px solid #b58a45;
    border-radius: 18px;
    background: rgba(0,0,0,0.45);
    margin-top: 25px;
}
.welcome-title {
    font-size: 38px;
    font-weight: 900;
    color: #e8bd70;
}
.welcome-subtitle {
    font-size: 17px;
    color: #dddddd;
}
.battlefield {
    padding: 35px 20px;
    border: 1px solid #b58a45;
    border-radius: 15px;
    background: linear-gradient(90deg, #18232b, #35404a);
    text-align: center;
}
.battlefield h1 {
    color: #e8bd70;
    font-size: 38px;
}
</style>
""", unsafe_allow_html=True)


# ---------- WELCOME PAGE ----------
if st.session_state.page == "Welcome":

    st.markdown('<div class="welcome-box">', unsafe_allow_html=True)

    # Replace this URL with a Kingshot logo image URL you are allowed to use.
    st.image(
        "https://placehold.co/600x180/17212b/e8bd70?text=KINGSHOT",
        use_container_width=True
    )

    st.markdown(
        '<div class="welcome-title">WELCOME TO NCL WAR ROOM</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="welcome-subtitle">'
        'Your Alliance Battle Command Centre'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")
    st.write(
        "Welcome, warrior! Prepare for battle, organise your troops, "
        "and coordinate with your alliance."
    )

    st.info("I am an AI assistant, not a human. Your War Room is ready!")

    if st.button("⚔️ ENTER WAR ROOM", use_container_width=True):
        st.session_state.page = "Home"
        st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)


# ---------- MAIN BATTLEFIELD PAGE ----------
elif st.session_state.page == "Home":

    st.markdown("""
    <div class="battlefield">
        <h1>⚔️ NCL WAR ROOM ⚔️</h1>
        <p>ALLIANCE BATTLE COMMAND CENTRE</p>
        <p>Plan • Prepare • Conquer</p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.subheader("🏰 BATTLEFIELD")

    st.markdown("### 🐻 BEAR TRAP")

    st.write(
        "Prepare your troop marches with the Bear Trap March Builder."
    )

    if st.button("OPEN BEAR TRAP", type="primary",
                 use_container_width=True):
        st.session_state.page = "Bear Hunt"
        st.rerun()


# ---------- EXISTING BEAR TRAP ----------
elif st.session_state.page == "Bear Hunt":

    # KEEP YOUR ORIGINAL BEAR TRAP CODE HERE.
    # Do not change its calculations, design or inputs.
    pass
