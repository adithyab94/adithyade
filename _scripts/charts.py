"""Builds the inline SVG charts in _includes/charts/ for the blog posts.

Run:  python3 _scripts/charts.py
Colours and fonts come from post.css (classes m-a, m-b, m-ctx, grid, ...), so the
SVGs carry no hard-coded styling. Every number is copied from the project reports.
"""
from pathlib import Path
from html import escape
import math

OUT = Path(__file__).resolve().parents[1] / "_includes" / "charts"
W = 680


def svg(name, h, body, label):
    OUT.mkdir(parents=True, exist_ok=True)
    s = (f'<svg class="chart" viewBox="0 0 {W} {h}" role="img" aria-label="{escape(label)}" '
         f'xmlns="http://www.w3.org/2000/svg">\n{body}\n</svg>\n')
    (OUT / f"{name}.svg").write_text(s)


def text(x, y, s, cls="", anchor="start", extra=""):
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{c}{extra}>{escape(s)}</text>'


def vbar(x, w, y0, y1, cls, r=3):
    """Vertical bar from baseline y0 to value y1, rounded only at the data end."""
    top, bot = min(y0, y1), max(y0, y1)
    h = bot - top
    r = min(r, w / 2, h)
    if y1 <= y0:   # grows up
        return (f'<path class="{cls}" d="M{x:.1f},{bot:.1f} V{top + r:.1f} Q{x:.1f},{top:.1f} {x + r:.1f},{top:.1f} '
                f'H{x + w - r:.1f} Q{x + w:.1f},{top:.1f} {x + w:.1f},{top + r:.1f} V{bot:.1f} Z"/>')
    return (f'<path class="{cls}" d="M{x:.1f},{top:.1f} V{bot - r:.1f} Q{x:.1f},{bot:.1f} {x + r:.1f},{bot:.1f} '
            f'H{x + w - r:.1f} Q{x + w:.1f},{bot:.1f} {x + w:.1f},{bot - r:.1f} V{top:.1f} Z"/>')


def hbar(x0, x1, y, h, cls, r=3, round_start=False):
    r = min(r, h / 2, (x1 - x0) / 2)
    if round_start:
        return f'<rect class="{cls}" x="{x0:.1f}" y="{y:.1f}" width="{x1 - x0:.1f}" height="{h:.1f}" rx="{r:.1f}"/>'
    return (f'<path class="{cls}" d="M{x0:.1f},{y:.1f} H{x1 - r:.1f} Q{x1:.1f},{y:.1f} {x1:.1f},{y + r:.1f} '
            f'V{y + h - r:.1f} Q{x1:.1f},{y + h:.1f} {x1 - r:.1f},{y + h:.1f} H{x0:.1f} Z"/>')


def mark(title, *parts, hit=None):
    h = f'<rect class="hit" x="{hit[0]:.1f}" y="{hit[1]:.1f}" width="{hit[2]:.1f}" height="{hit[3]:.1f}"/>' if hit else ""
    return f'<g class="mark"><title>{escape(title)}</title>{"".join(parts)}{h}</g>'


def legend(items, x, y):
    out, cx = [], x
    for cls, label in items:
        out.append(f'<rect class="{cls}" x="{cx:.1f}" y="{y - 9:.1f}" width="10" height="10" rx="2"/>')
        out.append(text(cx + 16, y, label, "t-ink"))
        cx += 16 + 7.2 * len(label) + 26
    return "".join(out)


def yaxis(L, R, y_of, ticks, fmt):
    out = []
    for t in ticks:
        y = y_of(t)
        out.append(f'<line class="grid" x1="{L}" x2="{R}" y1="{y:.1f}" y2="{y:.1f}"/>')
        out.append(text(L - 8, y + 4, fmt(t), anchor="end"))
    return "".join(out)


# ─────────────────────────── smolvlm2-act ───────────────────────────

