"""Streamlit pages for the CPU Scheduling Battle Arena — Real-Time Combat Edition."""
import random
import time

import streamlit as st

from battle import algorithms
from battle.ai_scheduler import predict_best_algorithm
from battle.models import IDLE
from battle.storage import level_info
from battle.workloads import PRESETS, make, random_workload

from . import theme
from .common import (ALGOS, EPS, award, fight, me, metric_cards, process_table, quantum, results_csv,
                     run, show_result, store, workload_picker)


def _algo_label(k: str) -> str:
    return f"{ALGOS[k]['icon']} {k} — {ALGOS[k]['name']}"


def _show_ai_insight(procs, title_prefix: str = "🤖 AI Boss Tactical Scan") -> None:
    """Display the ML model's live decision, confidence, and reasoning."""
    chosen, conf, reason = predict_best_algorithm(procs)
    st.info(
        f"**{title_prefix}:** Locked onto **{chosen}** ({conf:.1f}% confidence)\n\n"
        f"**Tactical Analysis:** {reason}"
    )


def _slice_gantt(gantt, tick: int):
    """Slice a Gantt chart up to a given time tick for real-time racing playback."""
    out = []
    for pid, s, e in gantt:
        if s >= tick:
            break
        out.append((pid, s, min(e, tick)))
    return out


# =============================================================================== HOME
def home() -> None:
    theme.hero("CPU Scheduling Battle Arena",
               "Real-time OS combat! Pit FCFS, SJF, SRTF, Round Robin & the 🤖 AI Boss head-to-head.")
    p = me()
    level, title, into, need = level_info(p["xp"])
    acc = f"{100 * p['correct_predictions'] // p['battles']}%" if p["battles"] else "—"
    cols = st.columns(4)
    cols[0].markdown(theme.card("Rank Level", f"Lv.{level}", theme.GOLD, title), unsafe_allow_html=True)
    cols[1].markdown(theme.card("Total XP", p["xp"], theme.CYAN, f"{into}/{need} to next rank"), unsafe_allow_html=True)
    cols[2].markdown(theme.card("Battles Fought", p["battles"], theme.PINK, f"prediction accuracy {acc}"), unsafe_allow_html=True)
    cols[3].markdown(theme.card("Best Challenge", p["best_challenge"], theme.GREEN, "score out of 100"), unsafe_allow_html=True)
    theme.md(theme.xp_bar(into, need))

    theme.section("Choose Your Fighter")
    cols = st.columns(len(ALGOS))
    for col, (key, a) in zip(cols, ALGOS.items()):
        col.markdown(
            f'<div class="card algo-card" style="--c:{a["color"]}"><div class="kind">{a["kind"]}</div>'
            f'<h4>{a["icon"]} {key}</h4><div style="font-weight:700;color:#e8ecff">{a["name"]}</div>'
            f'<p>{a["blurb"]}</p></div>', unsafe_allow_html=True)

    theme.section("Game Modes")
    cols = st.columns(3)
    tips = [
        ("⚔️ Real-Time Battle Arena", "Pick two fighters (or challenge 🤖 AI Boss), place your bet, and watch a live HP-bar showdown!"),
        ("🎮 Beat the Scheduler", "Take manual control of the CPU core and race against the SJF benchmark for an S-Rank."),
        ("🏁 5-Way Tournament", "All 5 schedulers enter one arena on the same workload. Only one claims the crown."),
    ]
    for col, (t, d) in zip(cols, tips):
        col.markdown(f'<div class="card"><div class="val" style="font-size:1.15rem">{t}</div><div class="sub" style="margin-top:6px">{d}</div></div>',
                     unsafe_allow_html=True)
    st.info("👈 Select **⚔️ Battle Arena** in the sidebar to launch a real-time fight!")


