"""CPU Scheduling Battle Arena — Real-Time Esports & AI Arcade Edition.

Start it ANY of these ways (all open the web page in your browser):
    python app.py
    python main.py
    python -m streamlit run app.py
"""
import base64
import os
import subprocess
import sys


def _under_streamlit() -> bool:
    """True when this script is being executed by Streamlit (server or test runner), not plain Python."""
    try:
        from streamlit import runtime
        if runtime.exists():
            return True
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        try:
            return get_script_run_ctx(suppress_warning=True) is not None
        except TypeError:
            return get_script_run_ctx() is not None
    except Exception:
        return True


if __name__ == "__main__" and not _under_streamlit():
    here = os.path.dirname(os.path.abspath(__file__))
    print("Starting the web dashboard - your browser will open at http://localhost:8501")
    sys.exit(subprocess.call([sys.executable, "-m", "streamlit", "run", os.path.join(here, "app.py")], cwd=here))

import streamlit as st

_HERE = os.path.dirname(os.path.abspath(__file__))


def _find_logo() -> tuple[str | None, str]:
    """Return (file_path, mime_type) for logo.jpeg, logo.jpg, or logo.png in data/."""
    for ext, mime in (("jpeg", "image/jpeg"), ("jpg", "image/jpeg"), ("png", "image/png")):
        candidate = os.path.join(_HERE, "data", f"logo.{ext}")
        if os.path.exists(candidate):
            return candidate, mime
    return None, "image/jpeg"


_LOGO_PATH, _LOGO_MIME = _find_logo()
_PAGE_ICON = _LOGO_PATH if _LOGO_PATH else "⚔️"

st.set_page_config(
    page_title="CPU BATTLE ARENA · Real-Time AI Fighter",
    page_icon=_PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

from battle.storage import level_info  # noqa: E402
from webui import theme, views  # noqa: E402
from webui.common import init_state, me, set_player, store  # noqa: E402

PAGES = {
    "🏠 Home": views.home,
    "⚔️ Battle Arena": views.battle_arena,
    "🧪 Simulator": views.simulator,
    "🎮 Beat the Scheduler": views.beat_the_scheduler,
    "🏁 Tournament": views.tournament,
    "🧠 Quiz Challenge": views.quiz,
    "📚 Learn": views.learn,
    "👤 Profile & Leaderboard": views.profile,
}

ARCADE_GAME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@600;700;800;900&family=Rajdhani:wght@500;600;700&family=JetBrains+Mono:wght@600;700;800&display=swap');

:root {
    --bg-arena: #050711;
    --neon-cyan: #00f0ff;
    --neon-pink: #ff2a85;
    --neon-green: #00ff88;
    --neon-gold: #ffd000;
    --neon-purple: #9d4edd;
}

/* Dark Cyber Arena Background with subtle battle grid */
.stApp {
    background-color: #050711 !important;
    background-image:
        radial-gradient(circle at 18% 15%, rgba(0, 240, 255, 0.11) 0%, transparent 34%),
        radial-gradient(circle at 82% 15%, rgba(255, 42, 133, 0.11) 0%, transparent 34%),
        linear-gradient(rgba(0, 240, 255, 0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0, 240, 255, 0.03) 1px, transparent 1px) !important;
    background-size: 100% 100%, 100% 100%, 36px 36px, 36px 36px !important;
    font-family: 'Rajdhani', sans-serif !important;
    font-size: 1.04rem;
}

h1, h2, h3, .arcade-font {
    font-family: 'Orbitron', sans-serif !important;
    letter-spacing: 0.8px;
}

code, pre, .mono {
    font-family: 'JetBrains Mono', monospace !important;
}

#MainMenu, footer {visibility: hidden;}
header[data-testid="stHeader"] {
    background: rgba(5, 7, 17, 0.78) !important;
    backdrop-filter: blur(12px);
}

/* Sidebar Esports Roster Panel */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #070a18 0%, #0d1229 100%) !important;
    border-right: 2px solid rgba(0, 240, 255, 0.25);
    box-shadow: 6px 0 30px rgba(0, 0, 0, 0.65);
}

section[data-testid="stSidebar"] div[role="radiogroup"] > label {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(0, 240, 255, 0.14);
    border-radius: 10px;
    padding: 9px 12px;
    margin-bottom: 6px;
    font-family: 'Rajdhani', sans-serif;
    font-weight: 700;
    font-size: 1.05rem;
    transition: all 0.18s ease;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    background: rgba(0, 240, 255, 0.12);
    border-color: var(--neon-cyan);
    transform: translateX(5px);
    box-shadow: 0 0 14px rgba(0, 240, 255, 0.25);
}

