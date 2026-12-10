"""Game modes and menus for the CPU Scheduling Battle Arena."""
import random

from . import algorithms, ui as u
from .models import IDLE, Process
from .storage import Store, level_info
from .workloads import PRESETS, make, random_workload

ALGOS = {
    "FCFS": {"name": "First Come First Serve", "color": u.BLUE, "kind": "Non-preemptive",
             "blurb": "Simple queue: whoever arrives first runs first, until done."},
    "SJF": {"name": "Shortest Job First", "color": u.GREEN, "kind": "Non-preemptive",
            "blurb": "Always picks the ready process with the smallest burst time."},
    "SRTF": {"name": "Shortest Remaining Time First", "color": u.PINK, "kind": "Preemptive",
             "blurb": "Preemptive SJF: a shorter newcomer can steal the CPU at any moment."},
    "RR": {"name": "Round Robin", "color": u.ORANGE, "kind": "Preemptive",
           "blurb": "Every process gets a fixed time quantum, then goes to the back of the queue."},
}

# (label, Result attribute, higher_is_better, format)
METRICS = [
    ("Avg Waiting Time", "avg_waiting", False, "{:.2f}"),
    ("Avg Turnaround Time", "avg_turnaround", False, "{:.2f}"),
    ("Avg Response Time", "avg_response", False, "{:.2f}"),
    ("Context Switches", "context_switches", False, "{:d}"),
    ("CPU Utilization", "cpu_util", True, "{:.1f}%"),
]

EPS = 1e-9


