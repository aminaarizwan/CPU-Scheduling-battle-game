"""Terminal UI toolkit: 24-bit colour, gradients, panels, tables, Gantt charts, animations."""
import os
import re
import shutil
import sys
import time
import unicodedata

ANIMATE = True

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
RESET, BOLD, DIM, ITALIC = "\033[0m", "\033[1m", "\033[2m", "\033[3m"

# ---- Neon palette -----------------------------------------------------------------
CYAN = (0, 229, 255)
PINK = (255, 64, 160)
PURPLE = (167, 112, 255)
GOLD = (255, 200, 60)
GREEN = (80, 250, 123)
RED = (255, 85, 85)
ORANGE = (255, 159, 67)
BLUE = (80, 160, 255)
GREY = (130, 135, 160)
WHITE = (236, 240, 255)
DARK = (14, 16, 28)

PALETTE = [
    (255, 107, 129), (72, 219, 251), (254, 202, 87), (29, 209, 161), (165, 94, 234),
    (255, 159, 67), (95, 168, 255), (255, 121, 198), (139, 233, 153), (241, 250, 140),
]


# ---- Basics -----------------------------------------------------------------------
def setup() -> None:
    """Enable ANSI colours on Windows and force UTF-8 output."""
    if os.name == "nt":
        os.system("")
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass


def fg(rgb) -> str:
    return f"\033[38;2;{rgb[0]};{rgb[1]};{rgb[2]}m"


def bg(rgb) -> str:
    return f"\033[48;2;{rgb[0]};{rgb[1]};{rgb[2]}m"


def col(text, rgb, bold=False, dim=False) -> str:
    return f"{BOLD if bold else ''}{DIM if dim else ''}{fg(rgb)}{text}{RESET}"


def visible_len(s: str) -> int:
    """Printed width of a string (ignores colour codes, counts wide emoji as 2)."""
    width = 0
    for ch in ANSI_RE.sub("", s):
        if unicodedata.combining(ch) or unicodedata.category(ch) in ("Mn", "Cf"):
            continue
        width += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return width


def pad(s: str, width: int, align: str = "l") -> str:
    gap = max(0, width - visible_len(s))
    if align == "r":
        return " " * gap + s
    if align == "c":
        left = gap // 2
        return " " * left + s + " " * (gap - left)
    return s + " " * gap


def term_width() -> int:
    return max(64, min(shutil.get_terminal_size((100, 30)).columns, 130))


def clear() -> None:
    if sys.stdout.isatty():
        print("\033[2J\033[3J\033[H", end="")
    else:
        print()


def gradient(text: str, c1, c2, bold=True) -> str:
    n = max(len(text) - 1, 1)
    out = []
    for i, ch in enumerate(text):
        t = i / n
        rgb = tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3))
        out.append(fg(rgb) + ch)
    return (BOLD if bold else "") + "".join(out) + RESET


def sleep(seconds: float) -> None:
    if ANIMATE:
        time.sleep(seconds)


def typewriter(text: str, rgb=WHITE, delay: float = 0.012, indent: int = 2) -> None:
    sys.stdout.write(" " * indent + fg(rgb))
    for ch in text:
        sys.stdout.write(ch)
        sys.stdout.flush()
        if ANIMATE:
            time.sleep(delay)
    sys.stdout.write(RESET + "\n")


def show(lines) -> None:
    print("\n".join(lines))


# ---- Layout pieces ----------------------------------------------------------------
LOGO = [
    " ██████╗██████╗ ██╗   ██╗",
    "██╔════╝██╔══██╗██║   ██║",
    "██║     ██████╔╝██║   ██║",
    "██║     ██╔═══╝ ██║   ██║",
    "╚██████╗██║     ╚██████╔╝",
    " ╚═════╝╚═╝      ╚═════╝ ",
]
LOGO_COLORS = [CYAN, (40, 200, 255), (100, 160, 255), PURPLE, (220, 90, 220), PINK]


