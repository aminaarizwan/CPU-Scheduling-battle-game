"""Process workloads: random generator and hand-crafted scenarios."""
import random
from typing import List, Optional

from .models import Process


def make(rows) -> List[Process]:
    """Build processes from (arrival, burst) tuples, naming them P1..Pn."""
    return [Process(f"P{i + 1}", a, b) for i, (a, b) in enumerate(rows)]


def random_workload(rng: Optional[random.Random] = None, n: Optional[int] = None,
                    max_arrival: int = 8, max_burst: int = 9) -> List[Process]:
    rng = rng or random.Random()
    n = n or rng.randint(4, 6)
    rows = [(rng.randint(0, max_arrival), rng.randint(1, max_burst)) for _ in range(n)]
    rows.sort(key=lambda r: r[0])
    base = rows[0][0]
    rows = [(a - base, b) for a, b in rows]  # earliest process always arrives at t=0
    return make(rows)


PRESETS = [
    {
        "name": "The Convoy Effect",
        "desc": "One huge job arrives first and blocks the short ones behind it.",
        "rows": [(0, 20), (1, 2), (2, 3), (3, 1)],
    },
    {
        "name": "Burst Storm",
        "desc": "Everything arrives at t=0 with very different burst times.",
        "rows": [(0, 8), (0, 4), (0, 9), (0, 5), (0, 2)],
    },
    {
        "name": "Late Rush",
        "desc": "A steady job gets interrupted by a wave of tiny late arrivals.",
        "rows": [(0, 9), (4, 2), (5, 1), (6, 3), (7, 1), (12, 4)],
    },
    {
        "name": "Idle Gap",
        "desc": "The CPU runs dry for a while before more work shows up.",
        "rows": [(0, 3), (10, 4), (11, 2), (12, 5)],
    },
    {
        "name": "Textbook Classic",
        "desc": "The classic 4-process example used in most OS courses.",
        "rows": [(0, 8), (1, 4), (2, 9), (3, 5)],
    },
    # --- AI Showcase Scenarios for Exhibition Demo ---
    {
        "name": "🤖 AI Demo: Uniform Batch",
        "desc": "Equal-length jobs arriving steadily — AI picks FCFS to avoid pointless preemption.",
        "rows": [(0, 4), (2, 4), (4, 4), (6, 4), (8, 4)],
    },
    {
        "name": "🤖 AI Demo: Starvation Trap",
        "desc": "Continuous short arrivals that starve a long job under SRTF — AI switches to Round Robin.",
        "rows": [(0, 14), (1, 3), (2, 3), (3, 3), (4, 3), (5, 3)],
    },
    {
        "name": "🤖 AI Demo: Heavy Server Spike",
        "desc": "Mixed heavy & micro-requests — AI picks SRTF to slash average waiting time.",
        "rows": [(0, 16), (1, 1), (2, 2), (3, 1), (4, 2)],
    },
]