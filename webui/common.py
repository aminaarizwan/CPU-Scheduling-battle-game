"""Shared helpers for the Streamlit pages: state, metadata, workload picker, fight logic."""
import csv
import io
import random
import time

import streamlit as st

from battle import algorithms
from battle.storage import Store, level_info
from battle.workloads import PRESETS, make, random_workload

from . import theme

EPS = 1e-9

ALGOS = {
    "FCFS": {
        "name": "First Come First Serve", "kind": "Non-preemptive", "color": "#50a0ff", "icon": "🛡️",
        "blurb": "A plain queue: the process that arrives first runs first, until it finishes.",
        "steps": ["Sort processes by arrival time.", "Run the first one to completion.",
                  "Repeat with the next process in the queue."],
        "pros": "Dead simple, no starvation, no overhead.",
        "cons": "Convoy effect: short jobs get stuck behind a long one, so average waiting time is high."},
    "SJF": {
        "name": "Shortest Job First", "kind": "Non-preemptive", "color": "#50fa7b", "icon": "⚡",
        "blurb": "Whenever the CPU is free, run the ready process with the smallest burst time.",
        "steps": ["Collect all processes that have arrived.", "Pick the one with the smallest burst time.",
                  "Run it to completion, then repeat."],
        "pros": "Minimises average waiting time for a given set of ready jobs.",
        "cons": "Long jobs can starve; burst times must be known in advance."},
    "SRTF": {
        "name": "Shortest Remaining Time First", "kind": "Preemptive", "color": "#ff40a0", "icon": "🔥",
        "blurb": "Preemptive SJF: a newcomer with a shorter remaining time steals the CPU immediately.",
        "steps": ["At every arrival, compare remaining times.", "Run the process with the least time left.",
                  "Preempt the running job if a shorter one arrives."],
        "pros": "Lowest average waiting time of all four, great for short jobs.",
        "cons": "Many context switches; long jobs may starve."},
    "RR": {
        "name": "Round Robin", "kind": "Preemptive", "color": "#ff9f43", "icon": "🔄",
        "blurb": "Every process gets a fixed time quantum, then goes to the back of the queue.",
        "steps": ["Put arrived processes in a FIFO queue.", "Run the head for one quantum (or until done).",
                  "If unfinished, send it to the back of the queue."],
        "pros": "Fair, no starvation, best response time.",
        "cons": "More context switches; average waiting time depends heavily on the quantum."},
    "AI": {
        "name": "AI Meta-Scheduler",
        "kind": "Machine Learning · Adaptive",
        "icon": "🤖",
        "color": "#00ff9d",
        "blurb": "Random Forest classifier that inspects burst variance and arrival density to dynamically pick the winning scheduler.",
        "steps": [
            "Extract workload features: process count, mean burst, burst standard deviation, max/min ratio, and arrival spread.",
            "Feed features into a Random Forest model trained on 3,500+ CPU workloads.",
            "Select the optimal scheduling policy (FCFS, SJF, SRTF, or RR) and execute it in real time.",
        ],
        "pros": "Adapts to any workload automatically — avoids Convoy Effect and balances waiting vs. context switches.",
        "cons": "Requires pre-trained ML weights and lightweight feature extraction overhead.",
    },
}

# (label, Result attribute, higher_is_better, formatter)
METRICS = [
    ("Avg Waiting Time", "avg_waiting", False, lambda v: f"{v:.2f}"),
    ("Avg Turnaround Time", "avg_turnaround", False, lambda v: f"{v:.2f}"),
    ("Avg Response Time", "avg_response", False, lambda v: f"{v:.2f}"),
    ("Context Switches", "context_switches", False, lambda v: f"{int(v)}"),
    ("CPU Utilization", "cpu_util", True, lambda v: f"{v:.1f}%"),
]


# ---- State ------------------------------------------------------------------------
def init_state() -> None:
    if "store" not in st.session_state:
        store = Store()
        st.session_state.store = store
        st.session_state.player = store.data.get("last_player") or "Player1"
        st.session_state.quantum = int(store.settings.get("quantum", 2))
        st.session_state.animations = bool(store.settings.get("animations", True))
        store.player(st.session_state.player)
        store.data["last_player"] = st.session_state.player
        store.save()


def store() -> Store:
    return st.session_state.store


def me() -> dict:
    return store().player(st.session_state.player)


def quantum() -> int:
    return int(st.session_state.get("quantum", 2))


def run(key: str, procs):
    return algorithms.run_algorithm(key, procs, quantum())


def award(amount: int, reason: str) -> None:
    """Give XP, save progress, and celebrate level-ups."""
    if amount <= 0:
        return
    old = level_info(me()["xp"])[0]
    me()["xp"] += amount
    store().save()
    new, title, _, _ = level_info(me()["xp"])
    st.toast(f"+{amount} XP · {reason}", icon="⭐")
    if new > old:
        st.toast(f"LEVEL UP! You are now Level {new}: {title}", icon="🏆")
        st.balloons()


def set_player(name: str) -> None:
    name = (name or "").strip()[:16] or "Player1"
    st.session_state.player = name
    store().player(name)
    store().data["last_player"] = name
    store().save()