def smol_identifiability():
    H, L, R, T, B = 300, 52, W - 12, 34, 248
    vals = [("LIBERO-Goal", "what I train on", 4.7, "m-a"),
            ("LIBERO-Spatial", "", 91.2, "m-ctx"),
            ("LIBERO-Object", "", 100.0, "m-ctx")]
    y_of = lambda v: B - (B - T) * v / 110
    body = [text(L, 14, "task named from the first frame, % of episodes", "t-title")]
    body.append(yaxis(L, R, y_of, [0, 25, 50, 75, 100], lambda t: f"{t}"))
    step = (R - L) / 3
    bw = 92
    for i, (name, sub, v, cls) in enumerate(vals):
        cx = L + step * (i + 0.5)
        body.append(mark(f"{name}: {v}%", vbar(cx - bw / 2, bw, B, y_of(v), cls),
                         text(cx, min(y_of(v), y_of(10)) - 8, f"{v:.1f}%", "t-ink", "middle"),
                         hit=(cx - step / 2, T, step, B - T)))
        body.append(text(cx, B + 20, name, "t-ink", "middle"))
        if sub:
            body.append(text(cx, B + 36, sub, "", "middle"))
    y10 = y_of(10)
    body.append(f'<line class="ref" x1="{L}" x2="{R}" y1="{y10:.1f}" y2="{y10:.1f}"/>')
    body.append(text(L + step, y10 - 6, "chance, 10%", "", "middle"))
    body.append(f'<line class="axis" x1="{L}" x2="{R}" y1="{B}" y2="{B}"/>')
    svg("smol-identifiability", H, "\n".join(body),
        "Bar chart. A nearest-neighbour probe on 24 by 24 thumbnails names the task from the first frame "
        "in 4.7% of LIBERO-Goal episodes (below the 10% chance line), 91.2% of LIBERO-Spatial and 100% of LIBERO-Object.")


def smol_window():
    H, L, R, T, B = 300, 52, W - 16, 34, 252
    offs = [0, 1, 2, 3, 4, 6, 8, 10, 16, 30, 80]
    vals = [7.6, 7.6, 9.9, 13.4, 19.8, 33.7, 51.2, 55.2, 76.2, 83.1, 96.4]
    f = lambda x: x / 10 if x <= 10 else 1 + math.log10(x / 10)   # symlog, linear below 10
    fmax = f(80)
    x_of = lambda x: L + (R - L) * f(x) / fmax
    y_of = lambda v: B - (B - T) * v / 105
    body = [text(L, 14, "task named from pixels, % of episodes", "t-title")]
    body.append(f'<rect class="band" x="{x_of(0):.1f}" y="{T}" width="{x_of(8) - x_of(0):.1f}" height="{B - T}"/>')
    body.append(text(x_of(0) + 10, T + 18, "first 8 frames:", "t-ink"))
    body.append(text(x_of(0) + 10, T + 34, "only the sentence", "t-ink"))
    body.append(text(x_of(0) + 10, T + 50, "says which task", "t-ink"))
    body.append(yaxis(L, R, y_of, [0, 25, 50, 75, 100], lambda t: f"{t}"))
    y10 = y_of(10)
    body.append(f'<line class="ref" x1="{L}" x2="{R}" y1="{y10:.1f}" y2="{y10:.1f}"/>')
    body.append(text(R, y10 - 6, "chance, 10%", "", "end"))
    pts = " ".join(f"{x_of(o):.1f},{y_of(v):.1f}" for o, v in zip(offs, vals))
    body.append(f'<polyline class="l-a" points="{pts}"/>')
    for o, v in zip(offs, vals):
        body.append(mark(f"frame {o}: {v}%", f'<circle class="dot-a" cx="{x_of(o):.1f}" cy="{y_of(v):.1f}" r="4.5"/>',
                         hit=(x_of(o) - 12, T, 24, B - T)))
    body.append(text(x_of(80) - 8, y_of(96.4) + 20, "96%", "t-ink", "end"))
    body.append(f'<line class="axis" x1="{L}" x2="{R}" y1="{B}" y2="{B}"/>')
    for t in [0, 2, 4, 8, 16, 30, 80]:
        body.append(text(x_of(t), B + 18, str(t), "", "middle"))
    body.append(text((L + R) / 2, B + 40, "frame within the episode (log scale past 10)", "", "middle"))
    svg("smol-window", H + 10, "\n".join(body),
        "Line chart. How often a pixel probe names the task, by frame within the episode: about 8% at frame 0, "
        "51% by frame 8, 76% by frame 16 and 96% by frame 80.")


