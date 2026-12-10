"""CPU scheduling algorithms.

Every algorithm takes a list of ``Process`` objects and returns a ``Result``
containing the Gantt chart and per-process statistics.

Tie-breaking rules (so results are deterministic and match textbooks):
- equal arrival  -> the process listed first goes first
- equal burst    -> the process that arrived earlier goes first
"""
from collections import deque
from typing import Callable, Dict, List

from .models import IDLE, Process, ProcStats, Result, Segment


def _validate(procs: List[Process]) -> None:
    if not procs:
        raise ValueError("At least one process is required.")
    for p in procs:
        if p.burst <= 0:
            raise ValueError(f"{p.pid}: burst time must be positive.")
        if p.arrival < 0:
            raise ValueError(f"{p.pid}: arrival time cannot be negative.")


def _add(gantt: List[Segment], pid: str, start: int, end: int) -> None:
    """Append a segment, merging with the previous one if it is contiguous."""
    if end <= start:
        return
    if gantt and gantt[-1][0] == pid and gantt[-1][2] == start:
        gantt[-1] = (pid, gantt[-1][1], end)
    else:
        gantt.append((pid, start, end))


def build_result(name: str, procs: List[Process], gantt: List[Segment]) -> Result:
    """Derive every statistic from a Gantt chart (works for manual schedules too)."""
    first: Dict[str, int] = {}
    last: Dict[str, int] = {}
    for pid, s, e in gantt:
        if pid == IDLE:
            continue
        first.setdefault(pid, s)
        last[pid] = e
    stats = []
    for p in procs:
        ct = last[p.pid]
        tat = ct - p.arrival
        stats.append(ProcStats(p.pid, p.arrival, p.burst, first[p.pid], ct,
                               tat, tat - p.burst, first[p.pid] - p.arrival))
    return Result(name, list(gantt), stats)


# --------------------------------------------------------------------------- FCFS
def fcfs(procs: List[Process]) -> Result:
    _validate(procs)
    order = sorted(procs, key=lambda p: p.arrival)  # stable sort
    t = order[0].arrival
    g: List[Segment] = []
    for p in order:
        if t < p.arrival:
            _add(g, IDLE, t, p.arrival)
            t = p.arrival
        _add(g, p.pid, t, t + p.burst)
        t += p.burst
    return build_result("FCFS", procs, g)


# --------------------------------------------------------------------------- SJF
def sjf(procs: List[Process]) -> Result:
    """Shortest Job First (non-preemptive)."""
    _validate(procs)
    pending = sorted(procs, key=lambda p: p.arrival)
    t = pending[0].arrival
    g: List[Segment] = []
    while pending:
        ready = [p for p in pending if p.arrival <= t]
        if not ready:
            nxt = min(p.arrival for p in pending)
            _add(g, IDLE, t, nxt)
            t = nxt
            continue
        p = min(ready, key=lambda q: (q.burst, q.arrival))
        _add(g, p.pid, t, t + p.burst)
        t += p.burst
        pending.remove(p)
    return build_result("SJF", procs, g)


# --------------------------------------------------------------------------- SRTF
def srtf(procs: List[Process]) -> Result:
    """Shortest Remaining Time First (preemptive SJF)."""
    _validate(procs)
    remaining = {p.pid: p.burst for p in procs}
    t = min(p.arrival for p in procs)
    g: List[Segment] = []
    left = len(procs)
    while left:
        ready = [p for p in procs if p.arrival <= t and remaining[p.pid] > 0]
        if not ready:
            nxt = min(p.arrival for p in procs if remaining[p.pid] > 0)
            _add(g, IDLE, t, nxt)
            t = nxt
            continue
        p = min(ready, key=lambda q: (remaining[q.pid], q.arrival))
        run = remaining[p.pid]
        future = [q.arrival for q in procs if q.arrival > t and remaining[q.pid] > 0]
        if future:  # run only until the next arrival, then re-evaluate
            run = min(run, min(future) - t)
        _add(g, p.pid, t, t + run)
        t += run
        remaining[p.pid] -= run
        if remaining[p.pid] == 0:
            left -= 1
    return build_result("SRTF", procs, g)


# --------------------------------------------------------------------------- Round Robin
def round_robin(procs: List[Process], quantum: int = 2) -> Result:
    if quantum <= 0:
        raise ValueError("Time quantum must be positive.")
    _validate(procs)
    order = sorted(procs, key=lambda p: p.arrival)
    remaining = {p.pid: p.burst for p in procs}
    queue: deque = deque()
    t = order[0].arrival
    idx = 0
    n = len(order)
    g: List[Segment] = []
    done = 0
    while idx < n and order[idx].arrival <= t:
        queue.append(order[idx])
        idx += 1
    while done < n:
        if not queue:  # CPU idle until the next arrival
            nxt = order[idx].arrival
            _add(g, IDLE, t, nxt)
            t = nxt
            while idx < n and order[idx].arrival <= t:
                queue.append(order[idx])
                idx += 1
            continue
        p = queue.popleft()
        run = min(quantum, remaining[p.pid])
        _add(g, p.pid, t, t + run)
        t += run
        remaining[p.pid] -= run
        while idx < n and order[idx].arrival <= t:  # newcomers join before the preempted job
            queue.append(order[idx])
            idx += 1
        if remaining[p.pid] > 0:
            queue.append(p)
        else:
            done += 1
    return build_result(f"RR (q={quantum})", procs, g)


# --------------------------------------------------------------------------- AI Meta-Scheduler
def ai_boss(procs: List[Process], quantum: int = 2) -> Result:
    """AI Meta-Scheduler that inspects workload features and picks the best algorithm."""
    _validate(procs)
    from .ai_scheduler import predict_best_algorithm

    chosen, confidence, _ = predict_best_algorithm(procs)
    res = round_robin(procs, quantum) if chosen == "RR" else REGISTRY[chosen](procs)
    res.name = f"AI Boss ({chosen} · {confidence:.0f}%)"
    return res


REGISTRY: Dict[str, Callable[[List[Process]], Result]] = {
    "FCFS": fcfs,
    "SJF": sjf,
    "SRTF": srtf,
}


def run_algorithm(key: str, procs: List[Process], quantum: int = 2) -> Result:
    if key == "RR":
        return round_robin(procs, quantum)
    if key in ("AI", "AI Boss", "🤖 AI Boss"):
        return ai_boss(procs, quantum)
    return REGISTRY[key](procs)