# ---- Workloads --------------------------------------------------------------------
def workload_picker(key: str):
    """Let the user choose random / scenario / custom processes. Returns list or None."""
    mode = st.radio("Workload", ["🎲 Random", "📖 Scenario", "✍️ Custom"], horizontal=True,
                    key=f"{key}_mode", label_visibility="collapsed")
    if mode.startswith("🎲"):
        rk = f"{key}_rand"
        clicked = st.button("🎲 Re-roll processes", key=f"{key}_reroll")
        if rk not in st.session_state or clicked:
            st.session_state[rk] = random_workload(random.Random())
        return st.session_state[rk]

    if mode.startswith("📖"):
        names = [p["name"] for p in PRESETS]
        pick = st.selectbox("Scenario", names, key=f"{key}_scn")
        preset = PRESETS[names.index(pick)]
        st.caption(preset["desc"])
        return make(preset["rows"])

    st.caption("Add, edit or delete rows. Arrival ≥ 0, burst ≥ 1 (max 12 processes).")
    import pandas as pd  # imported lazily so the app starts fast

    base = pd.DataFrame({"Arrival": [0, 1, 2, 3], "Burst": [5, 3, 8, 6]})
    edited = st.data_editor(
        base, num_rows="dynamic", key=f"{key}_editor",
        column_config={
            "Arrival": st.column_config.NumberColumn("Arrival", min_value=0, max_value=100, step=1),
            "Burst": st.column_config.NumberColumn("Burst", min_value=1, max_value=100, step=1),
        })
    rows = []
    for _, r in edited.dropna().iterrows():
        a, b = int(r["Arrival"]), int(r["Burst"])
        if a >= 0 and b >= 1:
            rows.append((a, b))
    if not rows:
        st.warning("Add at least one valid process (burst ≥ 1).")
        return None
    return make(rows[:12])


def process_table(procs, cmap) -> None:
    rows = [[theme.pill(p.pid, cmap), p.arrival, p.burst] for p in procs]
    theme.md(theme.html_table(["Process", "Arrival", "Burst"], rows, ["c", "r", "r"]))


def result_table(result, cmap) -> None:
    rows = [[theme.pill(s.pid, cmap), s.arrival, s.burst, s.start, s.completion,
             s.turnaround, s.waiting, s.response] for s in result.stats]
    rows.append(["AVG", "", "", "", "", f"{result.avg_turnaround:.2f}",
                 f"{result.avg_waiting:.2f}", f"{result.avg_response:.2f}"])
    theme.md(theme.html_table(["Process", "AT", "BT", "Start", "CT", "TAT", "WT", "RT"], rows,
                              ["c"] + ["r"] * 7, total_last=True))


def metric_cards(result) -> None:
    cols = st.columns(5)
    items = [("Avg Waiting", f"{result.avg_waiting:.2f}", theme.CYAN, "time units"),
             ("Avg Turnaround", f"{result.avg_turnaround:.2f}", theme.PURPLE, "time units"),
             ("Avg Response", f"{result.avg_response:.2f}", theme.PINK, "time units"),
             ("CPU Utilization", f"{result.cpu_util:.1f}%", theme.GREEN, f"{result.busy}/{result.span} busy"),
             ("Context Switches", result.context_switches, theme.GOLD, f"throughput {result.throughput:.3f}")]
    for col, (label, value, color, sub) in zip(cols, items):
        col.markdown(theme.card(label, value, color, sub), unsafe_allow_html=True)


def results_csv(result) -> str:
    """Per-process results as CSV text (for the download button)."""
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Process", "Arrival", "Burst", "Start", "Completion", "Turnaround", "Waiting", "Response"])
    for s in result.stats:
        w.writerow([s.pid, s.arrival, s.burst, s.start, s.completion, s.turnaround, s.waiting, s.response])
    w.writerow(["AVERAGE", "", "", "", "", f"{result.avg_turnaround:.2f}",
                f"{result.avg_waiting:.2f}", f"{result.avg_response:.2f}"])
    return buf.getvalue()


def show_result(result, cmap, title=None, animate: bool = False) -> None:
    theme.section(title or f"{result.algo} · Gantt chart")
    if animate:
        slot = st.empty()
        pause = 0.55 if st.session_state.get("animations", True) else 0
        for i in range(1, len(result.gantt) + 1):
            slot.markdown(theme.gantt_html(result.gantt[:i], cmap), unsafe_allow_html=True)
            if pause:
                time.sleep(pause)
    else:
        theme.md(theme.gantt_html(result.gantt, cmap))
    metric_cards(result)
    st.write("")
    result_table(result, cmap)


# ---- Fight logic ------------------------------------------------------------------
def fight(a: str, b: str, ra, rb) -> dict:
    """Run the 5 metric rounds; returns rounds, final HP, wins and overall winner."""
    hp = {a: 100, b: 100}
    wins = {a: 0, b: 0}
    rounds = []
    for label, attr, higher, fmt in METRICS:
        va, vb = getattr(ra, attr), getattr(rb, attr)
        winner, dmg = None, 0
        if abs(va - vb) >= EPS:
            a_better = (va > vb) if higher else (va < vb)
            winner, loser = (a, b) if a_better else (b, a)
            dmg = min(30, 8 + int(abs(va - vb) / max(abs(va), abs(vb), EPS) * 40))
            hp[loser] = max(0, hp[loser] - dmg)
            wins[winner] += 1
        rounds.append({"label": label, "higher": higher, "va": va, "vb": vb, "fmt": fmt,
                       "winner": winner, "dmg": dmg, "hp": dict(hp), "wins": dict(wins)})
    if wins[a] != wins[b]:
        overall = a if wins[a] > wins[b] else b
    elif hp[a] != hp[b]:
        overall = a if hp[a] > hp[b] else b
    else:
        overall = None
    return {"rounds": rounds, "hp": hp, "wins": wins, "overall": overall}
