"""Explanatory diagrams + University of Rwanda colour wheel for both decks and the Word report.
Output: assets/diagrams/*.png.   Run: .venv/bin/python make_visuals.py"""
import colorsys
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Wedge, FancyArrowPatch, Rectangle

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "assets", "diagrams")
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 13})

# University of Rwanda palette (UR Blue + dark navy taken from ur.ac.rw stylesheet)
UR_BLUE, UR_DARK, UR_TINT, UR_LIGHT, ACCENT, GREY, RED = "#00628B", "#202C45", "#CFE3EC", "#EEF5F8", "#E39B26", "#6B7280", "#C0392B"


def box(ax, x, y, w, h, text, fc=UR_BLUE, tc="white", fs=13, bold=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec="none"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=tc, fontsize=fs, weight="bold" if bold else "normal", wrap=True)


def arrow(ax, x1, y1, x2, y2, label=None, color=UR_DARK, ls="-", lw=2, fs=12, dy=0.12):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=18, color=color, lw=lw, ls=ls))
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, label, ha="center", va="bottom", fontsize=fs, color=color)


def canvas(w=12, h=6):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=170, bbox_inches="tight", transparent=False, facecolor="white")
    plt.close(fig)


# ------------------------------------------------------------------ colour wheel
def colour_wheel():
    fig = plt.figure(figsize=(12, 6))
    ax = fig.add_axes([0.0, 0.0, 0.5, 1.0])
    ax.set_aspect("equal")
    ax.axis("off")
    for deg in range(0, 360, 2):
        for r0, r1, s, v in [(0.55, 0.75, 0.45, 0.95), (0.75, 0.95, 0.85, 0.85), (0.95, 1.15, 1.0, 0.55)]:
            c = colorsys.hsv_to_rgb(deg / 360, s, v)
            ax.add_patch(Wedge((0, 0), r1, 90 - deg - 2, 90 - deg, width=r1 - r0, fc=c, ec=c))
    pal = [("UR Blue", UR_BLUE), ("UR Dark", UR_DARK), ("Accent amber", ACCENT)]
    for name, hx in pal:
        r, g, b = (int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5))
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        ang = math.radians(90 - h * 360)
        rad = 0.55 + 0.6 * s * (0.5 + 0.5 * (1 - abs(v - 0.7)))
        rad = min(max(rad, 0.62), 1.1)
        x, y = rad * math.cos(ang), rad * math.sin(ang)
        ax.add_patch(Circle((x, y), 0.085, fc=hx, ec="white", lw=3))
        ax.plot([x, 1.42 * math.cos(ang)], [y, 1.42 * math.sin(ang)], color=UR_DARK, lw=1)
        ax.text(1.55 * math.cos(ang), 1.55 * math.sin(ang), f"{name}\n{hx}", ha="center", va="center", fontsize=12, weight="bold")
    ax.add_patch(Circle((0, 0), 0.5, fc="white", ec="none"))
    ax.text(0, 0.06, "UR", ha="center", va="center", fontsize=34, weight="bold", color=UR_BLUE)
    ax.text(0, -0.2, "colour wheel", ha="center", va="center", fontsize=12, color=GREY)
    ax.set_xlim(-1.9, 1.9)
    ax.set_ylim(-1.8, 1.8)

    ax2 = fig.add_axes([0.52, 0.05, 0.46, 0.9])
    ax2.axis("off")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.text(0, 9.5, "Presentation palette", fontsize=20, weight="bold", color=UR_DARK)
    sw = [(UR_BLUE, "UR Blue", "Primary · title bars, headings, icons"), (UR_DARK, "UR Dark", "Text, dark title / closing slides"),
          (UR_TINT, "UR Tint", "Cards, table stripes, icon tiles"), (UR_LIGHT, "UR Light", "Soft backgrounds"),
          (ACCENT, "Accent amber", "Split-complement of UR Blue · highlights only"), ("#FFFFFF", "White", "Content slide background")]
    for i, (hx, n, use) in enumerate(sw):
        y = 8.1 - i * 1.4
        ax2.add_patch(FancyBboxPatch((0, y), 1.6, 1.0, boxstyle="round,pad=0.02,rounding_size=0.15", fc=hx, ec="#cccccc"))
        ax2.text(2.0, y + 0.62, f"{n}   {hx}", fontsize=14, weight="bold", color=UR_DARK)
        ax2.text(2.0, y + 0.15, use, fontsize=11.5, color=GREY)
    save(fig, "ur_colour_wheel.png")