def smol_modality():
    H, L, R, T, B = 330, 52, W - 12, 64, 262
    groups = [("Run 1", "uniform", 0.64, 0.099), ("Run 3b", "more scenes", 0.50, 0.012),
              ("Run 4", "all frames", 1.18, 0.45), ("Run 4", "first 8 frames", 0.88, 0.98)]
    y_of = lambda v: B - (B - T) * v / 1.35
    body = [text(L, 14, "loss increase when one input is corrupted, nats", "t-title")]
    body.append(legend([("m-a", "corrupt the camera images"), ("m-b", "corrupt the instruction")], L, 40))
    body.append(yaxis(L, R, y_of, [0, 0.25, 0.5, 0.75, 1.0, 1.25], lambda t: f"{t:g}"))
    step = (R - L) / 4
    bw = 40
    for i, (run, sub, a, b) in enumerate(groups):
        cx = L + step * (i + 0.5)
        xa, xb = cx - bw - 1, cx + 1
        body.append(mark(f"{run} ({sub}), images: {a}", vbar(xa, bw, B, y_of(a), "m-a"),
                         text(xa + bw / 2, y_of(a) - 7, f"{a:g}", "t-ink", "middle"),
                         hit=(xa - 4, T, bw + 5, B - T)))
        body.append(mark(f"{run} ({sub}), instruction: {b}", vbar(xb, bw, B, y_of(b), "m-b"),
                         text(xb + bw / 2, y_of(b) - 7, f"{b:g}", "t-ink", "middle"),
                         hit=(xb, T, bw + 5, B - T)))
        body.append(text(cx, B + 20, run, "t-ink", "middle"))
        body.append(text(cx, B + 36, sub, "", "middle"))
    body.append(f'<line class="axis" x1="{L}" x2="{R}" y1="{B}" y2="{B}"/>')
    svg("smol-modality", H + 6, "\n".join(body),
        "Grouped bar chart of the loss increase from corrupting the images versus the instruction. "
        "Run 1: 0.64 vs 0.099. Run 3b: 0.50 vs 0.012. Run 4, all frames: 1.18 vs 0.45. "
        "Run 4, first eight frames: 0.88 vs 0.98, the only case where the instruction matters more.")


# ─────────────────────────── glove-gap ───────────────────────────

def glove_detection():
    H, L, R, T = 250, 150, W - 40, 54
    rows = [("MediaPipe", [("synthetic gloves", 87, 90, "m-b"), ("real gloves", 94, 94, "m-a")]),
            ("WiLoR", [("synthetic gloves", 0, 4, "m-b"), ("real gloves", 35, 48, "m-a")])]
    x_of = lambda v: L + (R - L) * v / 100
    body = [text(0, 14, "drop in hands detected vs bare hands, percentage points", "t-title")]
    body.append(legend([("m-b", "synthetic gloves"), ("m-a", "real gloves")], 0, 40))
    for t in [0, 25, 50, 75, 100]:
        body.append(f'<line class="grid" x1="{x_of(t):.1f}" x2="{x_of(t):.1f}" y1="{T}" y2="{H - 34}"/>')
        body.append(text(x_of(t), H - 16, f"−{t}" if t else "0", "", "middle"))
    y, bh = T + 10, 22
    for model, series in rows:
        body.append(text(0, y + bh + 4, model, "t-ink"))
        for label, lo, hi, cls in series:
            parts = [hbar(x_of(0), x_of(max(lo, 0.6)), y, bh, cls)]
            if hi > lo:
                parts.append(f'<rect class="{cls}" x="{x_of(lo):.1f}" y="{y:.1f}" width="{x_of(hi) - x_of(lo):.1f}" '
                             f'height="{bh}" rx="3" opacity="0.4"/>')
            val = f"−{lo} to −{hi}" if hi > lo else f"−{hi}"
            parts.append(text(x_of(hi) + 8, y + bh - 6, val, "t-ink"))
            body.append(mark(f"{model}, {label}: {val} pp", *parts, hit=(L, y - 2, R - L, bh + 4)))
            y += bh + 6
        y += 18
    body.append(f'<line class="axis" x1="{x_of(0):.1f}" x2="{x_of(0):.1f}" y1="{T}" y2="{H - 34}"/>')
    svg("glove-detection", H, "\n".join(body),
        "Bar chart of the drop in hand detection compared with bare hands. MediaPipe: 87 to 90 points with "
        "synthetic gloves, 94 with real gloves. WiLoR: 0 to 4 points with synthetic gloves, 35 to 48 with real gloves.")


GLOVES = [("G0", "bare"), ("G1", "thin|nitrile"), ("G2", "grey|knit"),
          ("G3a", "dark|insulated"), ("G3b", "+4 px|outline"), ("G4", "bright|insulated")]


