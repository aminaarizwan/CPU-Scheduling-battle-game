"""Premium dark/neon theme + small HTML component helpers for Streamlit.

All helpers return HTML strings (single line, no blank lines) so they can be
rendered with ``st.markdown(html, unsafe_allow_html=True)``.
"""
import html

import streamlit as st

PALETTE = ["#ff6b81", "#48dbfb", "#feca57", "#1dd1a1", "#a55eea",
           "#ff9f43", "#5fa8ff", "#ff79c6", "#8be99a", "#f1fa8c"]
IDLE_COLOR = "#3a3e5c"
GOLD, PINK, CYAN, GREEN, RED, PURPLE, GREY = (
    "#ffc83c", "#ff40a0", "#00e5ff", "#50fa7b", "#ff5555", "#a770ff", "#8f96c9")

CSS = """
<style>
.stApp{background:radial-gradient(1100px 600px at 8% -10%,#1d2252 0%,#0b0d1a 58%) fixed;}
#MainMenu,footer{visibility:hidden;}
header[data-testid="stHeader"]{background:transparent;}
.block-container{padding-top:2rem;max-width:1180px;}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#10132b,#0b0d1a);border-right:1px solid #232850;}
h1,h2,h3{letter-spacing:.3px;}
.stButton>button,.stFormSubmitButton>button{border-radius:12px;border:1px solid #4a52b8;background:linear-gradient(90deg,#6a3df0,#e83e9c);color:#fff;font-weight:700;padding:.55rem 1.1rem;transition:transform .12s ease,box-shadow .12s ease;}
.stButton>button:hover,.stFormSubmitButton>button:hover{transform:translateY(-2px);box-shadow:0 8px 22px rgba(232,62,156,.35);border-color:#ff79c6;color:#fff;}
.hero{border-radius:22px;padding:30px 34px;margin-bottom:18px;background:linear-gradient(120deg,#1a1f55 0%,#3b1d6e 50%,#7a1f68 100%);border:1px solid #3a4190;box-shadow:0 10px 40px rgba(106,61,240,.25);}
.hero h1{margin:0;font-size:2.3rem;font-weight:900;background:linear-gradient(90deg,#00e5ff,#ff40a0);-webkit-background-clip:text;background-clip:text;color:transparent;}
.hero p{margin:.35rem 0 0 0;color:#c4c9f0;font-size:1.02rem;}
.card{background:linear-gradient(145deg,#171b3d,#10132b);border:1px solid #2a3070;border-radius:16px;padding:15px 18px;}
.card .lbl{color:#8f96c9;font-size:.74rem;text-transform:uppercase;letter-spacing:1.2px;}
.card .val{font-size:1.85rem;font-weight:800;line-height:1.25;}
.card .sub{color:#8f96c9;font-size:.8rem;}
.algo-card{border-left:4px solid var(--c);}
.algo-card h4{margin:0 0 4px 0;color:var(--c);font-size:1.15rem;}
.algo-card .kind{font-size:.72rem;letter-spacing:1px;text-transform:uppercase;color:#8f96c9;}
.algo-card p{margin:.5rem 0 0 0;color:#d6daf7;font-size:.92rem;}
.sec{margin:22px 0 8px 0;font-size:1.15rem;font-weight:800;background:linear-gradient(90deg,#ff40a0,#a770ff);-webkit-background-clip:text;background-clip:text;color:transparent;}
.pill{display:inline-block;padding:2px 11px;border-radius:999px;font-weight:800;color:#0e1020;font-size:.85rem;}
.badge{display:inline-block;padding:3px 12px;border-radius:999px;background:#2a2150;border:1px solid #5b49b5;color:#ffd77a;font-weight:700;font-size:.82rem;}
.gantt-wrap{overflow-x:auto;padding:8px 2px 4px 2px;}
.gantt{display:flex;width:100%;}
.seg{flex-shrink:1;min-width:42px;padding-right:2px;box-sizing:border-box;}
.blk{height:54px;border-radius:9px;display:flex;align-items:center;justify-content:center;font-weight:900;color:#0e1020;font-size:1rem;box-shadow:inset 0 -6px 12px rgba(0,0,0,.18),0 3px 10px rgba(0,0,0,.35);}
.blk.idle{color:#8f96c9;font-weight:600;font-size:.8rem;background-image:repeating-linear-gradient(45deg,#3a3e5c,#3a3e5c 6px,#2c2f49 6px,#2c2f49 12px);}
.tick{display:flex;justify-content:space-between;color:#8f96c9;font-size:.76rem;padding-top:5px;}
.tbl{width:100%;border-collapse:separate;border-spacing:0;border-radius:14px;overflow:hidden;border:1px solid #2a3070;font-size:.92rem;}
.tbl th{background:#1b2050;color:#c4c9f0;text-transform:uppercase;font-size:.72rem;letter-spacing:1px;padding:10px 12px;}
.tbl td{padding:9px 12px;background:#12152f;border-top:1px solid #20255a;color:#e8ecff;}
.tbl tr:hover td{background:#181c40;}
.tbl tr.total td{background:#1b2050;font-weight:800;color:#ffc83c;}
.tbl .l{text-align:left}.tbl .c{text-align:center}.tbl .r{text-align:right}
.brow{display:flex;align-items:center;gap:12px;margin:7px 0;}
.brow .nm{width:76px;font-weight:800;}
.brow .trk{flex:1;height:14px;border-radius:99px;background:#1b1f45;overflow:hidden;}
.brow .fill{height:100%;border-radius:99px;}
.brow .num{width:84px;text-align:right;font-weight:800;}
.arena{display:flex;gap:18px;align-items:stretch;margin:6px 0 14px 0;}
.fighter{flex:1;background:linear-gradient(145deg,#171b3d,#10132b);border:2px solid var(--c);border-radius:18px;padding:16px 20px;box-shadow:0 0 24px color-mix(in srgb,var(--c) 30%,transparent);}
.fighter .nm{font-size:1.6rem;font-weight:900;color:var(--c);}
.fighter .full{color:#8f96c9;font-size:.82rem;margin-bottom:8px;}
.hp{height:18px;border-radius:99px;background:#1b1f45;overflow:hidden;}
.hp>div{height:100%;border-radius:99px;transition:width .6s ease;}
.vs{display:flex;align-items:center;font-size:1.6rem;font-weight:900;color:#ffc83c;}
.round{background:#12152f;border:1px solid #2a3070;border-radius:14px;padding:12px 16px;margin:8px 0;}
.round .rt{font-weight:800;color:#fff;} .round .rm{color:#8f96c9;font-size:.8rem;}
.victory{text-align:center;border-radius:20px;padding:22px;margin:16px 0;border:2px solid #ffc83c;background:linear-gradient(120deg,#3b2a0a,#4a1d5e);box-shadow:0 0 36px rgba(255,200,60,.3);}
.victory .t{font-size:1.9rem;font-weight:900;background:linear-gradient(90deg,#ffc83c,#ff40a0);-webkit-background-clip:text;background-clip:text;color:transparent;}
.xpbar{height:12px;border-radius:99px;background:#1b1f45;overflow:hidden;margin-top:6px;}
.xpbar>div{height:100%;background:linear-gradient(90deg,#ffc83c,#ff40a0);border-radius:99px;}
.grade{font-size:3.4rem;font-weight:900;line-height:1;background:linear-gradient(90deg,#ffc83c,#ff40a0);-webkit-background-clip:text;background-clip:text;color:transparent;}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def md(html_str: str) -> None:
    st.markdown(html_str, unsafe_allow_html=True)


def esc(text) -> str:
    return html.escape(str(text))


def color_map(pids) -> dict:
    cm = {pid: PALETTE[i % len(PALETTE)] for i, pid in enumerate(pids)}
    cm["IDLE"] = IDLE_COLOR
    return cm


# ---- Components -------------------------------------------------------------------
def hero(title: str, subtitle: str = "") -> None:
    md(f'<div class="hero"><h1>{esc(title)}</h1><p>{esc(subtitle)}</p></div>')


def section(title: str) -> None:
    md(f'<div class="sec">{esc(title)}</div>')


def card(label: str, value, color: str = "#e8ecff", sub: str = "") -> str:
    sub_html = f'<div class="sub">{esc(sub)}</div>' if sub else ""
    return (f'<div class="card"><div class="lbl">{esc(label)}</div>'
            f'<div class="val" style="color:{color}">{esc(value)}</div>{sub_html}</div>')


def pill(pid: str, cmap: dict) -> str:
    return f'<span class="pill" style="background:{cmap.get(pid, GREY)}">{esc(pid)}</span>'


def html_table(headers, rows, aligns=None, total_last: bool = False) -> str:
    """rows hold ready-made HTML/text cells."""
    aligns = aligns or ["l"] * len(headers)
    head = "".join(f'<th class="{aligns[i]}">{esc(h)}</th>' for i, h in enumerate(headers))
    body = []
    for ri, row in enumerate(rows):
        cls = ' class="total"' if total_last and ri == len(rows) - 1 else ""
        body.append(f"<tr{cls}>" + "".join(f'<td class="{aligns[i]}">{c}</td>' for i, c in enumerate(row)) + "</tr>")
    return f'<table class="tbl"><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table>'


def gantt_html(segments, cmap) -> str:
    parts = []
    last = len(segments) - 1
    for i, (pid, s, e) in enumerate(segments):
        idle = pid == "IDLE"
        label = "idle" if idle else esc(pid)
        end = f"<span>{e}</span>" if i == last else ""
        parts.append(
            f'<div class="seg" style="flex:{e - s} 1 0">'
            f'<div class="blk{" idle" if idle else ""}" style="background:{cmap.get(pid, GREY)}">{label}</div>'
            f'<div class="tick"><span>{s}</span>{end}</div></div>')
    return f'<div class="gantt-wrap"><div class="gantt">{"".join(parts)}</div></div>'


def bar_row(name: str, value: float, maxv: float, color: str, text: str) -> str:
    pct = 0 if maxv <= 0 else max(2, min(100, round(100 * value / maxv)))
    return (f'<div class="brow"><div class="nm" style="color:{color}">{esc(name)}</div>'
            f'<div class="trk"><div class="fill" style="width:{pct}%;background:{color}"></div></div>'
            f'<div class="num">{esc(text)}</div></div>')


def hp_color(hp: int) -> str:
    return GREEN if hp > 60 else GOLD if hp > 30 else RED


def fighter_html(key: str, full: str, color: str, hp: int, wins: int) -> str:
    return (f'<div class="fighter" style="--c:{color}"><div class="nm">{esc(key)}</div>'
            f'<div class="full">{esc(full)}</div>'
            f'<div class="hp"><div style="width:{hp}%;background:{hp_color(hp)}"></div></div>'
            f'<div style="display:flex;justify-content:space-between;margin-top:6px;color:#c4c9f0;font-size:.85rem">'
            f'<span>HP {hp}/100</span><span>Rounds won: <b>{wins}</b></span></div></div>')


def arena_html(a_html: str, b_html: str) -> str:
    return f'<div class="arena">{a_html}<div class="vs">VS</div>{b_html}</div>'


def xp_bar(into: int, need: int) -> str:
    pct = round(100 * into / need) if need else 0
    return f'<div class="xpbar"><div style="width:{pct}%"></div></div>'
