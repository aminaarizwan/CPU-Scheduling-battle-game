import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from battle.algorithms import fcfs, round_robin, sjf, srtf  # noqa: E402
from battle.workloads import make  # noqa: E402


def wts(result):
    return {s.pid: s.waiting for s in result.stats}


class AlgorithmTests(unittest.TestCase):
    def test_fcfs_classic(self):
        r = fcfs(make([(0, 24), (0, 3), (0, 3)]))
        self.assertEqual(wts(r), {"P1": 0, "P2": 24, "P3": 27})
        self.assertAlmostEqual(r.avg_waiting, 17.0)

    def test_sjf_same_arrival(self):
        r = sjf(make([(0, 24), (0, 3), (0, 3)]))
        self.assertAlmostEqual(r.avg_waiting, 3.0)

    def test_textbook_fcfs_sjf_srtf(self):
        procs = make([(0, 8), (1, 4), (2, 9), (3, 5)])
        self.assertAlmostEqual(fcfs(procs).avg_waiting, 8.75)
        self.assertAlmostEqual(sjf(procs).avg_waiting, 7.75)
        self.assertAlmostEqual(srtf(procs).avg_waiting, 6.5)

    def test_round_robin(self):
        r = round_robin(make([(0, 24), (0, 3), (0, 3)]), 4)
        self.assertEqual(wts(r), {"P1": 6, "P2": 4, "P3": 7})

    def test_idle_gap(self):
        r = fcfs(make([(0, 3), (10, 4)]))
        self.assertEqual(r.gantt, [("P1", 0, 3), ("IDLE", 3, 10), ("P2", 10, 14)])
        self.assertAlmostEqual(r.cpu_util, 100 * 7 / 14)

    def test_all_processes_finish_with_full_burst(self):
        procs = make([(0, 5), (2, 3), (4, 7), (6, 2), (9, 4)])
        for fn in (fcfs, sjf, srtf, lambda p: round_robin(p, 3)):
            r = fn(procs)
            for p in procs:
                ran = sum(e - s for pid, s, e in r.gantt if pid == p.pid)
                self.assertEqual(ran, p.burst)
            for s in r.stats:
                self.assertGreaterEqual(s.waiting, 0)
                self.assertGreaterEqual(s.response, 0)

    def test_sjf_never_worse_than_fcfs_when_arrivals_equal(self):
        procs = make([(0, 9), (0, 2), (0, 7), (0, 1)])
        self.assertLessEqual(sjf(procs).avg_waiting, fcfs(procs).avg_waiting)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            fcfs([])
        with self.assertRaises(ValueError):
            round_robin(make([(0, 3)]), 0)


if __name__ == "__main__":
    unittest.main()
