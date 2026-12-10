# CPU Scheduling Battle Arena

**Easiest start (opens the WEB dashboard):**
```
python -m pip install -r requirements.txt
python main.py            # or:  python app.py   /   python -m streamlit run app.py
```
Terminal version (optional): `python main.py --terminal`  (or `run_terminal.bat` / `run_terminal.sh`).

## Streamlit web app
```
pip install -r requirements.txt     # streamlit + pandas
streamlit run app.py                # opens http://localhost:8501
```
Windows: double-click `run_web.bat`. Linux/macOS: `./run_web.sh`.

Pages (sidebar): Home dashboard, Simulator, Battle Arena (animated fight with HP bars), Beat the Scheduler
(click which process runs next), Tournament, Quiz Challenge, Learn, Profile & Leaderboard.
The Simulator can replay the Gantt chart step by step and download the results as CSV.
Settings (sidebar): player name, Round Robin quantum, animations. Progress (XP, levels) is saved in `data/save.json`.
The dark neon theme is in `.streamlit/config.toml` and `webui/theme.py`.

### If the page is blank or something fails
1. **Unzip the folder first** (do not run from inside the zip) and run the commands from inside `cpu_scheduling_battle`.
2. Use `python -m streamlit run app.py` (works even if `streamlit` is not on PATH).
3. The first start can take 10-20 seconds. You should see "Loading CPU Battle Arena..." and then the dashboard.
4. Run `python check_setup.py` - it tests every page without a browser and prints exactly what is wrong.
5. Try another browser (Chrome) or a hard refresh (Ctrl+Shift+R). Check the terminal for red error text.

---

A colourful, game-style **Operating Systems project** written in pure Python (no external libraries).
Pit CPU scheduling algorithms against each other, play the scheduler yourself, and learn how
FCFS, SJF, SRTF and Round Robin really behave - with premium true-colour terminal graphics.

## Terminal version
Requires **Python 3.8+**. Use a modern terminal (Windows Terminal, VS Code terminal, macOS Terminal, any Linux terminal).

```
python main.py --terminal            # start the terminal game
python main.py --terminal --no-anim  # skip animations
python main.py --terminal --reset    # erase saved progress
```
Windows: double-click `run_windows.bat`. Linux/macOS: `./run.sh`.

## Algorithms
| Key  | Algorithm                       | Type           |
|------|---------------------------------|----------------|
| FCFS | First Come First Serve          | Non-preemptive |
| SJF  | Shortest Job First              | Non-preemptive |
| SRTF | Shortest Remaining Time First   | Preemptive     |
| RR   | Round Robin (configurable quantum) | Preemptive  |

## Game modes
1. **Battle Arena** - choose two algorithms and a workload, predict the winner, then watch a 5-round
   animated fight (avg waiting, turnaround, response, context switches, CPU utilization) with HP bars.
2. **Beat the Scheduler** - YOU choose which ready process runs next; you are graded against SJF and FCFS.
3. **Tournament** - all four algorithms on one workload, ranked with a champion.
4. **Quiz Challenge** - 5 calculation questions (waiting / turnaround / completion times).
5. **Simulator** - run one algorithm and study the colour Gantt chart and per-process table.
6. **Learn** - concise explanation of each algorithm and formula.
7. **Profile / Hall of Fame** - XP, levels (Rookie Scheduler -> OS Legend), stats and leaderboard.
8. **Settings** - animations on/off, Round Robin quantum, reset progress.

Workloads can be **random**, **hand-crafted scenarios** (Convoy Effect, Idle Gap, ...) or **custom** input.

## Formulas used
- Turnaround Time = Completion - Arrival
- Waiting Time = Turnaround - Burst
- Response Time = First CPU time - Arrival
- CPU Utilization = Busy time / Total time

Tie-breaking: equal arrival -> listed first; equal burst -> earlier arrival first.
Round Robin: newly arrived processes join the queue before a preempted process.

## Project structure
```
main.py                 terminal game entry point
app.py                  Streamlit web app entry point
webui/                  Streamlit UI: theme.py (CSS/components), common.py (state), views.py (pages)
.streamlit/config.toml  dark theme
requirements.txt        streamlit, pandas
battle/
  models.py             Process, ProcStats, Result data classes
  algorithms.py         FCFS, SJF, SRTF, Round Robin engine
  workloads.py          random generator + preset scenarios
  ui.py                 colours, gradients, panels, tables, Gantt chart, animations
  game.py               all game modes and menus
  storage.py            JSON save file (players, XP, settings)
tests/test_algorithms.py   unit tests  ->  python -m unittest discover -s tests -v
data/save.json          created automatically on first run
```