# =============================================================================== SIMULATOR
def simulator() -> None:
    theme.hero("Simulator", "Run one algorithm (or 🤖 AI Boss) and inspect the live Gantt chart & metrics.")
    key = st.radio("Algorithm", list(ALGOS), format_func=_algo_label, horizontal=True, key="sim_algo")
    if key == "RR":
        st.caption(f"Time quantum = **{quantum()}** (adjust in sidebar → Settings)")
    procs = workload_picker("sim")
    if not procs:
        return
    cmap = theme.color_map([p.pid for p in procs])
    theme.section("Processes")
    process_table(procs, cmap)
    if key == "AI":
        _show_ai_insight(procs)
    result = run(key, procs)
    b1, b2, _ = st.columns([1, 1, 3])
    replay = b1.button("▶ Replay Step-by-Step", key="sim_anim")
    b2.download_button("⬇ Download CSV", data=results_csv(result), file_name=f"{key}_results.csv",
                       mime="text/csv", key="sim_csv")
    show_result(result, cmap, f"{_algo_label(key)} · Gantt chart", animate=replay)

    theme.section("How does it compare?")
    others = {k: run(k, procs) for k in ALGOS}
    top = max(r.avg_waiting for r in others.values()) or 1
    bars = "".join(theme.bar_row(k, r.avg_waiting, top, ALGOS[k]["color"], f"{r.avg_waiting:.2f}")
                   for k, r in others.items())
    st.caption("Average waiting time (lower is better)")
    theme.md(bars)


# =============================================================================== REAL-TIME BATTLE ARENA
def _hp_color(hp: int) -> str:
    if hp > 55:
        return "linear-gradient(90deg, #00ff88, #00f0ff)"
    if hp > 25:
        return "linear-gradient(90deg, #ffd000, #ff8800)"
    return "linear-gradient(90deg, #ff2a85, #ff003c)"


def _vs_stage_html(a: str, b: str, hp: dict, wins: dict, hit_side: str = None, status_text: str = "READY") -> str:
    """Render an esports fighting-game HUD with animated HP bars and hit-shake."""
    ca, cb = ALGOS[a]["color"], ALGOS[b]["color"]
    hit_a = "fighter-hit" if hit_side == a else ""
    hit_b = "fighter-hit" if hit_side == b else ""
    stars_a = "★" * wins[a] + "☆" * max(0, 3 - wins[a])
    stars_b = "★" * wins[b] + "☆" * max(0, 3 - wins[b])

    return f"""
    <div class="vs-stage">
        <div class="fighter-box {hit_a}" style="border-left: 4px solid {ca}">
            <div style="display:flex;justify-content:space-between;align-items:center">
                <span class="arcade-font" style="font-size:1.15rem;font-weight:900;color:{ca}">
                    {ALGOS[a]['icon']} {a}
                </span>
                <span class="mono" style="font-weight:800;color:#f8fafc">{hp[a]} / 100 HP</span>
            </div>
            <div style="font-size:0.82rem;color:#94a3b8;margin-top:2px">{ALGOS[a]['name']}</div>
            <div class="hp-track">
                <div class="hp-fill" style="width:{max(0, min(100, hp[a]))}%;background:{_hp_color(hp[a])}"></div>
            </div>
            <div style="margin-top:6px;color:#ffd000;font-size:1rem;letter-spacing:2px">{stars_a}</div>
        </div>

        <div>
            <div class="vs-emblem">VS</div>
            <div class="mono" style="font-size:0.72rem;color:#00f0ff;text-align:center;margin-top:4px">{status_text}</div>
        </div>

        <div class="fighter-box {hit_b}" style="border-right: 4px solid {cb};text-align:right">
            <div style="display:flex;justify-content:space-between;align-items:center">
                <span class="mono" style="font-weight:800;color:#f8fafc">{hp[b]} / 100 HP</span>
                <span class="arcade-font" style="font-size:1.15rem;font-weight:900;color:{cb}">
                    {b} {ALGOS[b]['icon']}
                </span>
            </div>
            <div style="font-size:0.82rem;color:#94a3b8;margin-top:2px">{ALGOS[b]['name']}</div>
            <div class="hp-track">
                <div class="hp-fill" style="width:{max(0, min(100, hp[b]))}%;background:{_hp_color(hp[b])};margin-left:auto"></div>
            </div>
            <div style="margin-top:6px;color:#ffd000;font-size:1rem;letter-spacing:2px">{stars_b}</div>
        </div>
    </div>
    """


