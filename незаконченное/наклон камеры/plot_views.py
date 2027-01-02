"""Вид сбоку: конусы обзора камеры Харви по вариантам. Читает results.json (его пишет view_study.py), пишет обзор_сбоку.png.
    py -3.14 plot_views.py        (нужны numpy и matplotlib)
"""
import json, math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "results.json"), encoding="utf-8"))
V = R["variants"]
PANELS = [
    ("Сейчас: камера −15°, кадр лёжа", [(V["0"][0], "#1f77b4", "стойка"), (V["0"][1], "#ff7f0e", "нос +10°")]),
    ("А. Только ноги: нос до +15° (предел)", [(V["A"][0], "#1f77b4", "стойка"), (V["A"][2], "#ff7f0e", "нос +15°")]),
    ("Б. Камера прямо (0°), кадр лёжа", [(V["B"][1], "#1f77b4", "стойка"), (V["B"][3], "#ff7f0e", "нос +15°")]),
    ("В. Плата на 90° (кадр стоя), наклон +5°", [(V["C5"][1], "#1f77b4", "стойка"), (V["C5"][3], "#ff7f0e", "нос +15°")]),
    ("Г. Глаз кивает: −20° и +35°", [(V["D"][0], "#1f77b4", "кивок −20°"), (V["D"][3], "#ff7f0e", "кивок +35°")]),
]
fig, axes = plt.subplots(2, 3, figsize=(21, 13), dpi=110)
axes = axes.ravel()
for ax, (title, modes) in zip(axes, PANELS):
    ax.axhline(0, color="k", lw=2)
    ax.add_patch(Rectangle((-66, 23), 130, 39, fc="#bbbbbb", ec="k"))                     # корпус в стойке
    ax.add_patch(Rectangle((36, 62), 19, R["eye_top"] - 62, fc="#e08030", ec="k"))        # глаз
    z0 = R["zone0"]; ax.plot(z0, [4, 4], color="red", lw=6, solid_capstyle="butt"); ax.text(z0[1] + 10, 12, "зона захвата\nклешней", color="red", fontsize=8, va="bottom")
    ax.add_patch(Rectangle((50 + 300, min(R["seated"]) - 90), 700, max(R["seated"]) - min(R["seated"]) + 180, fc="none", ec="green", lw=1.5, ls="--"))
    ax.text(50 + 1005, sum(R["seated"]) / 3, "лицо\nсидящего", color="green", fontsize=9, va="center")
    ax.add_patch(Rectangle((50 + 300, min(R["standing"]) - 90), 700, max(R["standing"]) - min(R["standing"]) + 180, fc="none", ec="purple", lw=1.5, ls="--"))
    ax.text(50 + 1005, 780, "лицо\nстоящего", color="purple", fontsize=9, va="center")
    for m, col, lab in modes:
        c = m["cam"]; L = 2500.0
        pts = [(c["x"], c["h"])] + [(c["x"] + L * math.cos(math.radians(a)), c["h"] + L * math.sin(math.radians(a))) for a in (c["lo"], c["hi"])]
        ax.add_patch(Polygon(pts, closed=True, fc=col, ec=col, alpha=0.22, lw=1.5))
        ax.plot([], [], color=col, lw=6, alpha=0.5, label=f"{lab}: кадр {c['lo']:+.0f}…{c['hi']:+.0f}°")
    ax.set_xlim(-120, 1250); ax.set_ylim(-30, 1080); ax.set_aspect("equal"); ax.set_title(title, fontsize=13)
    ax.set_xlabel("вперёд от середины корпуса, мм"); ax.set_ylabel("над столешницей, мм"); ax.grid(alpha=0.3); ax.legend(loc="upper left", fontsize=9)
ax = axes[5]; ax.axis("off")
def rng(r): return "не видно" if r is None else (f"от {r[0] / 1000:.2f} м" if r[1] is None else f"{r[0] / 1000:.2f}–{r[1] / 1000:.2f} м")
rows = [["вариант, поза", "сидящий, 450 мм", "стоящий, 750 мм", "губки у стола"]]
for name, key, idx in (("сейчас, стойка", "0", 0), ("сейчас, нос +10°", "0", 1), ("А, нос +15°", "A", 2), ("Б, стойка", "B", 1), ("Б, нос +15°", "B", 3),
                       ("В +5°, нос −10°", "C5", 0), ("В +5°, стойка", "C5", 1), ("В +5°, нос +10°", "C5", 2), ("В +5°, нос +15°", "C5", 3), ("Г, кивок −20°", "D", 0), ("Г, кивок +35°", "D", 3)):
    m = V[key][idx]; z = m["zone"]; tf = m["table_from"]
    jaws = "не видны" if tf is None or tf >= z[1] else ("вся зона" if tf <= z[0] else f"{100 * (z[1] - tf) / (z[1] - z[0]):.0f} % зоны")
    rows.append([name, rng(m["seated"]["450"]), rng(m["standing"]["750"]), jaws])
t = ax.table(cellText=rows, loc="center", cellLoc="left", colWidths=[0.30, 0.25, 0.25, 0.20]); t.auto_set_font_size(False); t.set_fontsize(11); t.scale(1, 2.0)
ax.set_title("С какой дистанции лицо целиком в кадре\n(высота лица над столешницей; расчёт, не железо)", fontsize=12)
fig.suptitle("Харви «Компакт мини»: что видит камера в левом глазу — вид сбоку, масштаб один к одному", fontsize=15)
fig.tight_layout(); out = os.path.join(HERE, "обзор_сбоку.png"); fig.savefig(out); print(out)
