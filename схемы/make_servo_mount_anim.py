"""Харви: анимация «как крепятся приводы STS3032» (гнездо + торцевая резьба,
диск на качалку по PCD Ø10). Схема не в масштабе.
Запуск: C:\\venvs\\harvey-schemes\\Scripts\\python.exe make_servo_mount_anim.py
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

W, H, FPS, DPI = 128, 72, 20, 150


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
    ax.text(64, 8, text, fontsize=13, weight="bold", color=color, ha="center")


def scene_mount():
    fig, ax = base_fig()

    def anim(f):
        ax.clear()
        ax.set_xlim(0, W)
        ax.set_ylim(0, H)
        ax.axis("off")
        title(ax, "Привод в гнезде: торцевая резьба M2",
              "корпус зажат гнездом кронштейна и пластиной на торце")

        # корпус, вал, качалка
        rrect(ax, 40, 18, 30, 34, CASE)
        ax.text(55, 35, "корпус", fontsize=11, color=WHITE, ha="center")
        rrect(ax, 50, 52, 6, 11, SHAFT)
        rrect(ax, 44, 57, 18, 1.2, HORN, ec=INK, lw=0.3, r=0.3)
        ax.text(53, 60, "качалка", fontsize=9, color=INK, ha="center")
        # торцевая грань (левая) с 6 резьбовыми отверстиями M2
        ax.add_patch(Rectangle((39, 20), 1, 30, facecolor=TEAL, edgecolor="none"))
        for yy in (24, 33, 42):
            ax.add_patch(Circle((40, yy), 1.0, facecolor=WHITE, edgecolor=INK, lw=0.5))
        ax.text(36, 55, "6 × M2\nна торце", fontsize=8, color=INK, ha="center")

        # кронштейн (гнездо): U-образный обхват слева
        off = lerp(-46, 0, (f - 10) / 25) if f >= 10 else -46
        rrect(ax, 34 + off, 14, 6, 40, "#6B7B8A")          # левая стенка гнезда
        rrect(ax, 34 + off, 14, 40, 4, "#6B7B8A")         # дно гнезда
        rrect(ax, 70 + off, 14, 4, 40, "#6B7B8A")         # правая стенка
        ax.text(31 + off, 34, "гнездо", fontsize=9, color=WHITE, ha="center", rotation=90)

        # пластина на торец привода (приезжает слева)
        if f >= 35:
            offp = lerp(-40, 0, (f - 35) / 20)
            rrect(ax, 37.5 + offp, 18, 2.5, 34, CAL, ec=CAL_E, lw=0.8, r=0.4)
            ax.text(38.7 + offp, 35, "пластина", fontsize=8, color=INK, ha="center", rotation=90)
            # винты M2 в торцевую резьбу (влетают слева)
            if f >= 60:
                offs = lerp(-30, 0, (f - 60) / 20)
                for yy in (24, 33, 42):
                    ax.add_patch(Rectangle((32 + offs, yy - 0.4), 8, 0.8, facecolor=ACCENT, edgecolor="none"))
                ax.text(34 + offs, 47, "винты M2", fontsize=8, color=ACCENT, ha="center")

        if f >= 85:
            card(ax, "привод зажат: гнездо + пластина + винты в торцевую резьбу", TEAL)
        return []

    return fig, anim, 190


def scene_horn():
    fig, ax = base_fig()

    def anim(f):
        ax.clear()
        ax.set_xlim(0, W)
        ax.set_ylim(0, H)
        ax.axis("off")
        title(ax, "Диск на качалку: 4 винта M2 по окружности Ø10",
              "качалка передаёт вращение вала на следующее звено")

        # верхняя грань корпуса и качалка
        rrect(ax, 40, 26, 46, 24, CASE)
        ax.text(63, 38, "корпус", fontsize=11, color=WHITE, ha="center")
        ax.add_patch(Circle((58, 38), 13, facecolor=HORN, edgecolor="none"))
        ax.add_patch(Circle((58, 38), 7, facecolor=SHAFT, edgecolor="none"))
        ax.text(58, 37, "вал", fontsize=8, color=WHITE, ha="center")
        ax.text(58, 54, "качалка Ø13", fontsize=9, color=INK, ha="center")
        # 8 резьбовых отверстий M2 на PCD Ø10
        import math
        for i in range(8):
            a = math.radians(i * 45)
            ax.add_patch(Circle((58 + 10 * math.cos(a), 38 + 10 * math.sin(a)), 1.0,
                                facecolor=WHITE, edgecolor=INK, lw=0.5))
        ax.text(70, 51, "8 × M2\nна Ø10", fontsize=8, color=INK, ha="left")

        # печатный диск звена (опускается сверху)
        off = lerp(34, 0, (f - 10) / 25) if f >= 10 else 34
        ax.add_patch(Circle((58, 38 + off), 16, facecolor=CAL, edgecolor=CAL_E, lw=1.0))
        ax.add_patch(Circle((58, 38 + off), 7, facecolor=SHAFT, edgecolor="none"))
        ax.text(58, 38 + off + 12, "диск звена", fontsize=9, color=INK, ha="center")
        # 4 винта M2 (влетают)
        if f >= 35:
            offs = lerp(20, 0, (f - 35) / 20)
            for a in (0, 90, 180, 270):
                r = math.radians(a)
                ax.add_patch(Circle((58 + 10 * math.cos(r), 38 + 10 * math.sin(r) + offs), 1.4,
                                    facecolor=ACCENT, edgecolor="none"))
            ax.text(58, 20 + offs, "4 винта M2", fontsize=9, color=ACCENT, ha="center")

        # следующее звено (приезжает справа)
        if f >= 60:
            offn = lerp(46, 0, (f - 60) / 20)
            rrect(ax, 74 + offn, 34, 34, 8, "#6B7B8A")
            ax.text(91 + offn, 38, "следующее звено", fontsize=9, color=WHITE, ha="center")

        if f >= 85:
            card(ax, "диск + 4 винта M2 в PCD Ø10 качалки → звено крутится с валом", TEAL)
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
    render("mount-servo_bracket", scene_mount)
    render("mount-horn_disk", scene_horn)