def banner() -> None:
    print()
    for line, c in zip(LOGO, LOGO_COLORS):
        print("   " + gradient(line, c, PINK if c != PINK else PURPLE))
    print("   " + gradient("S C H E D U L I N G   B A T T L E   A R E N A", CYAN, PINK))
    print("   " + col("FCFS  ·  SJF  ·  SRTF  ·  Round Robin   —   outsmart the CPU", GREY, dim=True))
    print()


def header(title: str, subtitle: str = "") -> None:
    w = term_width() - 4
    print()
    print("  " + gradient("━" * w, PURPLE, CYAN))
    print("  " + gradient(f" ◆ {title.upper()} ", CYAN, PINK) + (col("  " + subtitle, GREY, dim=True) if subtitle else ""))
    print("  " + gradient("━" * w, CYAN, PURPLE))
    print()


def section(title: str) -> None:
    print()
    print("  " + gradient(f"▌ {title}", PINK, PURPLE))


def panel(lines, title: str = "", color=CYAN, min_width: int = 0, indent: int = 2) -> list:
    if isinstance(lines, str):
        lines = lines.split("\n")
    inner = max([visible_len(line) for line in lines] + [visible_len(title) + 4, min_width])
    w = inner + 2
    b = lambda s: col(s, color)
    if title:
        head = f"─ {title} "
        top = b("╭─ ") + col(title, color, bold=True) + b(" " + "─" * (w - visible_len(head)) + "╮")
    else:
        top = b("╭" + "─" * w + "╮")
    out = [" " * indent + top]
    for line in lines:
        out.append(" " * indent + b("│") + " " + pad(line, inner) + " " + b("│"))
    out.append(" " * indent + b("╰" + "─" * w + "╯"))
    return out


def table(headers, rows, aligns=None, color=CYAN, indent: int = 2) -> list:
    cols = len(headers)
    aligns = aligns or ["l"] * cols
    cells = [[str(c) for c in r] for r in rows]
    widths = [max([visible_len(str(headers[i]))] + [visible_len(r[i]) for r in cells]) for i in range(cols)]
    b = lambda s: col(s, color)
    sp = " " * indent

    def line(l, m, r):
        return sp + b(l + m.join("─" * (w + 2) for w in widths) + r)

    def row(vals, header=False):
        parts = []
        for i, v in enumerate(vals):
            v = col(v, WHITE, bold=True) if header else v
            parts.append(" " + pad(v, widths[i], "c" if header else aligns[i]) + " ")
        return sp + b("│") + b("│").join(parts) + b("│")

    out = [line("╭", "┬", "╮"), row(headers, header=True), line("├", "┼", "┤")]
    out += [row(r) for r in cells]
    out.append(line("╰", "┴", "╯"))
    return out


def color_map(pids) -> dict:
    cm = {pid: PALETTE[i % len(PALETTE)] for i, pid in enumerate(pids)}
    cm["IDLE"] = (60, 62, 80)
    return cm


def tag(pid: str, cmap: dict) -> str:
    """Coloured pill for a process id (used inside tables)."""
    return bg(cmap.get(pid, GREY)) + fg(DARK) + BOLD + f" {pid} " + RESET


def hbar(value: float, maxv: float, width: int = 24, color=CYAN) -> str:
    filled = int(round(width * value / maxv)) if maxv > 0 else 0
    filled = max(0, min(width, filled))
    return col("█" * filled, color) + col("░" * (width - filled), GREY, dim=True)


def hp_bar(hp: int, width: int = 28) -> str:
    ratio = hp / 100
    color = GREEN if ratio > 0.6 else GOLD if ratio > 0.3 else RED
    return hbar(hp, 100, width, color)


