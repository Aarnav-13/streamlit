import streamlit as st
import random
import time
import uuid

st.set_page_config(page_title="2-Player Number Guess", page_icon="🎯", layout="wide")

@st.cache_resource
def get_shared():
    return {"leaderboard": {}, "active_users": {}}

shared = get_shared()

defaults = {
    "session_id": str(uuid.uuid4()),
    "username": None,
    "points": 10000,
    "gems": 25,
    "game_active": False,
    "secret_number": None,
    "tries_left": 0,
    "max_range": 50,
    "reward": 3000,
    "gem_reward": 5,
    "mode": "Easy",
    "world": "🇺🇸 USA",
    "last_world": "🇺🇸 USA (1x)",
    "travel_anim": False,
    "history": list(),
    "admin_unlocked": False,
    "bg_theme": "🌍 Match Current Country (Default)",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

THEMES = {
    "🌍 Match Current Country (Default)": "AUTO",
    "🌌 Deep-Space Neon": "linear-gradient(-45deg, #0f0c29, #302b63, #24243e, #1a1a2e)",
    "🌊 Cyber Ocean": "linear-gradient(-45deg, #001f3f, #005f73, #0a9396, #001219)",
    "🔥 Sunset Arcade": "linear-gradient(-45deg, #370617, #6a040f, #9d0208, #dc2f02)",
    "🌲 Emerald Matrix": "linear-gradient(-45deg, #081c15, #1b4332, #2d6a4f, #0b251c)",
}

WORLDS = {
    "🇺🇸 USA (1x)": {"req": 0, "mult": 1, "fee": 1000, "desc": "New York Neon Streets", "bg": "linear-gradient(-45deg, #0f0c29, #302b63, #24243e, #1a1a2e)"},
    "🇲🇽 Mexico (2x) — 15k pts": {"req": 15000, "mult": 2, "fee": 3000, "desc": "Ancient Mayan Temples", "bg": "linear-gradient(-45deg, #081c15, #1b4332, #7f1d1d, #14532d)"},
    "🇧🇷 Brazil (3x) — 30k pts": {"req": 30000, "mult": 3, "fee": 6000, "desc": "Rio Carnival Stadium", "bg": "linear-gradient(-45deg, #064e3b, #047857, #b45309, #1e3a8a)"},
    "🇬🇧 United Kingdom (5x) — 55k pts": {"req": 55000, "mult": 5, "fee": 12000, "desc": "Royal London Clocktower", "bg": "linear-gradient(-45deg, #1e1b4b, #312e81, #7f1d1d, #0f172a)"},
    "🇫🇷 France (8x) — 90k pts": {"req": 90000, "mult": 8, "fee": 20000, "desc": "Parisian Golden Lights", "bg": "linear-gradient(-45deg, #172554, #1e3a8a, #4c1d95, #831843)"},
    "🇮🇹 Italy (12x) — 150k pts": {"req": 150000, "mult": 12, "fee": 35000, "desc": "Roman Colosseum Arena", "bg": "linear-gradient(-45deg, #14532d, #3f6212, #7c2d12, #450a0a)"},
    "🇪🇬 Egypt (18x) — 250k pts": {"req": 250000, "mult": 18, "fee": 60000, "desc": "Great Pyramids Vault", "bg": "linear-gradient(-45deg, #451a03, #78350f, #b45309, #292524)"},
    "🇯🇵 Japan (25x) — 400k pts": {"req": 400000, "mult": 25, "fee": 100000, "desc": "Tokyo Cyber Skyline", "bg": "linear-gradient(-45deg, #4c0519, #881337, #701a75, #1e1b4b)"},
    "🇨🇭 Switzerland (40x) — 700k pts": {"req": 700000, "mult": 40, "fee": 180000, "desc": "Alpine Diamond Summit", "bg": "linear-gradient(-45deg, #7f1d1d, #991b1b, #1e293b, #0f172a)"},
    "🇮🇳 India (65x) — 1.2M pts": {"req": 1200000, "mult": 65, "fee": 300000, "desc": "Taj Mahal Royal Palace", "bg": "linear-gradient(-45deg, #9a3412, #c2410c, #1e3a8a, #065f46)"},
}

def get_rank(pts):
    if pts >= 1200000:
        return "🇮🇳 Maharaja Legend"
    elif pts >= 400000:
        return "👑 Grandmaster"
    elif pts >= 150000:
        return "💎 Diamond"
    elif pts >= 55000:
        return "🏆 Gold"
    elif pts >= 15000:
        return "🥈 Silver"
    return "🥉 Bronze"

current_w_data = WORLDS.get(st.session_state.last_world, WORLDS["🇺🇸 USA (1x)"])
if st.session_state.bg_theme == "🌍 Match Current Country (Default)":
    active_bg = current_w_data["bg"]
else:
    active_bg = THEMES.get(st.session_state.bg_theme, WORLDS["🇺🇸 USA (1x)"]["bg"])

st.markdown(f"""
<style>
[data-testid="stAppViewContainer"] {{
    background: {active_bg};
    background-size: 400% 400%;
    animation: gradientBG 15s ease infinite;
    transition: background 1.2s ease-in-out;
    color: #ffffff;
}}
@keyframes gradientBG {{
    0% {{ background-position: 0% 50%; }}
    50% {{ background-position: 100% 50%; }}
    100% {{ background-position: 0% 50%; }}
}}
@keyframes flyAcross {{
    0% {{ left: -15%; opacity: 0; transform: scale(0.8); }}
    20% {{ opacity: 1; }}
    80% {{ opacity: 1; }}
    100% {{ left: 110%; opacity: 0; transform: scale(1.2); }}
}}
@keyframes bannerFade {{
    0% {{ opacity: 0; transform: translateY(-12px); }}
    15% {{ opacity: 1; transform: translateY(0); }}
    85% {{ opacity: 1; transform: translateY(0); }}
    100% {{ opacity: 0; transform: translateY(-12px); }}
}}
.travel-overlay {{
    position: fixed;
    top: 38%;
    left: 0;
    width: 100%;
    z-index: 9999;
    pointer-events: none;
    text-align: center;
}}
.travel-banner {{
    display: inline-block;
    background: rgba(10, 10, 25, 0.92);
    border: 2px solid #00f2fe;
    box-shadow: 0 0 30px rgba(0, 242, 254, 0.6);
    padding: 18px 36px;
    border-radius: 20px;
    font-size: 1.5rem;
    font-weight: bold;
    animation: bannerFade 2.6s ease-in-out forwards;
}}
.flying-plane {{
    position: fixed;
    top: 30%;
    font-size: 3.5rem;
    z-index: 10000;
    pointer-events: none;
    animation: flyAcross 2.5s ease-in-out forwards;
}}
[data-testid="stHeader"] {{ background: rgba(0, 0, 0, 0); }}
[data-testid="column"] {{
    background: rgba(255, 255, 255, 0.07);
    backdrop-filter: blur(12px);
    border-radius: 20px;
    padding: 20px !important;
    border: 1px solid rgba(255, 255, 255, 0.16);
}}
div.stButton > button[kind="primary"] {{
    background: linear-gradient(90deg, #ff007f 0%, #7928ca 100%);
    color: white;
    border: none;
    border-radius: 12px;
    font-weight: bold;
}}
.world-banner {{
    background: rgba(0, 0, 0, 0.32);
    border: 1px solid rgba(0, 242, 254, 0.45);
    padding: 14px 18px;
    border-radius: 14px;
    margin-bottom: 12px;
}}
.balance-banner {{
    background: rgba(0, 0, 0, 0.35);
    border-left: 4px solid #00f2fe;
    padding: 12px 16px;
    border-radius: 10px;
    font-size: 1.05rem;
}}
.lb-row {{
    background: rgba(255, 255, 255, 0.08);
    padding: 8px 12px;
    border-radius: 8px;
    margin-bottom: 6px;
    display: flex;
    justify-content: space-between;
}}
</style>
""", unsafe_allow_html=True)

if st.session_state.travel_anim:
    dest_title = st.session_state.last_world.split(" — ")[0]
    st.markdown(f"""
    <div class="flying-plane">✈️</div>
    <div class="travel-overlay">
        <div class="travel-banner">🌍 Arriving in {dest_title}!<br><span style="font-size:1rem; color:#00f2fe;">{current_w_data['desc']}</span></div>
    </div>
    """, unsafe_allow_html=True)
    st.session_state.travel_anim = False

now = time.time()
display_name = st.session_state.username or "Guest"
current_rank = get_rank(st.session_state.points)
shared["active_users"][st.session_state.session_id] = {"name": f"{display_name} ({current_rank})", "last_seen": now}
for sid in list(shared["active_users"].keys()):
    if now - shared["active_users"][sid]["last_seen"] > 180:
        del shared["active_users"][sid]

top_left, top_right = st.columns([3, 2])
with top_left:
    st.markdown("# 🎯 2-Player Number Guess")
    st.markdown(f'<div class="balance-banner">👤 <b>{display_name}</b> &nbsp;|&nbsp; 🎖️ <b>{current_rank}</b> &nbsp;|&nbsp; 💰 <b>{st.session_state.points:,} pts</b> &nbsp;|&nbsp; 💎 <b>{st.session_state.gems} Gems</b></div>', unsafe_allow_html=True)

with top_right:
    b1, b2 = st.columns(2)
    with b1:
        with st.popover("📲 Add to Home Screen", use_container_width=True):
            st.markdown("### 📱 Save as an App")
            st.caption("**iPhone (Safari):** Tap Share (↑) at bottom → **Add to Home Screen** → **Add**.")
            st.caption("**iPad (Safari):** Tap Share (↑) at top-right → **Add to Home Screen** → **Add**.")
            st.caption("**Android (Chrome):** Tap **⋮** at top-right → **Add to Home screen**.")
    with b2:
        with st.popover(f"🟢 Online: {len(shared['active_users'])}", use_container_width=True):
            st.markdown("### 🔐 Admin View")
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
                for info in shared["active_users"].values():
                    st.write(f"• {info['name']}")
                if st.button("Lock Box", use_container_width=True):
                    st.session_state.admin_unlocked = False
                    st.rerun()
    st.selectbox("🎨 Choose Your Backdrop:", options=list(THEMES.keys()), key="bg_theme")

st.write("")
game_col, side_col = st.columns([2, 1], gap="large")
with side_col:
    st.subheader("📝 Sign Up (+5,000 pts & +15 💎)")
    if st.session_state.username is None:
        new_user = st.text_input("Choose a username", max_chars=20)
        if st.button("Sign Up & Claim Bonus", type="primary", use_container_width=True):
            clean = new_user.strip()
            if not clean or clean.lower() == "guest":
                st.warning("Enter a valid username.")
            elif clean in shared["leaderboard"]:
                st.error("Username already taken!")
            else:
                st.session_state.username = clean
                st.session_state.points += 5000
                st.session_state.gems += 15
                shared["leaderboard"][clean] = {"pts": st.session_state.points, "gems": st.session_state.gems}
                st.rerun()
    else:
        st.success(f"✅ Signed in as **{st.session_state.username}** ({current_rank})")

    st.divider()
    st.subheader("📦 Chest Shop (Use Gems)")
    c_box1, c_box2 = st.columns(2)
    with c_box1:
        if st.button("🪵 Wooden Chest\n(10 💎)", use_container_width=True):
            if st.session_state.gems >= 10:
                st.session_state.gems -= 10
                win_pts = random.choice([2500, 4000, 6500])
                st.session_state.points += win_pts
                if st.session_state.username:
                    shared["leaderboard"][st.session_state.username] = {"pts": st.session_state.points, "gems": st.session_state.gems}
                st.toast(f"🪵 Opened Wooden Chest: +{win_pts:,} pts!")
                st.rerun()
            else:
                st.error("Need 10 💎!")
    with c_box2:
        if st.button("👑 Royal Chest\n(30 💎)", type="primary", use_container_width=True):
            if st.session_state.gems >= 30:
                st.session_state.gems -= 30
                win_pts = random.choice([15000, 25000, 40000])
                st.session_state.points += win_pts
                if st.session_state.username:
                    shared["leaderboard"][st.session_state.username] = {"pts": st.session_state.points, "gems": st.session_state.gems}
                st.balloons()
                st.toast(f"👑 Opened Royal Chest: +{win_pts:,} pts!")
                st.rerun()
            else:
                st.error("Need 30 💎!")

    st.divider()
    st.subheader("🏆 Live Leaderboard")
    if st.button("🔄 Refresh", use_container_width=True):
        st.rerun()
    if shared["leaderboard"]:
        sorted_lb = sorted(shared["leaderboard"].items(), key=lambda x: x[1]["pts"] if isinstance(x[1], dict) else x[1], reverse=True)
        for rank, (p, data) in enumerate(sorted_lb, 1):
            p_pts = data["pts"] if isinstance(data, dict) else data
            st.markdown(f'<div class="lb-row"><span><b>#{rank} {p}</b> ({get_rank(p_pts)})</span><span><b>{p_pts:,} pts</b></span></div>', unsafe_allow_html=True)
    else:
        st.caption("Sign up above to get on the board!")

with game_col:
    if not st.session_state.game_active:
        st.subheader("✈️ World Tour — Select Country & Mode")
        selected_world = st.selectbox("Choose Destination:", list(WORLDS.keys()), index=list(WORLDS.keys()).index(st.session_state.last_world))
        if selected_world != st.session_state.last_world:
            st.session_state.last_world = selected_world
            st.session_state.travel_anim = True
            st.rerun()

        w_info = WORLDS[selected_world]
        w_unlocked = st.session_state.points >= w_info["req"]
        mult = w_info["mult"]
        entry_fee = w_info["fee"]
        country_name = selected_world.split(" — ")[0]

        st.markdown(f'<div class="world-banner"><b>{country_name}</b> — {w_info["desc"]}<br>🎟️ Entry Cost: <b>{entry_fee:,} pts</b> &nbsp;|&nbsp; ⚡ Multiplier: <b>{mult}x Rewards & Range</b></div>', unsafe_allow_html=True)

        if not w_unlocked:
            st.warning(f"🔒 Border Locked! Reach **{w_info['req']:,} points** to unlock **{country_name}**.")

        mode_choice = st.radio("Select Difficulty:", [
            f"🟢 Easy (1–{50 * mult:,} | 10 tries | Win +{3000 * mult:,} pts & +{5 * mult} 💎)",
            f"🟡 Medium (1–{100 * mult:,} | 7 tries | Win +{6000 * mult:,} pts & +{12 * mult} 💎)",
            f"🔴 Hard (1–{200 * mult:,} | 5 tries | Win +{9000 * mult:,} pts & +{25 * mult} 💎)"
        ])
        modes = {
            "Easy": (50 * mult, 10, 3000 * mult, 5 * mult),
            "Medium": (100 * mult, 7, 6000 * mult, 12 * mult),
            "Hard": (200 * mult, 5, 9000 * mult, 25 * mult)
        }
        sel = "Easy" if "Easy" in mode_choice else ("Medium" if "Medium" in mode_choice else "Hard")
        max_num, tries, prize, g_prize = modes[sel]

        secret_input = st.text_input(f"🤫 Player 1: Secret number (1 to {max_num:,})", type="password")
        c1, c2 = st.columns(2)
        start_custom = c1.button(f"🚀 Start Game ({entry_fee:,} pts)", type="primary", use_container_width=True, disabled=not w_unlocked)
        start_random = c2.button(f"🎲 Random Number ({entry_fee:,} pts)", use_container_width=True, disabled=not w_unlocked)

        if start_custom or start_random:
            if st.session_state.points < entry_fee:
                st.error(f"Need {entry_fee:,} points for {country_name}! Open a chest or play a lower country.")
            else:
                num = random.randint(1, max_num) if start_random else (int(secret_input) if secret_input.isdigit() and 1 <= int(secret_input) <= max_num else None)
                if num is None:
                    st.error(f"Enter a whole number between 1 and {max_num:,}.")
                else:
                    st.session_state.points -= entry_fee
                    if st.session_state.username:
                        shared["leaderboard"][st.session_state.username] = {"pts": st.session_state.points, "gems": st.session_state.gems}
                    st.session_state.secret_number = num
                    st.session_state.max_range = max_num
                    st.session_state.tries_left = tries
                    st.session_state.reward = prize
                    st.session_state.gem_reward = g_prize
                    st.session_state.mode = sel
                    st.session_state.world = country_name
                    st.session_state.history = list()
                    st.session_state.game_active = True
                    st.rerun()
    else:
        st.subheader(f"🕵️ Player 2's Turn — {st.session_state.world} | {st.session_state.mode} (1–{st.session_state.max_range:,})")
        st.metric("❤️ Tries Remaining", st.session_state.tries_left)
        guess = st.number_input("Your guess:", min_value=1, max_value=st.session_state.max_range, step=1)
        if st.button("🎯 Submit Guess", type="primary", use_container_width=True):
            st.session_state.tries_left -= 1
            if guess == st.session_state.secret_number:
                st.session_state.points += st.session_state.reward
                st.session_state.gems += st.session_state.gem_reward
                if st.session_state.username:
                    shared["leaderboard"][st.session_state.username] = {"pts": st.session_state.points, "gems": st.session_state.gems}
                st.session_state.game_active = False
                st.balloons()
                st.success(f"🎉 CORRECT! Number was {st.session_state.secret_number:,}! Won +{st.session_state.reward:,} pts & +{st.session_state.gem_reward} 💎!")
                if st.button("Play Again", type="primary"):
                    st.rerun()
            elif st.session_state.tries_left <= 0:
                st.session_state.game_active = False
                st.error(f"💀 Out of tries! The number was {st.session_state.secret_number:,}.")
                if st.button("Try Again", type="primary"):
                    st.rerun()
            else:
                hint = "⬆️ Higher!" if guess < st.session_state.secret_number else "⬇️ Lower!"
                st.session_state.history.append(f"Guessed {guess:,} → {hint}")
                st.rerun()

        for item in reversed(st.session_state.history):
            st.write(item)