def glove_labels(cx, y, code, name):
    out = [text(cx, y, code, "t-ink", "middle")]
    for k, line in enumerate(name.split("|")):
        out.append(text(cx, y + 16 * (k + 1), line, "", "middle"))
    return "".join(out)


def glove_depth():
    H, L, R, T, B = 330, 52, W - 12, 40, 280
    vals = [4, 41, -28, -45, -124, -41]
    lo, hi = -140, 60
    y_of = lambda v: T + (B - T) * (hi - v) / (hi - lo)
    body = [text(L, 14, "single-camera wrist depth error, mm (below zero = hand placed too close)", "t-title")]
    body.append(yaxis(L, R, y_of, [-120, -80, -40, 0, 40], lambda t: f"{t:+d}" if t else "0"))
    step = (R - L) / 6
    bw = 50
    for i, ((code, name), v) in enumerate(zip(GLOVES, vals)):
        cx = L + step * (i + 0.5)
        cls = "m-ctx" if code == "G0" else "m-a"
        ty = y_of(v) - 8 if v > 0 else y_of(v) + 18
        body.append(mark(f"{code} {name.replace('|', ' ')}: {v:+d} mm", vbar(cx - bw / 2, bw, y_of(0), y_of(v), cls),
                         text(cx, ty, f"{v:+d}", "t-ink", "middle"),
                         hit=(cx - step / 2, T, step, B - T)))
        body.append(glove_labels(cx, B + 22, code, name))
    z = y_of(0)
    body.append(f'<line class="axis" x1="{L}" x2="{R}" y1="{z:.1f}" y2="{z:.1f}"/>')
    svg("glove-depth", H + 34, "\n".join(body),
        "Bar chart of single-camera wrist depth error by glove: bare +4 mm, thin nitrile +41, grey knit −28, "
        "dark insulated −45, dark insulated with a 4 pixel thicker outline −124, bright insulated −41.")


def glove_recovery():
    H, L, R, T = 262, 150, W - 60, 54
    rows = [("Hand position", [("2 calibrated views", 72, 88, "m-a"), ("thin nitrile glove", 67, 87, "m-b")]),
            ("Finger pose", [("2 calibrated views", 3, 49, "m-a"), ("thin nitrile glove", 73, 92, "m-b")])]
    x_of = lambda v: L + (R - L) * v / 100
    body = [text(0, 14, "share of the glove damage removed, %", "t-title")]
    body.append(legend([("m-a", "add a second calibrated camera"), ("m-b", "switch to a thin nitrile glove")], 0, 40))
    for t in [0, 25, 50, 75, 100]:
        body.append(f'<line class="grid" x1="{x_of(t):.1f}" x2="{x_of(t):.1f}" y1="{T}" y2="{H - 34}"/>')
        body.append(text(x_of(t), H - 16, f"{t}%", "", "middle"))
    y, bh = T + 10, 22
    for metric, series in rows:
        body.append(text(0, y + bh + 4, metric, "t-ink"))
        for label, lo, hi, cls in series:
            parts = [f'<rect class="{cls}" x="{x_of(lo):.1f}" y="{y:.1f}" width="{x_of(hi) - x_of(lo):.1f}" height="{bh}" rx="3"/>',
                     text(x_of(hi) + 8, y + bh - 6, f"{lo}–{hi}%", "t-ink")]
            body.append(mark(f"{metric}, {label}: {lo} to {hi}%", *parts, hit=(L, y - 2, R - L, bh + 4)))
            y += bh + 6
        y += 18
    svg("glove-recovery", H, "\n".join(body),
        "Range chart of how much of the glove-induced error each fix removes. Hand position: two calibrated views "
        "72 to 88%, thin nitrile glove 67 to 87%. Finger pose: two calibrated views only 3 to 49%, thin nitrile glove 73 to 92%.")


