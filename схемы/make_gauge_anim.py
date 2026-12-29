"""Харви: анимация «как пользоваться калибрами» (fit_gauges, STS3032).

Калибр 1 (подкова): три состояния — щель (мала), вровень (подходит), диск
приподнят (велика). Калибр 2 (планка): вал не по центру / соосно / прижат
к краю отверстия. Схема не в масштабе.
Запуск: C:\\venvs\\harvey-schemes\\Scripts\\python.exe make_gauge_anim.py
"""
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.animation import FFMpegWriter, FuncAnimation
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

ROOT = Path(__file__).absolute().parents[1]
OUT = ROOT / "документы" / "images" / "bench"
for name in ("segoeui.ttf", "segoeuib.ttf"):
    p = Path("C:/Windows/Fonts") / name
    if p.exists():
        font_manager.fontManager.addfont(str(p))
matplotlib.rcParams["font.family"] = "Segoe UI"

INK = "#0F172A"
MUTED = "#64748B"
TEAL = "#0B7A75"
CASE = "#3B4A59"
HORN = "#9AA8B5"
SHAFT = "#5B6B7A"
CAL = "#D8E0E8"
CAL_E = "#8494A5"
ACCENT = "#E8890C"
WHITE = "#FFFFFF"

W, H, FPS, DPI = 128, 72, 20, 150  # 1920×1080


def base_fig():
    fig = plt.figure(figsize=(W / 10, H / 10), dpi=DPI, facecolor=WHITE)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    return fig, ax


def title(ax, text, sub):
    ax.text(64, 67.5, text, fontsize=21, weight="bold", color=INK, ha="center", va="center")
    ax.text(64, 62.5, sub, fontsize=11, color=MUTED, ha="center", va="center")


def rrect(ax, x, y, w, h, fc, ec="none", lw=0, r=1.2):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                       facecolor=fc, edgecolor=ec, linewidth=lw)
    ax.add_patch(p)
    return p


def ease(t):
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * ease(max(0.0, min(1.0, t)))


def card(ax, text, color=INK):
    ax.text(64, 12, text, fontsize=13, weight="bold", color=color, ha="center")


def scene_horn_gauge():
    """Подкова на валу сбоку: корпус стоит, вал вверх, качалка на 4,8·1,25=6
    условных единиц над торцом. Подкова — прямоугольник высотой X·1,25."""
    fig, ax = base_fig()

    def anim(f):
        ax.clear()
        ax.set_xlim(0, W)
        ax.set_ylim(0, H)
        ax.axis("off")
        title(ax, "Калибр 1 · подкова на вал",
              "верх подковы должен быть вровень с ближней гранью качалки")

        # состояние: высота подковы (мм) и подъём диска (мм)
        if f < 60:
            hg, lift = 4.0, 0.0
        elif f < 75:
            hg, lift = lerp(4.0, 4.8, (f - 60) / 15), 0.0
        elif f < 100:
            hg, lift = 4.8, 0.0
        elif f < 115:
            hg = lerp(4.8, 5.6, (f - 100) / 15)
            lift = lerp(0.0, 0.8, (f - 100) / 15)
        elif f < 140:
            hg, lift = 5.6, 0.8
        elif f < 155:
            hg = lerp(5.6, 4.8, (f - 140) / 15)
            lift = lerp(0.8, 0.0, (f - 140) / 15)
        else:
            hg, lift = 4.8, 0.0

        # корпус и вал
        rrect(ax, 30, 16, 30, 34, CASE)
        ax.text(45, 33, "корпус", fontsize=11, color=WHITE, ha="center")
        rrect(ax, 38, 50, 16, 2.4, "#6B7B8A")                  # буртик
        rrect(ax, 41, 50, 10, 11.5, SHAFT)                     # вал
        ax.text(46, 60.3, "вал", fontsize=7, color=WHITE, ha="center")
        dy = lift * 1.25
        rrect(ax, 36, 56 + dy, 20, 1.2, HORN, ec=INK, lw=0.3, r=0.3)  # качалка
        ax.text(46, 59.3 + dy, "качалка", fontsize=9, color=INK, ha="center")

        # подкова (сбоку — прямоугольник на торце корпуса)
        off = 60 * (1 - ease(min(1, max(0, (f - 10) / 25)))) if f >= 10 else 60
        if f >= 10:
            rrect(ax, 33.5 + off, 50, 25, hg * 1.25, CAL, ec=CAL_E, lw=0.8, r=0.4)
            ax.text(46 + off, 50 + hg * 0.62, f"{hg:.1f}", fontsize=10, weight="bold", color=INK, ha="center")

        # индикаторы по состоянию
        if 35 <= f < 60:  # щель
            ax.annotate("", xy=(62, 55), xytext=(62, 56), arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.6))
            ax.text(66, 55.5, "щель", fontsize=10, color=ACCENT, ha="left")
            card(ax, "4,0 мм — подкова мала: между ней и диском щель", ACCENT)
        if 68 <= f < 100 or f >= 155:  # вровень
            ax.plot([30, 62], [56, 56], color=TEAL, lw=2)
            ax.text(66, 56.5, "вровень", fontsize=10, weight="bold", color=TEAL, ha="left")
            if f < 100:
                card(ax, "4,8 мм — вровень: это и есть horn_top", TEAL)
        if 115 <= f < 140:  # диск приподнят
            rrect(ax, 36, 56, 20, 1.2, "none", ec=MUTED, lw=0.8, r=0.3)
            ax.annotate("", xy=(62, 56), xytext=(62, 57), arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.6))
            card(ax, "5,6 мм — подкова велика: она приподняла диск", ACCENT)
        if f >= 155:
            card(ax, "версии: 4,0 · 4,4 · 4,8 · 5,2 · 5,6 — какая вровень, ту и пишем", INK)
        return []

    return fig, anim, 190