def _combat_log_html(i: int, r: dict, a: str, b: str) -> str:
    w = r["winner"]
    if w is None:
        return (
            f'<div class="combat-feed" style="border-left-color:#94a3b8">'
            f'<b>[ROUND {i + 1} · {r["label"]}]</b> CLASH! Both fighters tied ({r["fmt"](r["va"])}) — 0 DMG</div>'
        )
    loser = b if w == a else a
    crit = "⚡ CRITICAL STRIKE! " if r["dmg"] >= 25 else "💥 HIT! "
    wc = ALGOS[w]["color"]
    return (
        f'<div class="combat-feed" style="border-left-color:{wc}">'
        f'<b>[ROUND {i + 1} · {r["label"]}]</b> {crit}'
        f'<span style="color:{wc};font-weight:800">{w}</span> ({r["fmt"](r["va"] if w == a else r["vb"])}) '
        f'strikes <b>{loser}</b> ({r["fmt"](r["vb"] if w == a else r["va"])})!'
        f'<span class="dmg-badge">-{r["dmg"]} HP</span></div>'
    )


def _render_battle(d) -> None:
    a, b, f = d["a"], d["b"], d["fight"]
    ra, rb, cmap = d["ra"], d["rb"], d["cmap"]
    animate = d.get("animate", False) and st.session_state.get("animations", True)
    d["animate"] = False

    if "AI" in (a, b) and d.get("procs"):
        _show_ai_insight(d["procs"], "🤖 AI Boss Real-Time Strategy")

    stage_ph = st.empty()
    race_ph = st.empty()
    log_ph = st.empty()

    # Phase 1: Real-Time CPU Execution Race (Gantt charts racing tick-by-tick!)
    max_t = max(
        ra.gantt[-1][2] if ra.gantt else 1,
        rb.gantt[-1][2] if rb.gantt else 1,
    )
    if animate:
        step = max(1, max_t // 14)
        for tick in range(step, max_t + step, step):
            t_now = min(tick, max_t)
            stage_ph.markdown(
                _vs_stage_html(a, b, {a: 100, b: 100}, {a: 0, b: 0}, status_text=f"EXECUTING t={t_now}/{max_t}ms"),
                unsafe_allow_html=True,
            )
            with race_ph.container():
                c1, c2 = st.columns(2)
                c1.markdown(f"**{ALGOS[a]['icon']} {a} Live Execution**")
                c1.markdown(theme.gantt_html(_slice_gantt(ra.gantt, t_now), cmap), unsafe_allow_html=True)
                c2.markdown(f"**{ALGOS[b]['icon']} {b} Live Execution**")
                c2.markdown(theme.gantt_html(_slice_gantt(rb.gantt, t_now), cmap), unsafe_allow_html=True)
            time.sleep(0.14)

    # Show complete Gantt race
    with race_ph.container():
        c1, c2 = st.columns(2)
        c1.markdown(f"**{ALGOS[a]['icon']} {a} Final Timeline**")
        c1.markdown(theme.gantt_html(ra.gantt, cmap), unsafe_allow_html=True)
        c2.markdown(f"**{ALGOS[b]['icon']} {b} Final Timeline**")
        c2.markdown(theme.gantt_html(rb.gantt, cmap), unsafe_allow_html=True)

    # Phase 2: 5-Round Combat Strikes & HP Drain
    logs_html = []
    stage_ph.markdown(_vs_stage_html(a, b, {a: 100, b: 100}, {a: 0, b: 0}, status_text="COMBAT CLASH!"), unsafe_allow_html=True)

    for i, r in enumerate(f["rounds"]):
        if animate:
            time.sleep(0.45)
        loser = None if r["winner"] is None else (b if r["winner"] == a else a)
        stage_ph.markdown(
            _vs_stage_html(a, b, r["hp"], r["wins"], hit_side=loser, status_text=f"ROUND {i + 1} / 5"),
            unsafe_allow_html=True,
        )
        logs_html.append(_combat_log_html(i, r, a, b))
        log_ph.markdown("".join(logs_html), unsafe_allow_html=True)

    overall = f["overall"]
    final_hp = f["rounds"][-1]["hp"] if f["rounds"] else {a: 100, b: 100}
    final_wins = f["rounds"][-1]["wins"] if f["rounds"] else {a: 0, b: 0}
    stage_ph.markdown(
        _vs_stage_html(a, b, final_hp, final_wins, status_text="MATCH OVER"),
        unsafe_allow_html=True,
    )

    if overall:
        ko = f["hp"][b if overall == a else a] == 0
        banner = (
            f'<div class="victory"><div class="t">🏆 {overall} WINS{" — K.O.!" if ko else "!"}</div>'
            f'<div style="color:#e8ecff;margin-top:4px">{ALGOS[overall]["name"]} · Score {a} {f["wins"][a]} – {b} {f["wins"][b]}</div></div>'
        )
    else:
        banner = '<div class="victory"><div class="t">🤝 DOUBLE DRAW</div><div style="color:#e8ecff">Dead even on this CPU workload!</div></div>'
    theme.md(banner)

    actual = "D" if overall is None else ("A" if overall == a else "B")
    if d["guess"] == actual:
        st.success("🎯 NAILED IT! Your prediction was spot on! (+10 XP fight, +25 XP prediction bonus)")
    else:
        st.error("💥 UPSET! Your prediction missed — inspect the metrics below. (+10 XP for fighting)")

    with st.expander("📊 Full Telemetry & Process Breakdown", expanded=False):
        for key, res in ((a, d["ra"]), (b, d["rb"])):
            show_result(res, d["cmap"], _algo_label(key))


def battle_arena() -> None:
    theme.hero("⚔️ Real-Time Battle Arena", "Select two schedulers, lock in your prediction, and watch them fight live!")
    keys = list(ALGOS)
    c1, c2 = st.columns(2)
    a = c1.selectbox("🔵 Corner 1 (Fighter A)", keys, index=0, format_func=_algo_label, key="bat_a")
    b = c2.selectbox("🔴 Corner 2 (Fighter B)", keys, index=len(keys) - 1, format_func=_algo_label, key="bat_b")
    if a == b:
        st.warning("Pick two different algorithms to start a match.")
        return
    procs = workload_picker("bat")
    if not procs:
        return
    cmap = theme.color_map([p.pid for p in procs])
    with st.expander("📋 Incoming Process Wave", expanded=True):
        process_table(procs, cmap)

    names = {"A": f"{ALGOS[a]['icon']} {a}", "B": f"{ALGOS[b]['icon']} {b}", "D": "🤝 Draw"}
    guess = st.radio("🔮 Place Your Bet — Who wins this match?", ["A", "B", "D"],
                     format_func=lambda x: names[x], horizontal=True, key="bat_guess")
    if st.button("🔥 FIGHT! (LAUNCH REAL-TIME BATTLE)", key="bat_go", use_container_width=True):
        ra, rb = run(a, procs), run(b, procs)
        data = {"a": a, "b": b, "ra": ra, "rb": rb, "fight": fight(a, b, ra, rb),
                "cmap": cmap, "guess": guess, "animate": True, "procs": procs}
        st.session_state.battle = data
        actual = "D" if data["fight"]["overall"] is None else ("A" if data["fight"]["overall"] == a else "B")
        me()["battles"] += 1
        if guess == actual:
            me()["correct_predictions"] += 1
        store().save()
        award(10, "battle completed")
        if guess == actual:
            award(25, "correct prediction")
    d = st.session_state.get("battle")
    if d:
        _render_battle(d)


# =============================================================================== BEAT THE SCHEDULER
def _bts_advance(ch) -> None:
    """Skip idle time automatically when nothing has arrived."""
    pmap = {p.pid: p for p in ch["procs"]}
    while ch["pending"] and not any(pmap[x].arrival <= ch["t"] for x in ch["pending"]):
        nxt = min(pmap[x].arrival for x in ch["pending"])
        algorithms._add(ch["gantt"], IDLE, ch["t"], nxt)
        ch["t"] = nxt


def beat_the_scheduler() -> None:
    theme.hero("🎮 Beat the Scheduler", "You are the CPU scheduler. Pick who runs next — can you match SJF?")
    ch = st.session_state.get("bts")
    if ch is None:
        st.markdown("**Rules:** non-preemptive. Every time the CPU is free, choose one of the ready processes. "
                    "Goal: an average waiting time as low as the SJF benchmark.")
        procs = workload_picker("bts")
        if procs:
            cmap = theme.color_map([p.pid for p in procs])
            process_table(procs, cmap)
            if st.button("🎮 Start Challenge", key="bts_start"):
                order = sorted(procs, key=lambda p: p.arrival)
                ch = {"procs": procs, "pending": [p.pid for p in order], "t": order[0].arrival,
                      "gantt": [], "awarded": False}
                _bts_advance(ch)
                st.session_state.bts = ch
                st.rerun()
        return

    procs = ch["procs"]
    pmap = {p.pid: p for p in procs}
    cmap = theme.color_map([p.pid for p in procs])

    if ch["pending"]:
        t = ch["t"]
        ready = [pmap[x] for x in ch["pending"] if pmap[x].arrival <= t]
        theme.md(f'<div class="sec">⏱ CPU Core Ready at t = {t}ms</div>')
        cols = st.columns(len(ready))
        for col, p in zip(cols, ready):
            col.markdown(
                f'<div class="card">{theme.pill(p.pid, cmap)}'
                f'<div class="sub" style="margin-top:8px">Burst <b>{p.burst}</b> · Arrived {p.arrival} · Waited <b>{t - p.arrival}</b></div></div>',
                unsafe_allow_html=True)
            if col.button(f"▶ Dispatch {p.pid}", key=f"bts_pick_{p.pid}"):
                algorithms._add(ch["gantt"], p.pid, t, t + p.burst)
                ch["t"] = t + p.burst
                ch["pending"].remove(p.pid)
                _bts_advance(ch)
                st.rerun()
        waiting = [pmap[x] for x in ch["pending"] if pmap[x].arrival > t]
        if waiting:
            st.caption("Not arrived yet: " + ", ".join(f"{p.pid} (t={p.arrival})" for p in waiting))
        if ch["gantt"]:
            theme.section("Your Live Gantt Timeline")
            theme.md(theme.gantt_html(ch["gantt"], cmap))
        if st.button("↺ Abandon Challenge", key="bts_abandon"):
            del st.session_state["bts"]
            st.rerun()
        return

    mine = algorithms.build_result("YOU", procs, ch["gantt"])
    bench = run("SJF", procs)
    fcfs = run("FCFS", procs)
    score = 100 if mine.avg_waiting <= bench.avg_waiting + EPS else int(100 * bench.avg_waiting / mine.avg_waiting)
    grade = "S" if score >= 100 else "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 50 else "D"
    verdict = {"S": "S-RANK! You matched (or beat) SJF!", "A": "A-RANK! Nearly optimal scheduling.",
               "B": "B-RANK! Good job — just a few swaps from perfection.", "C": "C-RANK — heavy jobs blocked short ones.",
               "D": "CONVOY VICTIM! Always clear short jobs first."}[grade]
    if not ch["awarded"]:
        ch["awarded"] = True
        me()["challenges"] += 1
        me()["best_challenge"] = max(me()["best_challenge"], score)
        store().save()
        award(score // 2 + (20 if score >= 100 else 0), "scheduler challenge")

    c1, c2 = st.columns([1, 3])
    c1.markdown(f'<div class="card" style="text-align:center"><div class="lbl">Grade</div><div class="grade">{grade}</div>'
                f'<div class="sub">score {score}/100</div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="card"><div class="val" style="font-size:1.3rem">{verdict}</div>'
                f'<div class="sub" style="margin-top:6px">Your avg waiting time: <b>{mine.avg_waiting:.2f}</b> · '
                f'SJF benchmark: <b>{bench.avg_waiting:.2f}</b> · FCFS: <b>{fcfs.avg_waiting:.2f}</b></div></div>',
                unsafe_allow_html=True)
    board = sorted([("YOU", mine, theme.GOLD), ("SJF", bench, ALGOS["SJF"]["color"]), ("FCFS", fcfs, ALGOS["FCFS"]["color"])],
                   key=lambda x: x[1].avg_waiting)
    top = max(r.avg_waiting for _, r, _ in board) or 1
    theme.section("Scoreboard (average waiting time, lower is better)")
    theme.md("".join(theme.bar_row(n, r.avg_waiting, top, c, f"{r.avg_waiting:.2f}") for n, r, c in board))
    show_result(mine, cmap, "Your schedule")
    with st.expander("See the SJF benchmark schedule"):
        show_result(bench, cmap, "SJF benchmark")
    if st.button("🔁 Play Again", key="bts_again"):
        del st.session_state["bts"]
        st.rerun()


# =============================================================================== TOURNAMENT
def tournament() -> None:
    theme.hero("🏁 5-Way Tournament", "All 5 algorithms (including 🤖 AI Boss) battle on the same workload!")
    procs = workload_picker("trn")
    if not procs:
        return
    cmap = theme.color_map([p.pid for p in procs])
    with st.expander("Processes", expanded=True):
        process_table(procs, cmap)
    if st.button("🏁 START TOURNAMENT", key="trn_go", use_container_width=True):
        st.session_state.trn = {"procs": procs, "results": {k: run(k, procs) for k in ALGOS}}
        me()["tournaments"] += 1
        store().save()
        award(15, "tournament played")
    d = st.session_state.get("trn")
    if not d:
        return
    if "AI" in ALGOS:
        _show_ai_insight(d["procs"], "🤖 AI Tournament Decision")
    cmap = theme.color_map([p.pid for p in d["procs"]])
    ranking = sorted(d["results"].items(), key=lambda kv: (kv[1].avg_waiting, kv[1].avg_turnaround))
    medals = ["🥇", "🥈", "🥉", "4th", "5th"]
    rows = [[medals[i] if i < len(medals) else f"#{i + 1}",
             f'<b style="color:{ALGOS[k]["color"]}">{r.algo}</b>', f"{r.avg_waiting:.2f}", f"{r.avg_turnaround:.2f}",
             f"{r.avg_response:.2f}", r.context_switches, f"{r.cpu_util:.1f}%"] for i, (k, r) in enumerate(ranking)]
    theme.section("Final standings (ranked by average waiting time)")
    theme.md(theme.html_table(["Rank", "Algorithm", "Avg WT", "Avg TAT", "Avg RT", "Switches", "CPU"], rows,
                              ["c", "l", "r", "r", "r", "r", "r"]))
    top = max(r.avg_waiting for _, r in ranking) or 1
    theme.section("Waiting-time comparison")
    theme.md("".join(theme.bar_row(k, r.avg_waiting, top, ALGOS[k]["color"], f"{r.avg_waiting:.2f}") for k, r in ranking))
    best = ranking[0][1].avg_waiting
    tied = [k for k, r in ranking if abs(r.avg_waiting - best) < EPS]
    label = " / ".join(tied) if len(tied) > 1 else f"{ranking[0][0]} — {ALGOS[ranking[0][0]]['name']}"
    theme.md(f'<div class="victory"><div class="t">♛ TOURNAMENT CHAMPION</div><div style="color:#e8ecff;margin-top:4px">{label}</div></div>')
    tabs = st.tabs([f"{ALGOS[k]['icon']} {k}" for k in ALGOS])
    for tab, k in zip(tabs, ALGOS):
        with tab:
            show_result(d["results"][k], cmap, f"{k} · Gantt chart")


# =============================================================================== QUIZ
def _new_quiz() -> dict:
    rng = random.Random()
    q = quantum()
    classic_keys = [k for k in ALGOS if k != "AI"]
    questions = []
    for _ in range(5):
        procs = random_workload(rng, n=rng.randint(3, 4), max_arrival=4, max_burst=7)
        key = rng.choice(classic_keys)
        res = algorithms.run_algorithm(key, procs, q)
        target = rng.choice(res.stats)
        kind = rng.choice(["avg_waiting", "completion", "turnaround", "waiting"])
        label = key + (f" (time quantum = {q})" if key == "RR" else "")
        text = {"avg_waiting": f"What is the **average waiting time** using {label}?",
                "completion": f"Using {label}, what is the **completion time** of {target.pid}?",
                "turnaround": f"Using {label}, what is the **turnaround time** of {target.pid}?",
                "waiting": f"Using {label}, what is the **waiting time** of {target.pid}?"}[kind]
        answer = {"avg_waiting": res.avg_waiting, "completion": target.completion,
                  "turnaround": target.turnaround, "waiting": target.waiting}[kind]
        questions.append({"procs": procs, "key": key, "text": text, "answer": float(answer), "result": res})
    for i in range(5):
        st.session_state.pop(f"quiz_ans_{i}", None)
    return {"questions": questions, "done": False, "guesses": [], "pending_award": False}


def quiz() -> None:
    theme.hero("🧠 Quiz Challenge", "Work out the numbers yourself. Answer to 2 decimals. Perfect score = bonus XP.")
    qz = st.session_state.get("quiz")
    if qz is None:
        st.markdown("5 random questions about waiting, turnaround and completion times. Draw the Gantt chart on paper first!")
        if st.button("🧠 Start Quiz", key="quiz_start"):
            st.session_state.quiz = _new_quiz()
            st.rerun()
        return

    if not qz["done"]:
        with st.form("quiz_form"):
            for i, q in enumerate(qz["questions"]):
                cmap = theme.color_map([p.pid for p in q["procs"]])
                theme.md(f'<div class="sec">Question {i + 1} / 5</div>')
                process_table(q["procs"], cmap)
                st.markdown(q["text"])
                st.number_input("Your answer", value=0.0, step=0.01, format="%.2f", key=f"quiz_ans_{i}")
            submitted = st.form_submit_button("✅ Submit Answers")
        if submitted:
            qz["guesses"] = [float(st.session_state.get(f"quiz_ans_{i}", 0.0)) for i in range(5)]
            qz["done"] = True
            qz["pending_award"] = True
            st.rerun()
        return

    correct = sum(1 for q, g in zip(qz["questions"], qz["guesses"]) if abs(g - q["answer"]) <= 0.011)
    if qz["pending_award"]:
        qz["pending_award"] = False
        me()["quizzes"] += 1
        me()["best_quiz"] = max(me()["best_quiz"], correct)
        store().save()
        award(correct * 10 + (20 if correct == 5 else 0), "quiz challenge")
    theme.md(f'<div class="victory"><div class="t">SCORE {correct} / 5</div>'
             f'<div style="font-size:1.6rem;color:#ffc83c">{"★" * correct}{"☆" * (5 - correct)}</div></div>')
    for i, (q, g) in enumerate(zip(qz["questions"], qz["guesses"])):
        ok = abs(g - q["answer"]) <= 0.011
        icon = "✅" if ok else "❌"
        with st.expander(f"{icon} Question {i + 1}: you answered {g:.2f} — correct answer {q['answer']:.2f}"):
            cmap = theme.color_map([p.pid for p in q["procs"]])
            st.markdown(q["text"])
            show_result(q["result"], cmap, f"{q['key']} schedule")
    if st.button("🔁 New Quiz", key="quiz_again"):
        st.session_state.quiz = _new_quiz()
        st.rerun()


# =============================================================================== LEARN
def learn() -> None:
    theme.hero("📚 Learn", "How each scheduler works, with a live example on the classic 4-process workload.")
    example = make(next(p["rows"] for p in PRESETS if p["name"] == "Textbook Classic"))
    cmap = theme.color_map([p.pid for p in example])
    tabs = st.tabs([f"{ALGOS[k]['icon']} {k}" for k in ALGOS] + ["📐 Formulas"])
    for tab, (key, a) in zip(tabs, ALGOS.items()):
        with tab:
            st.markdown(f'<div class="card algo-card" style="--c:{a["color"]}"><div class="kind">{a["kind"]}</div>'
                        f'<h4>{a["name"]}</h4><p>{a["blurb"]}</p></div>', unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            with c1:
                theme.section("How it works")
                for i, s in enumerate(a["steps"], 1):
                    st.markdown(f"**{i}.** {s}")
            with c2:
                theme.section("Pros & cons")
                st.markdown(f"✅ {a['pros']}")
                st.markdown(f"⚠️ {a['cons']}")
            theme.section("Example: Textbook Classic")
            process_table(example, cmap)
            if key == "AI":
                _show_ai_insight(example)
            result = run(key, example)
            theme.md(theme.gantt_html(result.gantt, cmap))
            metric_cards(result)
    with tabs[-1]:
        rows = [["Completion Time (CT)", "Time when the process finishes"],
                ["Turnaround Time (TAT)", "CT − Arrival Time"],
                ["Waiting Time (WT)", "TAT − Burst Time"],
                ["Response Time (RT)", "First CPU time − Arrival Time"],
                ["CPU Utilization", "Busy time ÷ total time × 100"],
                ["Throughput", "Processes completed ÷ total time"],
                ["Context Switch", "CPU moves from one process to a different one"]]
        theme.md(theme.html_table(["Metric", "Formula"], rows))
        st.caption("Tie-breaking: equal arrival → listed first; equal burst → earlier arrival first. "
                   "Round Robin: newly arrived processes join the queue before a preempted process.")


# =============================================================================== PROFILE
def profile() -> None:
    theme.hero("👤 Profile & Leaderboard", "Your level, stats and how you rank against other players.")
    p = me()
    level, title, into, need = level_info(p["xp"])
    c1, c2 = st.columns([2, 3])
    c1.markdown(f'<div class="card"><div class="lbl">Player</div><div class="val">{theme.esc(st.session_state.player)}</div>'
                f'<span class="badge">Lv.{level} · {title}</span>{theme.xp_bar(into, need)}'
                f'<div class="sub" style="margin-top:6px">{into}/{need} XP to next level · {p["xp"]} total</div></div>',
                unsafe_allow_html=True)
    acc = f"{100 * p['correct_predictions'] // p['battles']}%" if p["battles"] else "—"
    with c2:
        cols = st.columns(3)
        stats = [("Battles", p["battles"], theme.PINK), ("Accuracy", acc, theme.CYAN), ("Tournaments", p["tournaments"], theme.PURPLE),
                 ("Challenges", p["challenges"], theme.GREEN), ("Best score", p["best_challenge"], theme.GOLD),
                 ("Best quiz", f"{p['best_quiz']}/5", theme.GOLD)]
        for i, (l, v, c) in enumerate(stats):
            cols[i % 3].markdown(theme.card(l, v, c), unsafe_allow_html=True)
            if i % 3 == 2:
                cols = st.columns(3)

    theme.section("Hall of Fame")
    players = store().data["players"]
    medals = ["🥇", "🥈", "🥉"]
    rows = []
    for i, (name, d) in enumerate(sorted(players.items(), key=lambda kv: -kv[1].get("xp", 0))):
        lvl, ttl, _, _ = level_info(d.get("xp", 0))
        rows.append([medals[i] if i < 3 else f"#{i + 1}", f"<b>{theme.esc(name)}</b>", f"Lv.{lvl} {ttl}",
                     d.get("xp", 0), d.get("battles", 0), d.get("best_challenge", 0)])
    theme.md(theme.html_table(["Rank", "Player", "Level", "XP", "Battles", "Best score"], rows,
                              ["c", "l", "l", "r", "r", "r"]))
    with st.expander("⚠️ Danger zone"):
        sure = st.checkbox("I understand this erases ALL players and progress", key="reset_ok")
        if st.button("Erase all progress", key="reset_btn") and sure:
            keep = dict(store().settings)
            store().reset()
            store().data["settings"].update(keep)
            store().player(st.session_state.player)
            store().data["last_player"] = st.session_state.player
            store().save()
            st.rerun()