def glove_gate():
    H, L, R, T, B = 290, 52, W - 12, 34, 240
    vals = [95, 74, 37, 5, 0, 5]
    y_of = lambda v: B - (B - T) * v / 105
    body = [text(L, 14, "episodes passing the reprojection check, %", "t-title")]
    body.append(yaxis(L, R, y_of, [0, 25, 50, 75, 100], lambda t: f"{t}"))
    step = (R - L) / 6
    bw = 50
    for i, ((code, name), v) in enumerate(zip(GLOVES, vals)):
        cx = L + step * (i + 0.5)
        cls = "m-ctx" if code == "G0" else "m-a"
        bar = vbar(cx - bw / 2, bw, B, y_of(max(v, 0.8)), cls)
        body.append(mark(f"{code} {name.replace('|', ' ')}: {v}%", bar, text(cx, y_of(v) - 8, f"{v}%", "t-ink", "middle"),
                         hit=(cx - step / 2, T, step, B - T)))
        body.append(glove_labels(cx, B + 22, code, name))
    body.append(f'<line class="axis" x1="{L}" x2="{R}" y1="{B}" y2="{B}"/>')
    svg("glove-gate", H + 26, "\n".join(body),
        "Bar chart of episodes passing a two-view reprojection check: bare 95%, thin nitrile 74%, grey knit 37%, "
        "dark insulated 5%, thicker outline 0%, bright insulated 5%.")


# ─────────────────────────── phail (Null Space) ───────────────────────────
# Numbers from the competition journal and the platform's run results (github.com/adithyab94/positronic-nullspace).

PHAIL_RUNS = [  # every scored run on the stage-2 set, in start order: (label, Total, gripper snap?)
    ("router-v2", 0.408, False), ("router-v3", 0.445, False), ("router-v4", 0.475, False), ("router-v4", 0.472, False),
    ("v6", 0.484, False), ("v6", 0.429, False), ("v6 timing", 0.469, False), ("v7 1-step", 0.509, False),
    ("v7 1-step", 0.488, False), ("v8 replan", 0.394, False), ("v8 replan", 0.416, False), ("v10 adaptive", 0.499, False),
    ("v7t", 0.517, False), ("v7t2", 0.515, False), ("v9 2-step", 0.459, False), ("v11 fade", 0.506, False),
    ("v13 fade", 0.491, False), ("v12 fade", 0.488, False), ("v11 fade", 0.467, False), ("v14b snap", 0.497, True),
    ("v14 snap", 0.520, True), ("v14 snap", 0.547, True), ("v14 snap", 0.507, True), ("v15 snap", 0.519, True),
    ("v14 snap", 0.472, True)]


def phail_runs():
    H, L, R, T, B = 300, 52, W - 12, 52, 250
    lo, hi = 0.38, 0.60
    y_of = lambda v: B - (B - T) * (v - lo) / (hi - lo)
    n = len(PHAIL_RUNS)
    x_of = lambda i: L + 14 + (R - L - 28) * i / (n - 1)
    body = [text(L, 14, "Total score of every run on the stage-2 set, in the order they ran", "t-title")]
    body.append(legend([("m-ctx", "routing, speed, timing, smoothing"), ("m-b", "gripper snap")], L, 38))
    body.append(yaxis(L, R, y_of, [0.40, 0.45, 0.50, 0.55, 0.60], lambda t: f"{t:.2f}"))
    y10 = y_of(0.573)
    body.append(f'<line class="ref" x1="{L}" x2="{R}" y1="{y10:.1f}" y2="{y10:.1f}"/>')
    body.append(text(L + 6, y10 - 6, "10th place on the board, 7 Dec: 0.573", "t-ink"))
    for i, (lab, v, snap) in enumerate(PHAIL_RUNS):
        cls = "m-b" if snap else "m-ctx"
        body.append(mark(f"{lab}: {v:.3f}", f'<circle class="{cls}" cx="{x_of(i):.1f}" cy="{y_of(v):.1f}" r="5.5"/>',
                         hit=(x_of(i) - 10, T, 20, B - T)))
    body.append(f'<line class="axis" x1="{L}" x2="{R}" y1="{B}" y2="{B}"/>')
    body.append(text(x_of(0), B + 18, "25 Nov", "", "middle"))
    body.append(text(x_of(n - 1), B + 18, "7 Dec", "", "middle"))
    body.append(text((L + R) / 2, B + 18, "one dot per board run", "", "middle"))
    svg("phail-runs", H, "\n".join(body),
        "Dot chart of the Total score of 25 board runs from 25 November to 7 December. Early router runs score 0.41 to "
        "0.48; speed, timing and smoothing variants 0.39 to 0.52; the six gripper-snap runs 0.47 to 0.55. The 10th-place "
        "line sits at 0.573, above every run.")