/* Arcade Action Buttons */
div.stButton > button {
    font-family: 'Orbitron', sans-serif !important;
    background: linear-gradient(135deg, #00f0ff 0%, #7b2cbf 50%, #ff2a85 100%) !important;
    color: #050711 !important;
    font-weight: 900 !important;
    font-size: 0.9rem !important;
    letter-spacing: 1px;
    text-transform: uppercase;
    border: 1px solid rgba(255, 255, 255, 0.35) !important;
    border-radius: 10px !important;
    padding: 0.65rem 1.4rem !important;
    box-shadow: 0 0 22px rgba(0, 240, 255, 0.35);
    transition: all 0.18s ease !important;
}
div.stButton > button:hover {
    transform: scale(1.03) translateY(-2px);
    box-shadow: 0 0 32px rgba(255, 42, 133, 0.65);
}

/* Top Arcade Match Banner */
.arcade-topbar {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    padding: 10px 18px;
    margin-bottom: 14px;
    border-radius: 12px;
    background: linear-gradient(90deg, rgba(0, 240, 255, 0.12), rgba(14, 18, 42, 0.95), rgba(255, 42, 133, 0.12));
    border: 1px solid rgba(0, 240, 255, 0.35);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.5);
}
.arcade-live-badge {
    font-family: 'Orbitron', sans-serif;
    font-size: 0.78rem;
    font-weight: 800;
    color: #050711;
    background: linear-gradient(90deg, #00ff88, #00f0ff);
    padding: 4px 12px;
    border-radius: 6px;
    letter-spacing: 1px;
    animation: neonPulse 1.6s infinite;
}
@keyframes neonPulse {
    0%, 100% { box-shadow: 0 0 10px rgba(0, 255, 136, 0.7); }
    50% { box-shadow: 0 0 22px rgba(0, 240, 255, 0.95); }
}

/* Real-Time Versus Fighter Stage */
.vs-stage {
    display: grid;
    grid-template-columns: 1fr auto 1fr;
    align-items: center;
    gap: 16px;
    padding: 18px 22px;
    border-radius: 16px;
    background: linear-gradient(135deg, rgba(10, 16, 36, 0.95), rgba(22, 12, 38, 0.95));
    border: 2px solid rgba(0, 240, 255, 0.35);
    box-shadow: 0 14px 40px rgba(0, 0, 0, 0.65), inset 0 0 30px rgba(0, 240, 255, 0.06);
    margin: 12px 0 18px 0;
}
.fighter-box {
    padding: 14px 16px;
    border-radius: 12px;
    background: rgba(5, 8, 20, 0.75);
    border: 1px solid rgba(255, 255, 255, 0.12);
    transition: transform 0.2s ease;
}
.fighter-hit {
    animation: hitShake 0.35s ease-in-out;
    border-color: #ff2a85 !important;
    box-shadow: 0 0 24px rgba(255, 42, 133, 0.55);
}
@keyframes hitShake {
    0%, 100% { transform: translateX(0); }
    25% { transform: translateX(-7px); }
    50% { transform: translateX(7px); }
    75% { transform: translateX(-4px); }
}
.hp-track {
    width: 100%;
    height: 18px;
    background: #12182f;
    border-radius: 999px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.18);
    margin-top: 8px;
}
.hp-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 0.45s cubic-bezier(0.22, 1, 0.36, 1);
}
.vs-emblem {
    font-family: 'Orbitron', sans-serif;
    font-size: 2rem;
    font-weight: 900;
    background: linear-gradient(180deg, #ffd000, #ff2a85);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    text-shadow: 0 0 24px rgba(255, 42, 133, 0.5);
    text-align: center;
}
.combat-feed {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.85rem;
    padding: 10px 14px;
    border-radius: 10px;
    background: rgba(8, 12, 28, 0.9);
    border-left: 4px solid #00f0ff;
    margin-bottom: 8px;
    color: #e2e8f0;
}
.dmg-badge {
    font-family: 'Orbitron', sans-serif;
    font-size: 0.78rem;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 6px;
    background: rgba(255, 42, 133, 0.2);
    border: 1px solid #ff2a85;
    color: #ff6aa8;
    margin-left: 8px;
}
</style>
"""


def _ai_ready() -> bool:
    return os.path.exists(os.path.join(_HERE, "data", "ai_model.pkl"))


def _logo_b64() -> str:
    """Return base64 data URI for the logo so inline HTML always renders reliably."""
    if not _LOGO_PATH or not os.path.exists(_LOGO_PATH):
        return ""
    with open(_LOGO_PATH, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("ascii")
    return f"data:{_LOGO_MIME};base64,{encoded}"


def _render_arcade_topbar() -> None:
    p = me()
    level, title, _, _ = level_info(p["xp"])
    ai_status = "🤖 AI BOSS ONLINE" if _ai_ready() else "⚡ AI AUTO-READY"
    q_val = st.session_state.get("quantum", 2)
    logo_uri = _logo_b64()
    logo_img = (
        f'<img src="{logo_uri}" style="height:34px;border-radius:6px;border:1px solid rgba(0,240,255,0.4);">'
        if logo_uri
        else ""
    )
    st.markdown(
        f"""
        <div class="arcade-topbar">
            <div style="display:flex;align-items:center;gap:12px">
                {logo_img}
                <span class="arcade-live-badge">● LIVE ARENA</span>
                <span class="arcade-font" style="font-weight:800;font-size:0.95rem;color:#f8fafc">
                    CPU SCHEDULING BATTLE ARENA
                </span>
            </div>
            <div class="mono" style="display:flex;flex-wrap:wrap;gap:14px;font-size:0.8rem;color:#cbd5e1">
                <span style="color:#00ff88">{ai_status}</span>
                <span>⏱️ QUANTUM: <b>{q_val}ms</b></span>
                <span>🏆 {theme.esc(st.session_state.player)} · LV.{level} ({title})</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def sidebar() -> str:
    with st.sidebar:
        if _LOGO_PATH and os.path.exists(_LOGO_PATH):
            st.image(_LOGO_PATH, use_container_width=True)
        else:
            theme.md(
                '<div style="padding:12px;border-radius:12px;background:rgba(0,240,255,0.08);'
                'border:1px solid rgba(0,240,255,0.3);margin-bottom:12px;text-align:center">'
                '<div class="arcade-font" style="font-size:1.18rem;font-weight:900;'
                'background:linear-gradient(90deg,#00f0ff,#ffd000,#ff2a85);'
                '-webkit-background-clip:text;background-clip:text;color:transparent">'
                '⚔️ CPU ARENA</div>'
                '<div class="mono" style="font-size:0.7rem;color:#94a3b8;margin-top:3px">'
                'REAL-TIME OS COMBAT ENGINE</div></div>'
            )

        name = st.text_input("Fighter Tag", value=st.session_state.player, max_chars=16, key="name_input")
        if name.strip() and name.strip() != st.session_state.player:
            set_player(name)
            st.rerun()

        level, title, into, need = level_info(me()["xp"])
        theme.md(
            f'<div style="margin:6px 0 12px 0">'
            f'<span class="badge">Lv.{level} · {title}</span>'
            f'{theme.xp_bar(into, need)}'
            f'<div class="mono" style="display:flex;justify-content:space-between;color:#94a3b8;font-size:.74rem;margin-top:4px">'
            f'<span>{me()["xp"]} XP</span><span>NEXT: {need - into} XP</span></div></div>'
        )

        page = st.radio("Navigate", list(PAGES), key="nav", label_visibility="collapsed")

        st.divider()
        with st.expander("⚙️ Arena & Engine Settings", expanded=False):
            st.slider("Round Robin Quantum (ms)", 1, 10, key="quantum")
            st.toggle("Real-Time Combat Animations", key="animations")

        settings = store().settings
        if (settings.get("quantum") != st.session_state.quantum
                or settings.get("animations") != st.session_state.animations):
            settings["quantum"] = int(st.session_state.quantum)
            settings["animations"] = bool(st.session_state.animations)
            store().save()

        with st.expander("🤖 AI Boss Neural Core", expanded=False):
            if _ai_ready():
                st.success("Random Forest (120 Trees) Active")
            else:
                st.warning("AI weights not cached yet")
            if st.button("⚡ Train AI Boss Now", key="retrain_arcade", use_container_width=True):
                with st.spinner("Training AI Boss on 3,500 battles..."):
                    from battle.ai_scheduler import train_model
                    acc = train_model(num_samples=3500)
                st.success(f"AI Ready! Accuracy: {acc * 100:.1f}%")
                st.rerun()

        st.caption("FCFS · SJF · SRTF · RR · 🤖 AI Boss")
    return page


def main() -> None:
    loading = st.empty()
    loading.markdown("### ⚔️ Loading Real-Time Battle Arena…")
    try:
        init_state()
        theme.inject_css()
        st.markdown(ARCADE_GAME_CSS, unsafe_allow_html=True)
        loading.empty()
        active = sidebar()
        _render_arcade_topbar()
        PAGES[active]()
    except Exception as exc:
        loading.empty()
        st.error(f"Arena Error: {exc}")
        st.exception(exc)


main()