class Game:
    def __init__(self, store: Store, seed=None):
        self.store = store
        self.rng = random.Random(seed)
        self.name = None

    # ------------------------------------------------------------------ helpers
    @property
    def quantum(self) -> int:
        return int(self.store.settings.get("quantum", 2))

    @property
    def me(self) -> dict:
        return self.store.player(self.name)

    def run(self, key: str, procs) -> "algorithms.Result":
        return algorithms.run_algorithm(key, procs, self.quantum)

    def fighter(self, key: str) -> str:
        return u.col(key, ALGOS[key]["color"], bold=True)

    def add_xp(self, amount: int, reason: str) -> None:
        if amount <= 0:
            return
        old_level = level_info(self.me["xp"])[0]
        self.me["xp"] += amount
        new_level, title, _, _ = level_info(self.me["xp"])
        self.store.save()
        print("  " + u.col(f"+{amount} XP", u.GOLD, bold=True) + u.col(f"  ({reason})", u.GREY))
        if new_level > old_level:
            u.show(u.panel([u.gradient(f"LEVEL UP!  You are now Level {new_level}", u.GOLD, u.PINK),
                            u.col(title, u.WHITE, bold=True)], color=u.GOLD, min_width=40))

    def print_workload(self, procs, cmap) -> None:
        rows = [[u.tag(p.pid, cmap), p.arrival, p.burst] for p in procs]
        u.show(u.table(["Process", "Arrival", "Burst"], rows, ["c", "r", "r"], color=u.PURPLE))

    def show_result(self, result, cmap, title=None) -> None:
        u.section(title or f"{result.algo}  ·  Gantt chart")
        print()
        u.show(u.gantt(result.gantt, cmap))
        rows = [[u.tag(s.pid, cmap), s.arrival, s.burst, s.start, s.completion,
                 s.turnaround, s.waiting, s.response] for s in result.stats]
        rows.append([u.col("AVG", u.GOLD, bold=True), "", "", "", "",
                     u.col(f"{result.avg_turnaround:.2f}", u.GOLD, bold=True),
                     u.col(f"{result.avg_waiting:.2f}", u.GOLD, bold=True),
                     u.col(f"{result.avg_response:.2f}", u.GOLD, bold=True)])
        u.show(u.table(["Process", "AT", "BT", "Start", "CT", "TAT", "WT", "RT"], rows,
                       ["c"] + ["r"] * 7, color=u.CYAN))
        print("  " + u.col(f"CPU utilization {result.cpu_util:.1f}%   ·   throughput {result.throughput:.3f} proc/unit"
                           f"   ·   context switches {result.context_switches}", u.GREY))

    # ------------------------------------------------------------------ workload choice
    def choose_workload(self):
        choice = u.menu("Choose a workload", [
            ("1", "Random", "Fresh random processes every time"),
            ("2", "Scenario", "Hand-crafted situations (convoy effect, idle gap...)"),
            ("3", "Custom", "Type in your own arrival and burst times"),
        ], color=u.PURPLE)
        if choice == "1":
            return random_workload(self.rng)
        if choice == "2":
            lines = [u.col(f"[{i}]", u.GOLD, bold=True) + " " + u.col(pad_name(s["name"]), u.WHITE, bold=True)
                     + u.col(s["desc"], u.GREY) for i, s in enumerate(PRESETS, 1)]
            u.show(u.panel(lines, title="Scenarios", color=u.PURPLE, min_width=64))
            idx = u.ask_int("Scenario", 1, len(PRESETS))
            return make(PRESETS[idx - 1]["rows"])
        return self.custom_workload()

    def custom_workload(self):
        n = u.ask_int("How many processes", 1, 8, default=4)
        rows = []
        for i in range(1, n + 1):
            print("  " + u.col(f"Process P{i}", u.PINK, bold=True))
            arrival = u.ask_int("  Arrival time", 0, 60, default=0)
            burst = u.ask_int("  Burst time", 1, 40, default=3)
            rows.append((arrival, burst))
        return make(rows)

    def pick_algo(self, text: str, exclude=None) -> str:
        options = [(k, k, f"{v['name']} ({v['kind']})") for k, v in ALGOS.items() if k != exclude]
        return u.menu(text, options, color=u.CYAN)

    # ------------------------------------------------------------------ login
    def login(self) -> None:
        last = self.store.data.get("last_player")
        if last and u.ask_yes(f"Continue as {u.col(last, u.GOLD, bold=True)}?"):
            self.name = last
        else:
            raw = u.ask_text("Enter your player name", "Player1")
            self.name = raw[:16].strip() or "Player1"
        self.me  # make sure the profile exists
        self.store.data["last_player"] = self.name
        self.store.save()

    # ------------------------------------------------------------------ main menu
    def main_loop(self) -> None:
        u.clear()
        u.banner()
        self.login()
        while True:
            u.clear()
            u.banner()
            level, title, into, need = level_info(self.me["xp"])
            print("  " + u.col(f"Player: {self.name}", u.WHITE, bold=True) + u.col(f"   Lv.{level} {title}", u.GOLD, bold=True)
                  + "   " + u.hbar(into, need, 16, u.GOLD) + u.col(f" {into}/{need} XP", u.GREY))
            print()
            choice = u.menu("MAIN MENU", [
                ("1", "Battle Arena", "Pit two algorithms against each other"),
                ("2", "Beat the Scheduler", "You are the scheduler - can you match SJF?"),
                ("3", "Tournament", "All four algorithms fight on one workload"),
                ("4", "Quiz Challenge", "5 questions, calculate the answers"),
                ("5", "Simulator", "Run a single algorithm and study the Gantt chart"),
                ("6", "Learn", "How each algorithm works"),
                ("7", "Profile", "Level, XP and stats"),
                ("8", "Hall of Fame", "Leaderboard of all players"),
                ("9", "Settings", "Animations and Round Robin quantum"),
                ("0", "Switch Player", "Change or create a profile"),
                ("q", "Quit", "Save and exit"),
            ])
            u.clear()
            if choice == "q":
                self.goodbye()
                return
            handler = {"1": self.battle_arena, "2": self.beat_the_scheduler, "3": self.tournament,
                       "4": self.quiz, "5": self.simulator, "6": self.learn, "7": self.profile,
                       "8": self.hall_of_fame, "9": self.settings, "0": self.switch_player}[choice]
            handler()
            u.pause()

    def goodbye(self) -> None:
        self.store.save()
        print()
        print("  " + u.gradient("Thanks for playing! May your waiting times always be short.", u.CYAN, u.PINK))
        print()

    # ------------------------------------------------------------------ simulator
    def simulator(self) -> None:
        u.header("Simulator", "study one algorithm")
        key = self.pick_algo("Choose an algorithm")
        procs = self.choose_workload()
        cmap = u.color_map([p.pid for p in procs])
        u.section("Workload")
        self.print_workload(procs, cmap)
        u.loading("Scheduling", 0.6, color=ALGOS[key]["color"])
        self.show_result(self.run(key, procs), cmap)

    # ------------------------------------------------------------------ battle arena
    def battle_arena(self) -> None:
        u.header("Battle Arena", "two algorithms enter, one leaves")
        a = self.pick_algo("Fighter 1")
        b = self.pick_algo("Fighter 2", exclude=a)
        procs = self.choose_workload()
        cmap = u.color_map([p.pid for p in procs])
        u.section("Incoming processes")
        self.print_workload(procs, cmap)

        print()
        print("  " + u.col("Predict the winner (best overall across 5 rounds):", u.WHITE, bold=True))
        print(f"    {u.col('1', u.GOLD, True)}) {self.fighter(a)}    {u.col('2', u.GOLD, True)}) {self.fighter(b)}    {u.col('3', u.GOLD, True)}) Draw")
        guess = u.ask_int("Your prediction", 1, 3)

        ra, rb = self.run(a, procs), self.run(b, procs)
        u.loading("Simulating both schedulers", 0.8, color=u.PURPLE)
        for key, res in ((a, ra), (b, rb)):
            self.show_result(res, cmap, title=f"{key} - {ALGOS[key]['name']}")
        u.pause()

        u.header("The Fight")
        print("  " + self.fighter(a) + u.col("   VS   ", u.GOLD, bold=True) + self.fighter(b))
        print()
        u.countdown()
        hp = {a: 100, b: 100}
        wins = {a: 0, b: 0}
        for i, (label, attr, higher, fmt) in enumerate(METRICS, 1):
            va, vb = getattr(ra, attr), getattr(rb, attr)
            print()
            print("  " + u.gradient(f"ROUND {i}", u.PINK, u.GOLD) + u.col(f"  {label}", u.WHITE, bold=True)
                  + u.col("  (higher wins)" if higher else "  (lower wins)", u.GREY, dim=True))
            top = max(abs(va), abs(vb), 1)
            for key, v in ((a, va), (b, vb)):
                print(f"    {u.pad(self.fighter(key), 6)} {u.hbar(v, top, 26, ALGOS[key]['color'])} "
                      + u.col(fmt.format(int(v) if fmt == '{:d}' else v), u.WHITE, bold=True))
            u.sleep(0.5)
            if abs(va - vb) < EPS:
                print("    " + u.col("Tie - no damage dealt.", u.GREY))
            else:
                a_better = (va > vb) if higher else (va < vb)
                winner, loser = (a, b) if a_better else (b, a)
                dmg = min(30, 8 + int(abs(va - vb) / max(abs(va), abs(vb), EPS) * 40))
                hp[loser] = max(0, hp[loser] - dmg)
                wins[winner] += 1
                print("    " + u.col("▶ ", ALGOS[winner]["color"]) + self.fighter(winner)
                      + u.col(f" wins the round and deals {dmg} damage!", u.WHITE))
            for key in (a, b):
                print(f"    {u.pad(self.fighter(key), 6)} HP {u.hp_bar(hp[key])} {hp[key]:>3}")
            u.sleep(0.5)

        # decide overall winner
        if wins[a] != wins[b]:
            overall = a if wins[a] > wins[b] else b
        elif hp[a] != hp[b]:
            overall = a if hp[a] > hp[b] else b
        else:
            overall = None
        print()
        if overall:
            ko = hp[b if overall == a else a] == 0
            lines = [u.gradient("★  VICTORY  ★", u.GOLD, u.PINK),
                     u.col(f"{overall} - {ALGOS[overall]['name']}", ALGOS[overall]["color"], bold=True),
                     u.col(f"Rounds won: {a} {wins[a]}  -  {b} {wins[b]}" + ("   (K.O.!)" if ko else ""), u.GREY)]
        else:
            lines = [u.gradient("DRAW", u.CYAN, u.PURPLE), u.col("Both schedulers are perfectly matched here.", u.GREY)]
        u.show(u.panel(lines, color=u.GOLD, min_width=44))

        actual = 3 if overall is None else (1 if overall == a else 2)
        self.me["battles"] += 1
        print()
        self.add_xp(10, "battle completed")
        if guess == actual:
            self.me["correct_predictions"] += 1
            print("  " + u.col("✔ Your prediction was correct!", u.GREEN, bold=True))
            self.add_xp(25, "correct prediction")
        else:
            print("  " + u.col("✘ Wrong guess - study the Gantt charts above and try again.", u.RED, bold=True))
        self.store.save()

    # ------------------------------------------------------------------ beat the scheduler
    def beat_the_scheduler(self) -> None:
        u.header("Beat the Scheduler", "you decide who runs next")
        print("  " + u.col("Rules: non-preemptive. Each time the CPU is free, pick one of the ready processes.", u.GREY))
        print("  " + u.col("Goal: get an average waiting time as low as the SJF benchmark.", u.GREY))
        procs = self.choose_workload()
        cmap = u.color_map([p.pid for p in procs])
        u.section("Workload")
        self.print_workload(procs, cmap)

        pending = sorted(procs, key=lambda p: p.arrival)
        t = pending[0].arrival
        gantt = []
        while pending:
            ready = [p for p in pending if p.arrival <= t]
            if not ready:
                nxt = min(p.arrival for p in pending)
                algorithms._add(gantt, IDLE, t, nxt)
                print("  " + u.col(f"CPU idle from t={t} to t={nxt} (nothing has arrived).", u.GREY))
                t = nxt
                continue
            print()
            print("  " + u.gradient(f"⏱  CPU is free at t = {t}", u.CYAN, u.PINK))
            rows = [[u.col(str(i), u.GOLD, True), u.tag(p.pid, cmap), p.arrival, p.burst, t - p.arrival]
                    for i, p in enumerate(ready, 1)]
            u.show(u.table(["#", "Ready", "Arrival", "Burst", "Waited"], rows, ["c", "c", "r", "r", "r"], color=u.PURPLE))
            if len(ready) == 1:
                chosen = ready[0]
                print("  " + u.col(f"Only {chosen.pid} is ready - dispatched automatically.", u.GREY))
            else:
                chosen = ready[u.ask_int("Run which process", 1, len(ready)) - 1]
            algorithms._add(gantt, chosen.pid, t, t + chosen.burst)
            t += chosen.burst
            pending.remove(chosen)
            print()
            u.show(u.gantt(gantt, cmap))

        mine = algorithms.build_result("YOU", procs, gantt)
        bench = self.run("SJF", procs)
        fcfs = self.run("FCFS", procs)
        u.loading("Judging your schedule", 0.7, color=u.GOLD)
        self.show_result(mine, cmap, title="Your schedule")

        u.section("Scoreboard")
        board = sorted([("YOU", mine), ("SJF", bench), ("FCFS", fcfs)], key=lambda x: x[1].avg_waiting)
        top = max(r.avg_waiting for _, r in board) or 1
        for name, r in board:
            color = u.GOLD if name == "YOU" else ALGOS[name]["color"]
            print(f"    {u.pad(u.col(name, color, True), 5)} {u.hbar(r.avg_waiting, top, 28, color)} "
                  + u.col(f"{r.avg_waiting:.2f}", u.WHITE, bold=True))

        score = 100 if mine.avg_waiting <= bench.avg_waiting + EPS else int(100 * bench.avg_waiting / mine.avg_waiting)
        grade = "S" if score >= 100 else "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 50 else "D"
        verdict = {"S": "Perfect! You matched (or beat) SJF.", "A": "Excellent - nearly optimal.",
                   "B": "Good job - a few swaps from perfect.", "C": "Not bad, but long jobs hurt you.",
                   "D": "Convoy effect victim! Run short jobs first."}[grade]
        print()
        u.show(u.panel([u.gradient(f"GRADE  {grade}", u.GOLD, u.PINK) + u.col(f"    score {score}/100", u.WHITE, bold=True),
                        u.col(verdict, u.GREY)], color=u.GOLD, min_width=44))
        self.me["challenges"] += 1
        self.me["best_challenge"] = max(self.me["best_challenge"], score)
        self.add_xp(score // 2 + (20 if score >= 100 else 0), "scheduler challenge")

    # ------------------------------------------------------------------ tournament
    def tournament(self) -> None:
        u.header("Tournament", "all algorithms, one workload")
        procs = self.choose_workload()
        cmap = u.color_map([p.pid for p in procs])
        u.section("Workload")
        self.print_workload(procs, cmap)
        u.loading("Running all schedulers", 0.9, color=u.PURPLE)
        results = {k: self.run(k, procs) for k in ALGOS}
        ranking = sorted(results.items(), key=lambda kv: (kv[1].avg_waiting, kv[1].avg_turnaround))

        medals = [u.GOLD, (200, 205, 220), (205, 127, 50), u.GREY]
        rows = []
        for i, (k, r) in enumerate(ranking):
            rows.append([u.col(f"#{i + 1}", medals[i], bold=True), u.col(r.algo, ALGOS[k]["color"], bold=True),
                         f"{r.avg_waiting:.2f}", f"{r.avg_turnaround:.2f}", f"{r.avg_response:.2f}",
                         r.context_switches, f"{r.cpu_util:.1f}%"])
        u.section("Final standings (ranked by average waiting time)")
        u.show(u.table(["Rank", "Algorithm", "Avg WT", "Avg TAT", "Avg RT", "Switches", "CPU"], rows,
                       ["c", "l", "r", "r", "r", "r", "r"], color=u.GOLD))

        u.section("Waiting-time comparison")
        top = max(r.avg_waiting for _, r in ranking) or 1
        for k, r in ranking:
            print(f"    {u.pad(self.fighter(k), 6)} {u.hbar(r.avg_waiting, top, 30, ALGOS[k]['color'])} "
                  + u.col(f"{r.avg_waiting:.2f}", u.WHITE, bold=True))

        champ = ranking[0][0]
        tied = [k for k, r in ranking if abs(r.avg_waiting - ranking[0][1].avg_waiting) < EPS]
        print()
        label = " / ".join(tied) if len(tied) > 1 else f"{champ} - {ALGOS[champ]['name']}"
        u.show(u.panel([u.gradient("♛  CHAMPION  ♛", u.GOLD, u.PINK), u.col(label, ALGOS[champ]["color"], bold=True)],
                       color=u.GOLD, min_width=44))
        if u.ask_yes("Show every Gantt chart?", default=False):
            for k, r in results.items():
                self.show_result(r, cmap, title=f"{k} - {ALGOS[k]['name']}")
        self.me["tournaments"] += 1
        self.add_xp(15, "tournament played")

    # ------------------------------------------------------------------ quiz
    def quiz(self) -> None:
        u.header("Quiz Challenge", "answer to 2 decimals")
        correct = 0
        total = 5
        for q in range(1, total + 1):
            n = self.rng.randint(3, 4)
            procs = random_workload(self.rng, n=n, max_arrival=4, max_burst=7)
            key = self.rng.choice(list(ALGOS))
            result = self.run(key, procs)
            cmap = u.color_map([p.pid for p in procs])
            target = self.rng.choice(result.stats)
            kind = self.rng.choice(["avg_waiting", "completion", "turnaround", "waiting"])
            label = f"{key}" + (f" (quantum = {self.quantum})" if key == "RR" else "")
            ask = {"avg_waiting": f"What is the AVERAGE waiting time using {label}?",
                   "completion": f"Using {label}, what is the completion time of {target.pid}?",
                   "turnaround": f"Using {label}, what is the turnaround time of {target.pid}?",
                   "waiting": f"Using {label}, what is the waiting time of {target.pid}?"}[kind]
            answer = {"avg_waiting": result.avg_waiting, "completion": target.completion,
                      "turnaround": target.turnaround, "waiting": target.waiting}[kind]

            print()
            print("  " + u.gradient(f"QUESTION {q}/{total}", u.PINK, u.GOLD))
            self.print_workload(procs, cmap)
            print("  " + u.col(ask, u.WHITE, bold=True))
            guess = u.ask_float("Your answer")
            if abs(guess - answer) <= 0.011:
                correct += 1
                print("  " + u.col("✔ Correct!", u.GREEN, bold=True))
            else:
                print("  " + u.col(f"✘ Not quite - the answer is {answer:.2f}", u.RED, bold=True))
            print("  " + u.col("Here is the schedule:", u.GREY))
            u.show(u.gantt(result.gantt, cmap))

        print()
        stars = "★" * correct + "☆" * (total - correct)
        u.show(u.panel([u.gradient(f"SCORE  {correct}/{total}", u.GOLD, u.PINK), u.col(stars, u.GOLD)],
                       color=u.GOLD, min_width=36))
        self.me["quizzes"] += 1
        self.me["best_quiz"] = max(self.me["best_quiz"], correct)
        self.add_xp(correct * 10 + (20 if correct == total else 0), "quiz challenge")

    # ------------------------------------------------------------------ learn
    def learn(self) -> None:
        u.header("Learn", "the four schedulers")
        for key, info in ALGOS.items():
            lines = [u.col(info["name"], info["color"], bold=True) + u.col(f"  ·  {info['kind']}", u.GREY),
                     u.col(info["blurb"], u.WHITE)]
            u.show(u.panel(lines, title=key, color=info["color"], min_width=70))
        u.section("Metrics")
        notes = [
            ("Turnaround (TAT)", "Completion time - Arrival time"),
            ("Waiting (WT)", "Turnaround time - Burst time"),
            ("Response (RT)", "First CPU time - Arrival time"),
            ("CPU utilization", "Busy time / total time"),
            ("Context switch", "CPU moves from one process to another"),
        ]
        u.show(u.table(["Metric", "Formula"], [[u.col(a, u.GOLD, True), b] for a, b in notes], color=u.PURPLE))
        u.section("Tips")
        for tip in ("FCFS suffers from the convoy effect: short jobs queue behind a long one.",
                    "SJF/SRTF give the lowest average waiting time but can starve long jobs.",
                    "Round Robin gives the best response time and is fair, but adds context switches."):
            print("  " + u.col("◆ ", u.PINK) + u.col(tip, u.WHITE))

    # ------------------------------------------------------------------ profile / hall of fame
    def profile(self) -> None:
        u.header("Profile")
        p = self.me
        level, title, into, need = level_info(p["xp"])
        acc = f"{100 * p['correct_predictions'] // p['battles']}%" if p["battles"] else "-"
        lines = [u.gradient(self.name, u.CYAN, u.PINK) + u.col(f"   Lv.{level}  {title}", u.GOLD, bold=True),
                 u.hbar(into, need, 30, u.GOLD) + u.col(f"  {into}/{need} XP   (total {p['xp']})", u.GREY),
                 "",
                 f"Battles fought        {u.col(p['battles'], u.WHITE, True)}",
                 f"Prediction accuracy   {u.col(acc, u.WHITE, True)}",
                 f"Scheduler challenges  {u.col(p['challenges'], u.WHITE, True)}   best score {u.col(p['best_challenge'], u.GOLD, True)}",
                 f"Tournaments           {u.col(p['tournaments'], u.WHITE, True)}",
                 f"Quizzes               {u.col(p['quizzes'], u.WHITE, True)}   best {u.col(str(p['best_quiz']) + '/5', u.GOLD, True)}"]
        u.show(u.panel(lines, title="Player card", color=u.PURPLE, min_width=60))

    def hall_of_fame(self) -> None:
        u.header("Hall of Fame")
        players = self.store.data["players"]
        if not players:
            print("  " + u.col("No players yet.", u.GREY))
            return
        medals = [u.GOLD, (200, 205, 220), (205, 127, 50)]
        rows = []
        for i, (name, p) in enumerate(sorted(players.items(), key=lambda kv: -kv[1].get("xp", 0)), 1):
            lvl, title, _, _ = level_info(p.get("xp", 0))
            color = medals[i - 1] if i <= 3 else u.GREY
            rows.append([u.col(f"#{i}", color, True), u.col(name, u.WHITE, True), f"Lv.{lvl} {title}",
                         p.get("xp", 0), p.get("battles", 0), p.get("best_challenge", 0)])
        u.show(u.table(["Rank", "Player", "Level", "XP", "Battles", "Best score"], rows,
                       ["c", "l", "l", "r", "r", "r"], color=u.GOLD))

    def settings(self) -> None:
        u.header("Settings")
        s = self.store.settings
        while True:
            choice = u.menu("SETTINGS", [
                ("1", "Animations", f"Currently {'ON' if s['animations'] else 'OFF'}"),
                ("2", "Round Robin quantum", f"Currently {s['quantum']}"),
                ("3", "Reset all progress", "Deletes every player profile"),
                ("b", "Back", ""),
            ], color=u.ORANGE)
            if choice == "1":
                s["animations"] = not s["animations"]
                u.ANIMATE = s["animations"]
            elif choice == "2":
                s["quantum"] = u.ask_int("New time quantum", 1, 10, default=s["quantum"])
            elif choice == "3":
                if u.ask_yes("Really erase ALL progress?", default=False):
                    keep = dict(s)
                    self.store.reset()
                    self.store.data["settings"].update(keep)
                    self.name = None
                    self.store.save()
                    print("  " + u.col("All profiles erased.", u.RED))
                    self.login()
            else:
                self.store.save()
                return

    def switch_player(self) -> None:
        u.header("Switch Player")
        names = sorted(self.store.data["players"])
        if names:
            print("  " + u.col("Existing players: ", u.GREY) + u.col(", ".join(names), u.WHITE, bold=True))
        raw = u.ask_text("Player name (new or existing)", self.name)
        self.name = raw[:16].strip() or self.name
        self.me
        self.store.data["last_player"] = self.name
        self.store.save()
        print("  " + u.col(f"Welcome, {self.name}!", u.GREEN, bold=True))


def pad_name(name: str) -> str:
    return u.pad(name, 22)