# MolmoBot's stage-2 successes in runs where its settings were identical (v6 onward, minus v6-timing, v10t, v12).
PHAIL_MOLMOBOT = [25, 23, 29, 24, 23, 24, 27, 29, 26, 21, 24, 23, 27, 30, 27, 28, 25, 20]


def phail_molmobot():
    H, L, R, T, B = 250, 52, W - 12, 40, 200
    lo, hi = 19, 31
    x_of = lambda v: L + (R - L) * (v - lo) / (hi - lo)
    counts = {}
    body = [text(L, 14, f"same MolmoBot, same 50 tasks: successes in each of {len(PHAIL_MOLMOBOT)} runs", "t-title")]
    for v in range(20, 31):
        body.append(f'<line class="grid" x1="{x_of(v):.1f}" x2="{x_of(v):.1f}" y1="{T}" y2="{B}"/>')
        body.append(text(x_of(v), B + 18, str(v), "", "middle"))
    for v in PHAIL_MOLMOBOT:
        k = counts.get(v, 0)
        counts[v] = k + 1
        cy = B - 12 - 22 * k
        body.append(mark(f"a run with {v}/50", f'<circle class="m-a" cx="{x_of(v):.1f}" cy="{cy:.1f}" r="8"/>',
                         hit=(x_of(v) - 11, cy - 11, 22, 22)))
    mean = sum(PHAIL_MOLMOBOT) / len(PHAIL_MOLMOBOT)
    body.append(f'<line class="ref" x1="{x_of(mean):.1f}" x2="{x_of(mean):.1f}" y1="{T}" y2="{B}"/>')
    body.append(text(x_of(mean) + 6, T + 10, f"mean {mean:.1f}", "t-ink"))
    body.append(f'<line class="axis" x1="{L}" x2="{R}" y1="{B}" y2="{B}"/>')
    body.append(text((L + R) / 2, B + 38, "successes out of 50 (nothing about MolmoBot changed between these runs)", "", "middle"))
    svg("phail-molmobot", H + 4, "\n".join(body),
        f"Dot plot of MolmoBot's successes on the same 50 tasks across {len(PHAIL_MOLMOBOT)} runs with identical settings: from 20 to 30, "
        f"mean {mean:.1f}.")


def phail_boundary():
    H, L, R, T = 190, 220, W - 70, 40
    rows = [("step inside a chunk", "median", 0.024, "m-ctx"),
            ("first step of a new chunk", "median", 0.126, "m-b"),
            ("first step of a new chunk", "1 in 10 above", 0.275, "m-b")]
    x_of = lambda v: L + (R - L) * v / 0.30
    body = [text(0, 14, "how far the commanded arm moves in one 67 ms step, radians (joint-space norm)", "t-title")]
    for t in [0, 0.1, 0.2, 0.3]:
        body.append(f'<line class="grid" x1="{x_of(t):.1f}" x2="{x_of(t):.1f}" y1="{T}" y2="{H - 30}"/>')
        body.append(text(x_of(t), H - 12, f"{t:g}", "", "middle"))
    y, bh = T + 8, 26
    for name, sub, v, cls in rows:
        body.append(text(0, y + 12, name, "t-ink"))
        body.append(text(0, y + 26, sub, ""))
        body.append(mark(f"{name}, {sub}: {v} rad", hbar(x_of(0), x_of(v), y, bh, cls),
                         text(x_of(v) + 8, y + bh - 8, f"{v:.3f}", "t-ink"), hit=(L, y - 2, R - L, bh + 4)))
        y += bh + 14
    body.append(f'<line class="axis" x1="{x_of(0):.1f}" x2="{x_of(0):.1f}" y1="{T}" y2="{H - 30}"/>')
    svg("phail-boundary", H, "\n".join(body),
        "Bar chart. Between steps inside a FLUX action chunk the commanded arm moves 0.024 radians (median). On the "
        "first step of each new chunk it jumps 0.126 radians (median), and more than 0.275 in one boundary in ten.")


