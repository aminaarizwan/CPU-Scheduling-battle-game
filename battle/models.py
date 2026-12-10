"""Plain data models shared by the scheduler engine and the game UI."""
from dataclasses import dataclass
from typing import List, Tuple

IDLE = "IDLE"
Segment = Tuple[str, int, int]  # (pid or IDLE, start, end)


@dataclass(frozen=True)
class Process:
    pid: str
    arrival: int
    burst: int


@dataclass
class ProcStats:
    pid: str
    arrival: int
    burst: int
    start: int        # first time the process got the CPU
    completion: int
    turnaround: int   # completion - arrival
    waiting: int      # turnaround - burst
    response: int     # start - arrival


@dataclass
class Result:
    algo: str
    gantt: List[Segment]
    stats: List[ProcStats]

    def _avg(self, attr: str) -> float:
        return sum(getattr(s, attr) for s in self.stats) / len(self.stats)

    @property
    def avg_waiting(self) -> float:
        return self._avg("waiting")

    @property
    def avg_turnaround(self) -> float:
        return self._avg("turnaround")

    @property
    def avg_response(self) -> float:
        return self._avg("response")

    @property
    def span(self) -> int:
        return self.gantt[-1][2] - self.gantt[0][1]

    @property
    def busy(self) -> int:
        return sum(e - s for pid, s, e in self.gantt if pid != IDLE)

    @property
    def cpu_util(self) -> float:
        return 100.0 * self.busy / self.span if self.span else 100.0

    @property
    def throughput(self) -> float:
        return len(self.stats) / self.span if self.span else 0.0

    @property
    def context_switches(self) -> int:
        """Number of times the CPU moved from one process to a different one."""
        seq = [pid for pid, _, _ in self.gantt if pid != IDLE]
        return sum(1 for a, b in zip(seq, seq[1:]) if a != b)
