import streamlit as st
import random
import time
import uuid

st.set_page_config(page_title="2-Player Number Guess", page_icon="🎯", layout="wide")

# --- SHARED SERVER STATE (Live across all players online) ---
@st.cache_resource
def get_shared_state():
    return {
        "leaderboard": {},   # {username: points}
        "active_users": {}   # {session_id: {"name": str, "last_seen": float}}
    }

shared = get_shared_state()

# --- INITIALIZE PLAYER SESSION ---
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "username" not in st.session_state:
    st.session_state.username = None
if "points" not in st.session_state:
    st.session_state.points = 10000
if "game_active" not in st.session_state:
    st.session_state.game_active = False
if "secret_number" not in st.session_state:
    st.session_state.secret_number = None
if "tries_left" not in st.session_state:
    st.session_state.tries_left = 0
if "max_range" not in st.session_state:
    st.session_state.max_range = 50
if "reward" not in st.session_state:
    st.session_state.reward = 3000
if "mode" not in st.session_state:
    st.session_state.mode = "Easy"
if "history" not in st.session_state:
    st.session_state.history = []
if "admin_unlocked" not in st.session_state:
    st.session_state.admin_unlocked = False

# --- TRACK ONLINE USERS (Active within last 3 minutes) ---
now = time.time()
display_name = st.session_state.username if st.session_state.username else "Guest"
shared["active_users"][st.session_state.session_id] = {
    "name": display_name,
    "last_seen": now
}

# Remove inactive sessions older than 180 seconds
expired = [sid for sid, info in shared["active_users"].items() if now - info["last_seen"] > 180]
for sid in expired:
    del shared["active_users"][sid]

online_count = len(shared["active_users"])

# --- TOP BAR & CORNER ONLINE BOX ---
top_left, top_right = st.columns([4, 1])

with top_left:
    st.title("🎯 2-Player Number Guess")
    st.caption(f"Playing as: **{display_name}** | Balance: **{st.session_state.points:,} pts**")

with top_right:
    with st.popover(f"🟢 Online: {online_count}"):
        st.markdown("### Admin View")
        if not st.session_state.admin_unlocked:
            pwd = st.text_input("Enter Password", type="password", key="admin_pwd")
            if st.button("Unlock", use_container_width=True):
                if pwd == "Bumrah13!":
                    st.session_state.admin_unlocked = True
                    st.rerun()
                else:
                    st.error("Wrong password!")
        else:
            st.success("Unlocked!")
            st.write("**Currently Online:**")
            for info in shared["active_users"].values():
                st.write(f"• {info['name']}")
            if st.button("Lock Box"):
                st.session_state.admin_unlocked = False
                st.rerun()

st.divider()

# --- MAIN LAYOUT ---
game_col, side_col = st.columns([2, 1])

# --- SIDEBAR / RIGHT COLUMN: SIGN UP & LIVE LEADERBOARD ---
with side_col:
    st.subheader("📝 Sign Up (+5,000 pts)")
    if st.session_state.username is None:
        new_user = st.text_input("Choose a username", max_chars=20)
        if st.button("Sign Up & Claim 5,000 Pts", type="primary", use_container_width=True):
            clean_name = new_user.strip()
            if not clean_name:
                st.warning("Please enter a username.")
            elif clean_name.lower() == "guest":
                st.warning("You cannot use 'Guest' as a username.")
            elif clean_name in shared["leaderboard"]:
                st.error("That username is already taken!")
            else:
                st.session_state.username = clean_name
                st.session_state.points += 5000
                shared["leaderboard"][clean_name] = st.session_state.points
                shared["active_users"][st.session_state.session_id]["name"] = clean_name
                st.success(f"Welcome {clean_name}! +5,000 pts added!")
                st.rerun()
    else:
        st.info(f"Signed in as **{st.session_state.username}**")

    st.divider()
    st.subheader("🏆 Live Leaderboard")
    if st.button("🔄 Refresh Live Data", use_container_width=True):
        st.rerun()

    if shared["leaderboard"]:
        sorted_lb = sorted(shared["leaderboard"].items(), key=lambda x: x[1], reverse=True)
        for rank, (player, score) in enumerate(sorted_lb, start=1):
            medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"#{rank}"
            st.write(f"**{medal} {player}** — {score:,} pts")
    else:
        st.caption("No signed-up players yet. Sign up above to get on the board!")