def phail_grip():
    H, T, B = 290, 52, 228
    before = [18276, 4064, 3900, 3931, 4456, 5632, 7302, 8635, 16331, 34150]
    tot = sum(before)
    pct = [100 * c / tot for c in before]
    after = [("open", 23.1), ("closed", 76.9)]
    L1, R1, L2, R2 = 52, 470, 520, W - 12
    y_of = lambda v: B - (B - T) * v / 80
    body = [text(L1, 14, "gripper commands sent during the lab tasks, % of steps", "t-title")]
    body.append(legend([("m-ctx", "clearly open or closed"), ("m-b", "somewhere in between")], L1, 38))
    body.append(yaxis(L1, R2, y_of, [0, 20, 40, 60, 80], lambda t: f"{t}"))
    step = (R1 - L1) / 10
    for i, p_ in enumerate(pct):
        x = L1 + step * i + 3
        cls = "m-b" if 1 <= i <= 8 else "m-ctx"
        body.append(mark(f"command {i / 10:.1f} to {(i + 1) / 10:.1f}: {p_:.1f}%", vbar(x, step - 6, B, y_of(p_), cls),
                         hit=(x - 3, T, step, B - T)))
    for t in (0, 0.5, 1):
        body.append(text(L1 + (R1 - L1) * t, B + 18, f"{t:g}", "", "middle"))
    body.append(text((L1 + R1) / 2, B + 36, "before: FLUX's own command (0 open, 1 closed)", "t-ink", "middle"))
    step2 = (R2 - L2) / 2
    for i, (name, v) in enumerate(after):
        x = L2 + step2 * i + 14
        body.append(mark(f"after the snap, {name}: {v}%", vbar(x, step2 - 28, B, y_of(v), "m-ctx"),
                         text(x + (step2 - 28) / 2, y_of(v) - 8, f"{v:.0f}%", "t-ink", "middle"),
                         hit=(x, T, step2 - 28, B - T)))
        body.append(text(x + (step2 - 28) / 2, B + 18, name, "", "middle"))
    body.append(text((L2 + R2) / 2, B + 36, "after: snapped", "t-ink", "middle"))
    body.append(f'<line class="axis" x1="{L1}" x2="{R2}" y1="{B}" y2="{B}"/>')
    svg("phail-grip", H + 8, "\n".join(body),
        "Two histograms. Before: of FLUX's gripper commands on 55 lab episodes, 17% are below 0.1 (open), 32% above 0.9 "
        "(closed) and 51% sit in between. After snapping: 23% open, 77% closed, nothing in between.")


def phail_robolab():
    H, L, R, T = 210, 170, W - 20, 40
    rows = [("before the snap", "8 runs", [0.577, 0.544, 0.551, 0.489, 0.565, 0.505, 0.506, 0.529], "m-ctx"),
            ("with the snap", "6 runs", [0.554, 0.608, 0.546, 0.544, 0.575, 0.553], "m-b")]
    lo, hi = 0.48, 0.62
    x_of = lambda v: L + (R - L) * (v - lo) / (hi - lo)
    body = [text(0, 14, "RoboLab score per board run (105 episodes each)", "t-title")]
    for t in [0.50, 0.54, 0.58, 0.62]:
        body.append(f'<line class="grid" x1="{x_of(t):.1f}" x2="{x_of(t):.1f}" y1="{T}" y2="{H - 34}"/>')
        body.append(text(x_of(t), H - 16, f"{t:.2f}", "", "middle"))
    y = T + 36
    for name, sub, vals, cls in rows:
        body.append(text(0, y - 2, name, "t-ink"))
        body.append(text(0, y + 14, sub, ""))
        for v in vals:
            body.append(mark(f"{name}: {v:.3f}", f'<circle class="{cls}" cx="{x_of(v):.1f}" cy="{y:.1f}" r="7"/>',
                             hit=(x_of(v) - 9, y - 9, 18, 18)))
        m = sum(vals) / len(vals)
        body.append(f'<line class="axis" x1="{x_of(m):.1f}" x2="{x_of(m):.1f}" y1="{y - 18:.1f}" y2="{y + 18:.1f}"/>')
        body.append(text(x_of(m), y - 24, f"mean {m:.3f}", "t-ink", "middle"))
        y += 66
    svg("phail-robolab", H, "\n".join(body),
        "Dot chart of RoboLab scores. Eight runs before the gripper snap: 0.489 to 0.577, mean 0.533. Six runs with the "
        "snap: 0.544 to 0.608, mean 0.563; every one is above the earlier mean.")


if __name__ == "__main__":
    for fn in [smol_identifiability, smol_window, smol_modality,
               glove_detection, glove_depth, glove_recovery, glove_gate,
               phail_runs, phail_molmobot, phail_boundary, phail_grip, phail_robolab]:
        fn()
    print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