# ------------------------------------------------------------------ MC diagrams
def aka_sequence():
    fig, ax = canvas(12, 6.6)
    lanes = [(1.6, "Device (USIM)\nholds K", UR_BLUE), (6.0, "Attacker\n(eavesdropper)", RED), (10.4, "Home Network\n(AuC) holds K", UR_BLUE)]
    for x, t, c in lanes:
        box(ax, x - 1.25, 5.6, 2.5, 0.9, t, fc=c, fs=12)
        ax.plot([x, x], [0.3, 5.55], color=c, ls=":", lw=1.5)
    arrow(ax, 10.4, 4.9, 1.6, 4.9, "① RAND (16 random bytes)", UR_DARK)
    box(ax, 0.2, 3.6, 2.8, 0.8, "RES = HMAC(K, RAND)\nKs = HMAC(K, 'SESSIONKEY'+RAND)", fc=UR_TINT, tc=UR_DARK, fs=10)
    box(ax, 9.0, 3.6, 2.8, 0.8, "XRES = HMAC(K, RAND)\ncompare_digest(RES, XRES)", fc=UR_TINT, tc=UR_DARK, fs=10)
    arrow(ax, 1.6, 3.2, 10.4, 3.2, "② RES", UR_DARK)
    ax.plot([6.0], [4.9], "o", color=RED, ms=9)
    ax.plot([6.0], [3.2], "o", color=RED, ms=9)
    ax.text(6.25, 4.1, "copies RAND + RES\n(never sees K)", color=RED, fontsize=11)
    arrow(ax, 10.4, 2.2, 6.0, 2.2, "③ new RAND2", UR_DARK)
    arrow(ax, 6.0, 1.4, 10.4, 1.4, "replay old RES  ✗ rejected", RED, ls="--")
    box(ax, 8.9, 0.25, 3.0, 0.75, "✓ Match → both derive same Ks\nK and Ks never transmitted", fc="#1E8449", fs=10)
    save(fig, "mc_aka_sequence.png")


def ids_pipeline():
    fig, ax = canvas(13, 4.6)
    steps = [("Synthetic\nsignaling log", UR_DARK), ("Schema rule\nfields + event type", UR_BLUE), ("Group per\nsubscriber, sort", UR_BLUE),
             ("Travel · Rate ·\nMonotonic rules", UR_BLUE), ("Flags +\nTP / FP / FN", ACCENT)]
    for i, (t, c) in enumerate(steps):
        box(ax, 0.2 + i * 2.6, 2.0, 2.2, 1.4, t, fc=c, fs=12)
        if i:
            arrow(ax, 0.2 + i * 2.6 - 0.38, 2.7, 0.2 + i * 2.6 - 0.02, 2.7)
    notes = ["620 events\n+ 6 injected", "missing country\n'sms_flood'", "IMSI → events\nby time", "RW→US in 20 min\n12 auth in 10 min", "6 / 6 detected\n0 false alarms"]
    for i, n in enumerate(notes):
        ax.text(1.3 + i * 2.6, 1.5, n, ha="center", va="top", fontsize=11, color=GREY)
    save(fig, "mc_ids_pipeline.png")