def gantt(segments, cmap, indent: int = 2) -> list:
    """Render a colourful Gantt chart, wrapping to the terminal width."""
    if not segments:
        return []
    avail = term_width() - indent - 4
    total = segments[-1][2] - segments[0][1]
    scale = 3 if total <= 16 else 2 if total <= 32 else 1
    blocks = []
    for pid, s, e in segments:
        label = "idle" if pid == "IDLE" else pid
        w = max((e - s) * scale, len(label) + 2, len(str(s)) + 1, len(str(e)) + 1)
        blocks.append((pid, label, s, e, w))
    chunks, cur, used = [], [], 0
    for blk in blocks:
        if cur and used + blk[4] + len(str(blk[3])) + 1 > avail:
            chunks.append(cur)
            cur, used = [], 0
        cur.append(blk)
        used += blk[4]
    if cur:
        chunks.append(cur)
    out = []
    for chunk in chunks:
        top = mid = tim = " " * indent
        for pid, label, s, e, w in chunk:
            rgb = cmap.get(pid, GREY)
            text = fg(GREY) if pid == "IDLE" else fg(DARK)
            top += bg(rgb) + " " * w + RESET
            mid += bg(rgb) + text + BOLD + label.center(w) + RESET
            tim += col(str(s).ljust(w), GREY)
        tim += col(str(chunk[-1][3]), GREY)
        out += [top, mid, top, tim, ""]
    return out


# ---- Animations -------------------------------------------------------------------
def loading(message: str, seconds: float = 0.9, width: int = 28, color=CYAN) -> None:
    if not ANIMATE or not sys.stdout.isatty():
        print("  " + col(f"{message} ... done", GREY))
        return
    steps = 24
    for i in range(steps + 1):
        filled = int(width * i / steps)
        bar = col("█" * filled, color) + col("░" * (width - filled), GREY, dim=True)
        sys.stdout.write(f"\r  {col(message, WHITE)} {bar} {int(100 * i / steps):>3}%")
        sys.stdout.flush()
        time.sleep(seconds / steps)
    sys.stdout.write("\n")


def countdown(label: str = "FIGHT!") -> None:
    for n in ("3", "2", "1"):
        print("  " + gradient(f"   {n}   ", GOLD, ORANGE))
        sleep(0.45)
    print("  " + gradient(f"  ★ {label} ★  ", PINK, GOLD))
    sleep(0.3)


# ---- Input helpers ----------------------------------------------------------------
def _prompt(text: str, hint: str = "") -> str:
    hint_txt = " " + col(f"[{hint}]", GREY) if hint else ""
    return input(f"  {col('❯', PINK, True)} {col(text, WHITE)}{hint_txt}: ").strip()


def ask_int(text: str, lo: int, hi: int, default=None) -> int:
    hint = f"{lo}-{hi}" + (f", Enter={default}" if default is not None else "")
    while True:
        raw = _prompt(text, hint)
        if raw == "" and default is not None:
            return default
        try:
            value = int(raw)
        except ValueError:
            print(col("    ✘ Please enter a whole number.", RED))
            continue
        if lo <= value <= hi:
            return value
        print(col(f"    ✘ Choose a value between {lo} and {hi}.", RED))


def ask_float(text: str):
    while True:
        raw = _prompt(text).replace(",", ".")
        try:
            return float(raw)
        except ValueError:
            print(col("    ✘ Please enter a number (e.g. 4.25).", RED))


def ask_text(text: str, default: str = "") -> str:
    raw = _prompt(text, f"Enter={default}" if default else "")
    return raw or default


def ask_yes(text: str, default: bool = True) -> bool:
    raw = _prompt(text, "Y/n" if default else "y/N").lower()
    if raw == "":
        return default
    return raw.startswith("y")


def menu(title: str, options, color=CYAN) -> str:
    """options: list of (key, label, description). Returns the chosen key."""
    lines = []
    for key, label, desc in options:
        lines.append(col(f"[{key}]", GOLD, bold=True) + " " + col(pad(label, 22), WHITE, bold=True) + col(desc, GREY))
    show(panel(lines, title=title, color=color, min_width=64))
    valid = {k.lower(): k for k, _, _ in options}
    while True:
        raw = _prompt("Select").lower()
        if raw in valid:
            return valid[raw]
        print(col("    ✘ Not an option - pick one of the keys shown above.", RED))


def pause() -> None:
    input(f"\n  {col('↵  Press Enter to continue...', GREY)}")
