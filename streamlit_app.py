import streamlit as st
import random
import time
import uuid

st.set_page_config(page_title="2-Player Number Guess", page_icon="🎯", layout="wide")

st.markdown("""
<style>
[data-testid="stAppViewContainer"] {
    background: linear-gradient(-45deg, #0f0c29, #302b63, #24243e, #1a1a2e);
    background-size: 400% 400%;
    animation: gradientBG 15s ease infinite;
    color: #ffffff;
}
@keyframes gradientBG {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
[data-testid="stHeader"] { background: rgba(0, 0, 0, 0); }
[data-testid="column"] {
    background: rgba(255, 255, 255, 0.06);
    backdrop-filter: blur(12px);
    border-radius: 20px;
    padding: 20px !important;
    border: 1px solid rgba(255, 255, 255, 0.15);
}
div.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #ff007f 0%, #7928ca 100%);
    color: white;
    border: none;
    border-radius: 12px;
    font-weight: bold;
}
.balance-banner {
    background: rgba(0, 242, 254, 0.15);
    border-left: 4px solid #00f2fe;
    padding: 12px 16px;
    border-radius: 10px;
    font-size: 1.1rem;
}
.lb-row {
    background: rgba(255, 255, 255, 0.08);
    padding: 8px 12px;
    border-radius: 8px;
    margin-bottom: 6px;
    display: flex;
    justify-content: space-between;
}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_shared():
    return {"leaderboard": {}, "active_users": {}}

shared = get_shared()

defaults = {
    "session_id": str(uuid.uuid4()),
    "username": None,
    "points": 10000,
    "game_active": False,
    "secret_number": None,
    "tries_left": 0,
    "max_range": 50,
    "reward": 3000,
    "mode": "Easy",
    "history": list(),
    "admin_unlocked": False,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

now = time.time()
display_name = st.session_state.username or "Guest"
shared["active_users"][st.session_state.session_id] = {"name": display_name, "last_seen": now}
for sid in list(shared["active_users"].keys()):
    if now - shared["active_users"][sid]["last_seen"] > 180:
        del shared["active_users"][sid]

top_left, top_right = st.columns([4, 1])
with top_left:
    st.markdown("# 🎯 2-Player Number Guess")
    st.markdown(f'<div class="balance-banner">👤 Player: <b>{display_name}</b> &nbsp;|&nbsp; 💰 Balance: <b>{st.session_state.points:,} pts</b></div>', unsafe_allow_html=True)

with top_right:
    with st.popover(f"🟢 Online: {len(shared['active_users'])}", use_container_width=True):
        st.markdown("### 🔐 Admin View")
        if not st.session_state.admin_unlocked:
            pwd = st.text_input("Enter Password", type="password")
            if st.button("Unlock", use_container_width=True):
                if pwd == "Bumrah13!":
                    st.session_state.admin_unlocked = True
                    st.rerun()
                else:
                    st.error("Wrong password!")
        else:
            st.success("Unlocked!")
            for info in shared["active_users"].values():
                st.write(f"• {info['name']}")
            if st.button("Lock Box", use_container_width=True):
                st.session_state.admin_unlocked = False
                st.rerun()

st.write("")
game_col, side_col = st.columns([2, 1], gap="large")

with side_col:
    st.subheader("📝 Sign Up (+5,000 pts)")
    if st.session_state.username is None:
        new_user = st.text_input("Choose a username", max_chars=20)
        if st.button("Sign Up & Claim 5,000 Pts", type="primary", use_container_width=True):
            clean = new_user.strip()
            if not clean or clean.lower() == "guest":
                st.warning("Enter a valid username.")
            elif clean in shared["leaderboard"]:
                st.error("Username already taken!")
            else:
                st.session_state.username = clean
                st.session_state.points += 5000
                shared["leaderboard"][clean] = st.session_state.points
                st.rerun()
    else:
        st.success(f"✅ Signed in as **{st.session_state.username}**")

    st.divider()
    st.subheader("🏆 Live Leaderboard")
    if st.button("🔄 Refresh", use_container_width=True):
        st.rerun()
    if shared["leaderboard"]:
        for rank, (p, s) in enumerate(sorted(shared["leaderboard"].items(), key=lambda x: x[1], reverse=True), 1):
            st.markdown(f'<div class="lb-row"><span><b>#{rank} {p}</b></span><span><b>{s:,} pts</b></span></div>', unsafe_allow_html=True)
    else:
        st.caption("Sign up above to get on the board!")

with game_col:
    if not st.session_state.game_active:
        st.subheader("🎮 Start a New 2-Player Round")
        st.caption("🎟️ Entry fee: **1,000 points** per game")
        mode_choice = st.radio("Select Difficulty:", [
            "🟢 Easy (1–50 | 10 tries | Win +3,000 pts)",
            "🟡 Medium (1–100 | 7 tries | Win +6,000 pts)",
            "🔴 Hard (1–200 | 5 tries | Win +9,000 pts)"
        ])
        modes = {
            "Easy": (50, 10, 3000),
            "Medium": (100, 7, 6000),
            "Hard": (200, 5, 9000)
        }
        sel = "Easy" if "Easy" in mode_choice else ("Medium" if "Medium" in mode_choice else "Hard")
        max_num, tries, prize = modes[sel]

        secret_input = st.text_input(f"🤫 Player 1: Secret number (1 to {max_num})", type="password")
        c1, c2 = st.columns(2)
        start_custom = c1.button("🚀 Start Game (1,000 pts)", type="primary", use_container_width=True)
        start_random = c2.button("🎲 Random Number (1,000 pts)", use_container_width=True)

        if start_custom or start_random:
            if st.session_state.points < 1000:
                st.error("Not enough points!")
            else:
                num = random.randint(1, max_num) if start_random else (int(secret_input) if secret_input.isdigit() and 1 <= int(secret_input) <= max_num else None)
                if num is None:
                    st.error(f"Enter a whole number between 1 and {max_num}.")
                else:
                    st.session_state.points -= 1000
                    if st.session_state.username:
                        shared["leaderboard"][st.session_state.username] = st.session_state.points
                    st.session_state.secret_number = num
                    st.session_state.max_range = max_num
                    st.session_state.tries_left = tries
                    st.session_state.reward = prize
                    st.session_state.mode = sel
                    st.session_state.history = list()
                    st.session_state.game_active = True
                    st.rerun()
    else:
        st.subheader(f"🕵️ Player 2's Turn — {st.session_state.mode} (1–{st.session_state.max_range})")
        st.metric("❤️ Tries Remaining", st.session_state.tries_left)
        guess = st.number_input("Your guess:", min_value=1, max_value=st.session_state.max_range, step=1)
        if st.button("🎯 Submit Guess", type="primary", use_container_width=True):
            st.session_state.tries_left -= 1
            if guess == st.session_state.secret_number:
                st.session_state.points += st.session_state.reward
                if st.session_state.username:
                    shared["leaderboard"][st.session_state.username] = st.session_state.points
                st.session_state.game_active = False
                st.balloons()
                st.success(f"🎉 CORRECT! The number was {st.session_state.secret_number}! Won +{st.session_state.reward:,} pts!")
                if st.button("Play Again", type="primary"):
                    st.rerun()
            elif st.session_state.tries_left <= 0:
                st.session_state.game_active = False
                st.error(f"💀 Out of tries! The number was {st.session_state.secret_number}.")
                if st.button("Try Again", type="primary"):
                    st.rerun()
            else:
                hint = "⬆️ Higher!" if guess < st.session_state.secret_number else "⬇️ Lower!"
                st.session_state.history.append(f"Guessed {guess} → {hint}")
                st.rerun()

        for item in reversed(st.session_state.history):
            st.write(item)