def defence_layers():
    fig, ax = canvas(12, 6.4)
    cx, cy = 3.4, 3.2
    for r, c, t in [(3.0, UR_LIGHT, "MDM / enterprise"), (2.2, UR_TINT, "App store"), (1.4, "#9CC3D5", "OS"), (0.65, UR_BLUE, "")]:
        ax.add_patch(Circle((cx, cy), r, fc=c, ec="white", lw=3))
        if t:
            ax.text(cx, cy + r - 0.42, t, ha="center", fontsize=13, weight="bold", color=UR_DARK)
    ax.text(cx, cy, "Device\n+ data", ha="center", va="center", color="white", weight="bold")
    rows = [("Spyware (Pegasus)", "OS: exploit mitigation, patching"), ("Banking trojan (Anatsa)", "MDM: allow-list, work profile"),
            ("Ransomware (Simplocker)", "OS: sandbox, scoped storage"), ("SMS fraud (Joker)", "Store: SMS policy, takedown"),
            ("Botnet (BADBOX 2.0)", "MDM: attestation, egress watch"), ("Adware (HiddenAds)", "Store: behavioural review")]
    for i, (a, b) in enumerate(rows):
        y = 5.6 - i * 0.95
        box(ax, 7.0, y - 0.32, 4.8, 0.72, "", fc=UR_LIGHT)
        ax.text(7.15, y + 0.12, a, fontsize=12, weight="bold", color=UR_DARK, va="center")
        ax.text(7.15, y - 0.17, "→ " + b, fontsize=11, color=UR_BLUE, va="center")
    save(fig, "mc_defence_layers.png")


def privacy_flow():
    fig, ax = canvas(13, 4.8)
    box(ax, 0.2, 1.8, 2.3, 1.4, "app_profile.json\n7 data practices", fc=UR_DARK)
    fws = ["GDPR\nopt-in basis", "CCPA/CPRA\nopt-out of sale", "LGPD\nlegal basis + DPO", "DPDP Act\nFiduciary notice"]
    for i, f in enumerate(fws):
        y = 3.8 - i * 1.1
        box(ax, 3.6, y, 2.6, 0.85, f, fc=UR_BLUE, fs=11)
        arrow(ax, 2.55, 2.5, 3.55, y + 0.42, lw=1.4)
        arrow(ax, 6.25, y + 0.42, 7.25, 2.5, lw=1.4)
    box(ax, 7.3, 1.8, 2.5, 1.4, "Compliance matrix\nCOMPLIANT / GAP", fc=UR_TINT, tc=UR_DARK)
    arrow(ax, 9.85, 2.5, 10.45, 2.5)
    box(ax, 10.5, 1.8, 2.3, 1.4, "Gap report +\nremediation", fc=ACCENT)
    save(fig, "mc_privacy_flow.png")


# ------------------------------------------------------------------ RTS diagrams
def tmr_block():
    fig, ax = canvas(12, 5.6)
    box(ax, 0.2, 2.3, 1.8, 1.0, "Input", fc=UR_DARK)
    for i, n in enumerate("ABC"):
        y = 4.1 - i * 1.6
        box(ax, 3.2, y, 2.0, 1.0, f"Module {n}", fc=UR_BLUE if n != "B" else RED)
        arrow(ax, 2.05, 2.8, 3.15, y + 0.5)
        arrow(ax, 5.25, y + 0.5, 6.85, 2.8)
    ax.text(4.2, 2.15, "faulty (masked)", ha="center", fontsize=11, color=RED)
    box(ax, 6.9, 2.0, 2.1, 1.6, "Majority\nvoter\n(≥ 2 of 3)", fc=ACCENT)
    arrow(ax, 9.05, 2.8, 10.1, 2.8)
    box(ax, 10.15, 2.3, 1.7, 1.0, "Output", fc="#1E8449")
    ax.text(6.0, 0.25, "System fails only when ≥ 2 modules are down in the same hour   ·   K-of-N voter generalises to 5MR / 7MR",
            ha="center", fontsize=12, color=GREY)
    save(fig, "rts_tmr_block.png")