# --- LEFT COLUMN: 2-PLAYER GAME AREA ---
with game_col:
    if not st.session_state.game_active:
        st.subheader("🎮 Start a New 2-Player Round")
        st.write("Entry fee: **1,000 points** per game.")

        mode_choice = st.radio(
            "Select Difficulty Mode:",
            [
                "Easy (1–50 | 10 tries | Win +3,000 pts)",
                "Medium (1–100 | 7 tries | Win +6,000 pts)",
                "Hard (1–200 | 5 tries | Win +9,000 pts)"
            ]
        )

        if "Easy" in mode_choice:
            selected_mode, max_num, tries, prize = "Easy", 50, 10, 3000
        elif "Medium" in mode_choice:
            selected_mode, max_num, tries, prize = "Medium", 100, 7, 6000
        else:
            selected_mode, max_num, tries, prize = "Hard", 200, 5, 9000

        secret_input = st.text_input(
            f"Player 1: Enter a secret number between 1 and {max_num} (hidden while typing)",
            type="password"
        )

        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            start_custom = st.button("Start Game (Pay 1,000 pts)", type="primary", use_container_width=True)
        with col_btn2:
            start_random = st.button("Pick Random Number for P1 (Pay 1,000 pts)", use_container_width=True)

        if start_custom or start_random:
            if st.session_state.points < 1000:
                st.error("Not enough points! Sign up for +5,000 bonus points if you haven't yet.")
            else:
                valid_num = None
                if start_random:
                    valid_num = random.randint(1, max_num)
                else:
                    if secret_input.isdigit() and 1 <= int(secret_input) <= max_num:
                        valid_num = int(secret_input)
                    else:
                        st.error(f"Player 1 must enter a whole number between 1 and {max_num}.")

                if valid_num is not None:
                    st.session_state.points -= 1000
                    if st.session_state.username:
                        shared["leaderboard"][st.session_state.username] = st.session_state.points

                    st.session_state.secret_number = valid_num
                    st.session_state.max_range = max_num
                    st.session_state.tries_left = tries
                    st.session_state.reward = prize
                    st.session_state.mode = selected_mode
                    st.session_state.history = []
                    st.session_state.game_active = True
                    st.rerun()

    else:
        st.subheader(f"🕵️ Player 2's Turn — {st.session_state.mode} Mode (1–{st.session_state.max_range})")
        st.metric("Tries Remaining", st.session_state.tries_left)

        guess = st.number_input(
            f"Enter your guess (1 to {st.session_state.max_range}):",
            min_value=1,
            max_value=st.session_state.max_range,
            step=1
        )

        if st.button("Submit Guess", type="primary"):
            st.session_state.tries_left -= 1

            if guess == st.session_state.secret_number:
                st.session_state.points += st.session_state.reward
                if st.session_state.username:
                    shared["leaderboard"][st.session_state.username] = st.session_state.points
                st.session_state.game_active = False
                st.balloons()
                st.success(f"🎉 CORRECT! The number was **{st.session_state.secret_number}**! You won **+{st.session_state.reward:,} points**!")
                if st.button("Play Again"):
                    st.rerun()

            elif st.session_state.tries_left <= 0:
                st.session_state.game_active = False
                st.error(f"💀 Out of tries! The secret number was **{st.session_state.secret_number}**.")
                if st.button("Try Again"):
                    st.rerun()

            else:
                hint = "⬆️ Higher!" if guess < st.session_state.secret_number else "⬇️ Lower!"
                st.session_state.history.append(f"Guessed **{guess}** → {hint}")
                st.rerun()

        if st.session_state.history:
            st.write("### Previous Guesses:")
            for item in reversed(st.session_state.history):
                st.write(item)
