"""Харви: анимированные схемы замеров horn_top и shaft_from_end (STS3032).

Сценарий каждого ролика: сцена → штангенциркуль подъезжает → губки встают на
плоскости → размерная линия → карточка с ожидаемым значением и допуском.
Схема не в масштабе — реальные миллиметры подписаны на размерных линиях.
Запуск: C:\\venvs\\harvey-schemes\\Scripts\\python.exe make_measure_anim.py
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

W, H, FPS, DPI = 128, 72, 20, 150  # холст 12,8×7,2 дюйма → 1920×1080


def base_fig():
    # холст 12,8×7,2 дюйма (100 условных единиц на дюйм), разрешение — DPI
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


def dim_h(ax, x0, x1, y, label, color=INK, size=12):
    ax.annotate("", xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle="<->", color=color, lw=1.8))
    ax.text((x0 + x1) / 2, y + 1.7, label, fontsize=size, weight="bold", color=color, ha="center")


def ease(t):
    return t * t * (3 - 2 * t)


def scene_horn_top():
    """Размер 1: horn_top — боковой вид. Корпус слева направо, торец с валом
    слева. Вал торчит из корпуса, на валу тонкий диск качалки. Замер: от
    торцевой грани корпуса (x=30) до ближней грани диска (x=26). Ожидается
    4,8 мм. Губки едут справа: подвижная — к грани корпуса, неподвижная
    (длинная) — к грани качалки."""
    fig, ax = base_fig()
    mov = {"rail": 150.0, "fix": 150.0, "mov": 150.0}

    def anim(f):
        ax.clear()
        ax.set_xlim(0, W)
        ax.set_ylim(0, H)
        ax.axis("off")
        title(ax, "Размер 1 · horn_top",
              "от плоскости корпуса до ближней плоскости качалки (не до конца вала!)")

        # --- статика: сервис боком ---
        rrect(ax, 30, 28, 52, 24, CASE)                        # корпус, грань вала слева (x=30)
        ax.add_patch(Rectangle((28.8, 30), 1.2, 20, facecolor=TEAL, edgecolor="none"))
        rrect(ax, 21, 36.5, 9, 7, SHAFT)                       # вал Ø7, торчит из корпуса
        rrect(ax, 26, 31, 1.2, 18, HORN, ec=INK, lw=0.3, r=0.3)  # диск качалки торцом
        ax.text(56, 40.5, "корпус", fontsize=11, color=WHITE, ha="center")
        ax.text(26.6, 52.3, "качалка", fontsize=9, color=INK, ha="center")
        ax.text(24, 33.8, "вал Ø7", fontsize=8, color=INK, ha="center")
        ax.text(64, 24, "схема не в масштабе · значения в миллиметрах",
                fontsize=9, color=MUTED, ha="center")

        # --- штангенциркуль: рейка справа ---
        if f >= 10:
            t = ease(min(1, (f - 10) / 20))
            mov["rail"] = 150 - 54 * t
        rx = mov["rail"]
        rrect(ax, rx, 14, 4, 46, CAL, ec=CAL_E, lw=0.8, r=0.8)      # рейка
        rrect(ax, rx - 1, 7, 6, 7, "#B9C6D2", ec=CAL_E, lw=0.8, r=0.8)  # головка с дисплеем
        ax.text(rx + 2, 10.5, "0.00", fontsize=8, color=INK, ha="center", va="center")

        # --- неподвижная (длинная) губка → ближняя грань качалки (x=26) ---
        if f >= 30:
            t = ease(min(1, (f - 30) / 15))
            mov["fix"] = 150 - (150 - 26) * t
        fx = mov["fix"]
        if fx < rx - 0.5:
            ax.add_patch(Rectangle((fx, 46.6), rx - fx, 0.9, facecolor=CAL, edgecolor="none"))
            ax.add_patch(Rectangle((fx - 1.2, 45.4), 1.2, 3.3, facecolor=TEAL, edgecolor="none"))

        # --- подвижная губка → грань корпуса (x=30) ---
        if f >= 45:
            t = ease(min(1, (f - 45) / 20))
            mov["mov"] = 150 - (150 - 30) * t
        mx = mov["mov"]
        if mx < rx - 0.5:
            ax.add_patch(Rectangle((mx + 1.4, 17.4), rx - mx - 1.4, 0.9, facecolor=CAL, edgecolor="none"))
            ax.add_patch(Rectangle((mx, 16.2), 1.4, 3.3, facecolor=ACCENT, edgecolor="none"))

        # --- размерная линия и карточка ---
        if f >= 65:
            ax.plot([26, 26], [45.4, 10], color=TEAL, lw=1.1, ls=(0, (4, 3)))
            ax.plot([30, 30], [16.2, 10], color=ACCENT, lw=1.1, ls=(0, (4, 3)))
            dim_h(ax, 26, 30, 10, "horn_top", TEAL)
            ax.text(64, 4.5, "в CAD 4,8 мм · допуск ±0,3 · мерь 3 раза, запиши среднее",
                    fontsize=10, color=INK, ha="center")
        return []

    return fig, anim, 160


def scene_shaft_from_end():
    """Размер 2: shaft_from_end — вид сверху. Корпус лежит, торец слева (x=30),
    сверху круг качалки Ø13 и вал Ø7 с центром в x=46. Замер: от торца корпуса
    до ЦЕНТРА вала. Приём: до ближнего края вала (x=39) + половина Ø7 (+3,5).
    Ожидается 5,7 мм. Рейка снизу, губки-пластины подъезжают снизу вверх."""
    fig, ax = base_fig()
    mov = {"rail": -24.0, "fix": 60.0, "mov": 80.0}

    def anim(f):
        ax.clear()
        ax.set_xlim(0, W)
        ax.set_ylim(0, H)
        ax.axis("off")
        title(ax, "Размер 2 · shaft_from_end", "от ближнего торца корпуса до центра вала")

        # --- статика: корпус сверху ---
        rrect(ax, 30, 28, 64, 34, CASE)                            # корпус 27,5 × 23
        ax.add_patch(Rectangle((28.8, 30), 1.2, 28, facecolor=TEAL, edgecolor="none"))  # торец замера
        ax.add_patch(Circle((46, 45), 13, facecolor=HORN, edgecolor="none"))   # качалка Ø13
        ax.add_patch(Circle((46, 45), 7, facecolor=SHAFT, edgecolor="none"))    # вал Ø7
        ax.text(74, 45, "корпус", fontsize=11, color=WHITE, ha="center")
        ax.text(46, 60.2, "качалка Ø13", fontsize=9, color=INK, ha="center")
        ax.text(46, 44, "вал", fontsize=8, color=WHITE, ha="center")
        ax.text(76, 32.5, "схема не в масштабе · значения в мм", fontsize=8, color=MUTED, ha="center")

        # --- рейка снизу ---
        if f >= 10:
            t = ease(min(1, (f - 10) / 20))
            mov["rail"] = -24 + 34 * t
        ry = mov["rail"]
        rrect(ax, 24, ry, 76, 4, CAL, ec=CAL_E, lw=0.8, r=0.8)
        rrect(ax, 100, ry - 1, 7, 6, "#B9C6D2", ec=CAL_E, lw=0.8, r=0.8)
        ax.text(103.5, ry + 2, "0.00", fontsize=8, color=INK, ha="center", va="center", rotation=90)

        # --- неподвижная губка → торец корпуса (грань x=30) ---
        if f >= 30:
            t = ease(min(1, (f - 30) / 15))
            mov["fix"] = 60 - (60 - 30) * t
            fx = mov["fix"]      # измерительная грань — правая кромка пластины
            rrect(ax, fx - 8, ry + 4, 8, 11, CAL, ec=CAL_E, lw=0.6, r=0.4)
            ax.add_patch(Rectangle((fx - 1.2, ry + 4), 1.2, 11, facecolor=TEAL, edgecolor="none"))

        # --- подвижная губка → ближний край вала (x=39) ---
        if f >= 45:
            t = ease(min(1, (f - 45) / 20))
            mov["mov"] = 80 - (80 - 39) * t
            mx = mov["mov"]      # измерительная грань — левая кромка пластины
            rrect(ax, mx, ry + 4, 8, 11, CAL, ec=CAL_E, lw=0.6, r=0.4)
            ax.add_patch(Rectangle((mx, ry + 15), 1.4, 1.8, facecolor=ACCENT, edgecolor="none"))

        # --- размерные линии и карточка ---
        if f >= 65:
            # выноски от губок к измеряемым плоскостям
            ax.plot([29.4, 29.4], [25, 46], color=TEAL, lw=1.1, ls=(0, (4, 3)))
            ax.plot([39, 39], [25, 45], color=ACCENT, lw=1.1, ls=(0, (4, 3)))
            # приём: до ближнего края вала + половина диаметра
            ax.annotate("", xy=(30, 31.2), xytext=(39, 31.2), arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.6))
            ax.annotate("", xy=(39, 31.2), xytext=(46, 31.2), arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.6))
            ax.text(34.5, 33.6, "до края", fontsize=9, weight="bold", color=TEAL, ha="center")
            ax.text(42.5, 33.6, "+ Ø/2", fontsize=9, weight="bold", color=ACCENT, ha="center")
            ax.plot([46, 46], [31.2, 45], color=MUTED, lw=1, ls=(0, (4, 3)))
            dim_h(ax, 30, 46, 24, "shaft_from_end", INK)
            ax.text(64, 4.5, "ожидается 5,7 = до края вала + 3,5 · допуск ±0,3 · мерь 3 раза",
                    fontsize=10, color=INK, ha="center")
        return []

    return fig, anim, 150


def render(name, scene):
    fig, anim, n = scene()
    path = OUT / f"{name}.mp4"
    writer = FFMpegWriter(fps=FPS, codec="libx264", extra_args=["-crf", "18", "-pix_fmt", "yuv420p"],
                          metadata={"title": f"Харви — {name}"})
    animation = FuncAnimation(fig, anim, frames=n, interval=1000 / FPS)
    animation.save(str(path), writer=writer, dpi=DPI)
    # последний кадр — статичная картинка (та же фигура, не gcf!)
    anim(n - 1)
    fig.savefig(str(OUT / f"{name}.png"), dpi=DPI, facecolor=WHITE)
    plt.close(fig)
    print(path)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    render("measure-horn_top", scene_horn_top)
    render("measure-shaft_from_end", scene_shaft_from_end)