def watchdog_timeline():
    fig, ax = canvas(12, 4.2)
    ax.plot([0.5, 11.5], [2, 2], color=UR_DARK, lw=2)
    for x in [1, 2, 3, 4]:
        ax.plot([x, x], [2, 2.8], color=UR_BLUE, lw=3)
    ax.text(2.5, 3.0, "heartbeats ♥", ha="center", color=UR_BLUE, weight="bold")
    ax.plot([4.4], [2], "X", color=RED, ms=16)
    ax.text(4.4, 1.35, "task hangs", ha="center", color=RED)
    ax.add_patch(Rectangle((4.0, 1.9), 4.0, 0.2, fc=ACCENT, alpha=0.6))
    ax.text(6.0, 2.35, "timeout (no heartbeat)", ha="center", color="#8a5a00", weight="bold")
    ax.add_patch(Rectangle((8.0, 1.9), 1.8, 0.2, fc=UR_BLUE, alpha=0.6))
    ax.text(8.9, 2.35, "restart", ha="center", color=UR_BLUE, weight="bold")
    for x in [10.3, 11.1]:
        ax.plot([x, x], [2, 2.8], color=UR_BLUE, lw=3)
    ax.annotate("", xy=(9.8, 0.9), xytext=(4.4, 0.9), arrowprops=dict(arrowstyle="<->", color=UR_DARK, lw=1.6))
    ax.text(7.1, 0.45, "MTTR sample = detection delay + restart time", ha="center", fontsize=12, weight="bold", color=UR_DARK)
    save(fig, "rts_watchdog_timeline.png")


def checkpoint_timeline():
    fig, ax = canvas(12, 4.4)
    x = 0.5
    seq = [("work", 1.8), ("cp", 0.3), ("work", 1.8), ("cp", 0.3), ("lost", 1.1), ("rec", 0.5), ("work", 1.8), ("cp", 0.3), ("work", 1.8)]
    col = {"work": UR_BLUE, "cp": ACCENT, "lost": RED, "rec": GREY}
    for k, w in seq:
        ax.add_patch(Rectangle((x, 2.0), w, 0.8, fc=col[k], ec="white", lw=2))
        x += w
    ax.plot([5.3], [3.05], "v", color=RED, ms=14)
    ax.text(5.3, 3.3, "fault", ha="center", color=RED, weight="bold")
    ax.annotate("", xy=(4.4, 1.7), xytext=(5.5, 1.7), arrowprops=dict(arrowstyle="->", color=RED, lw=2, connectionstyle="arc3,rad=0.4"))
    ax.text(4.95, 1.05, "roll back to last checkpoint", ha="center", color=RED, fontsize=11)
    for k, t in [("work", "useful work (interval T)"), ("cp", "checkpoint cost C"), ("lost", "lost work (rework)"), ("rec", "recovery R")]:
        pass
    lx = 0.6
    for k, t in [("work", "work interval T"), ("cp", "checkpoint C"), ("lost", "lost work"), ("rec", "recovery R")]:
        ax.add_patch(Rectangle((lx, 0.2), 0.35, 0.35, fc=col[k]))
        ax.text(lx + 0.45, 0.37, t, va="center", fontsize=11)
        lx += 2.9
    ax.text(6, 3.8, "Small T → many checkpoints (overhead)   ·   Large T → much rework   →   T_opt ≈ √(2·C·MTBF)",
            ha="center", fontsize=12.5, weight="bold", color=UR_DARK)
    save(fig, "rts_checkpoint_timeline.png")


def nmr_cost():
    """Failure probability vs hardware cost at lambda=1e-4, mission 1000 h (lecture-note values)."""
    fig, ax = plt.subplots(figsize=(8, 4.4))
    cfg = ["Simplex\n1×", "TMR\n3×", "5MR\n5×", "7MR\n7×"]
    fail = [9.52, 2.53, 0.78, 0.23]
    bars = ax.bar(cfg, fail, color=[GREY, UR_BLUE, "#2E86AB", UR_DARK])
    for b_, v in zip(bars, fail):
        ax.text(b_.get_x() + b_.get_width() / 2, v + 0.2, f"{v}%", ha="center", weight="bold")
    ax.set_ylabel("Mission failure probability (%)")
    ax.set_title("Diminishing returns of redundancy (λ = 1e-4 /h, t = 1000 h)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "rts_nmr_cost.png"), dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    for f in [colour_wheel, aka_sequence, ids_pipeline, defence_layers, privacy_flow, tmr_block, watchdog_timeline, checkpoint_timeline, nmr_cost]:
        f()
    print(sorted(os.listdir(OUT)))