def scene_shaft_gauge():
    """Планка на торце привода сверху: корпус 23×12 (масштаб 2), вал в (41,4; 42).
    Отверстие Ø8 в (30 + 2X; 42)."""
    fig, ax = base_fig()

    def anim(f):
        ax.clear()
        ax.set_xlim(0, W)
        ax.set_ylim(0, H)
        ax.axis("off")
        title(ax, "Калибр 2 · планка на торец",
              "эталонный край заподлицо с торцом корпуса, вал — по центру отверстия")

        if f < 60:
            xg = 5.0
        elif f < 75:
            xg = lerp(5.0, 5.7, (f - 60) / 15)
        elif f < 100:
            xg = 5.7
        elif f < 115:
            xg = lerp(5.7, 6.0, (f - 100) / 15)
        elif f < 140:
            xg = 6.0
        elif f < 155:
            xg = lerp(6.0, 5.7, (f - 140) / 15)
        else:
            xg = 5.7

        # корпус сверху
        rrect(ax, 30, 30, 46, 24, CASE)
        ax.add_patch(Rectangle((28.8, 31), 1.2, 22, facecolor=TEAL, edgecolor="none"))
        ax.text(58, 42, "корпус", fontsize=11, color=WHITE, ha="center")

        # планка (приезжает сверху), отверстие и вал
        off = 40 * (1 - ease(min(1, max(0, (f - 10) / 25)))) if f >= 10 else 40
        if f >= 10:
            rrect(ax, 30, 28 + off, 2 * (xg + 6), 28, CAL, ec=CAL_E, lw=0.8, r=0.4)
            ax.add_patch(Circle((30 + 2 * xg, 42 + off), 8, facecolor=WHITE, edgecolor=CAL_E, lw=0.8))
            ax.text(30 + 2 * xg + 6, 50 + off, f"{xg:.1f}", fontsize=10, weight="bold", color=INK, ha="center")
        ax.add_patch(Circle((41.4, 42), 7, facecolor=SHAFT, edgecolor="none"))
        ax.text(41.4, 41, "вал", fontsize=8, color=WHITE, ha="center")
        if f >= 35:
            ax.plot([41.4, 41.4], [24, 58], color=MUTED, lw=1, ls=(0, (4, 3)))
            ax.text(41.4, 59.5, "ось вала", fontsize=8, color=MUTED, ha="center")

        if 35 <= f < 60:
            card(ax, "5,0 мм — вал не по центру отверстия", ACCENT)
        if 68 <= f < 100 or f >= 155:
            ax.add_patch(Circle((41.4, 42), 8, facecolor="none", edgecolor=TEAL, lw=1.8))
            if f < 100:
                card(ax, "5,7 мм — вал строго по центру: это shaft_from_end", TEAL)
        if 115 <= f < 140:
            card(ax, "6,0 мм — вал прижат к краю отверстия", ACCENT)
        if f >= 155:
            card(ax, "версии: 5,0 · 5,4 · 5,7 · 6,0 — соосная и есть shaft_from_end", INK)
        return []

    return fig, anim, 190


def render(name, scene):
    fig, anim, n = scene()
    path = OUT / f"{name}.mp4"
    writer = FFMpegWriter(fps=FPS, codec="libx264", extra_args=["-crf", "18", "-pix_fmt", "yuv420p"],
                          metadata={"title": f"Харви — {name}"})
    animation = FuncAnimation(fig, anim, frames=n, interval=1000 / FPS)
    animation.save(str(path), writer=writer, dpi=DPI)
    anim(n - 1)
    fig.savefig(str(OUT / f"{name}.png"), dpi=DPI, facecolor=WHITE)
    plt.close(fig)
    print(path)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    render("gauge-horn_top", scene_horn_gauge)
    render("gauge-shaft_from_end", scene_shaft_gauge)
