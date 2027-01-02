"""Картинка варианта Д: разрез головы глаза сбоку в нижнем и верхнем положении камеры + вид лица спереди.
Числа — из tilt_geom.py и tilt_linkage.json (его пишет tilt_head.py).    py -3.14 plot_tilt.py
"""
import json, math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
import tilt_geom as T

HERE = os.path.dirname(os.path.abspath(__file__))
lk = json.load(open(os.path.join(HERE, "tilt_linkage.json"), encoding="utf-8"))
l = T.L0; Z = lambda z: z - l            # рисуем высоту от оси объектива в нынешнем положении


def cam_poly(pts, t):
    return [(x, Z(z)) for x, z in (T.cam2eye(px, pz, t) for px, pz in pts)]


def rect(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def side(ax, t, title):
    ax.set_title(title, fontsize=12)
    ax.add_patch(Polygon(rect(-1.8, 17.4, -11.3, 32.8), closed=True, fill=False, ls="--", ec="#999", lw=1.0, label="голова сейчас"))
    ax.add_patch(Polygon(rect(T.XB2, T.EYE_XP, -16.7, 32.8), closed=True, fc="#f3d9c4", ec="#b5651d", lw=1.5, label="новая голова"))
    ax.add_patch(Polygon(rect(T.XB2 + 1.2, T.EYE_XP, -15.2, 31.3), closed=True, fc="white", ec="none"))
    for z0, z1 in ((-16.7, -8.7), (6.7, 8.6), (28.6, 32.8)):                               # лицевая пластина с окнами
        ax.add_patch(Polygon(rect(T.EYE_XP, T.EYE_XP + 1.5, z0, z1), closed=True, fc="#222", ec="#222"))
    ax.add_patch(Polygon(rect(T.EYE_XD, T.EYE_XD + T.DISP_T, 6.6, 30.6), closed=True, fc="#9ec5e8", ec="#2b6ca3", label="экран"))
    ax.add_patch(Polygon(rect(T.XB2 + 1.2, -1.4, -15.0, 13.0), closed=True, fc="#e8e0f5", ec="#7d5fb5", hatch="///", lw=0.6, label="провода экрана и привода"))
    ax.plot([-1.15, -1.15], [-14.0, 12.0], color="#7d5fb5", lw=1.5)
    S = T.SERVO
    ax.add_patch(Polygon(rect(S["x0"], S["x0"] + S["dx"], Z(S["z0"]), Z(S["z0"] + S["dz"])), closed=True, fc="#c9e7c9", ec="#2e7d32", lw=1.2, label="привод 1,7 г"))
    # камера
    ax.add_patch(Polygon(cam_poly(rect(-2.2, -1.17, -2.2, 14.3), t), closed=True, fc="#f6b26b", ec="#b45f06", label="люлька"))
    ax.add_patch(Polygon(cam_poly([(0.05, -2.2), (1.3, -2.2), (T.PIV + 1.6, -1.2), (T.PIV + 1.6, 1.2), (1.3, 5.0), (1.3, 14.3), (0.05, 14.3)], t), closed=True, fc="#f6b26b", ec="#b45f06", alpha=0.55))
    ax.add_patch(Polygon(cam_poly(rect(-1.12, 0, -9.46, 14.4), t), closed=True, fc="#2e8b57", ec="#14532d", label="плата камеры"))
    ax.add_patch(Polygon(cam_poly(rect(0, 4.23, -5.4, 5.4), t), closed=True, fc="#444", ec="#111"))
    ax.add_patch(Polygon(cam_poly(rect(4.23, 8.3, -3.5, 3.5), t), closed=True, fc="#111", ec="#111"))
    ax.add_patch(Polygon(cam_poly(rect(-3.87, -1.12, -9.46, -3.75), t), closed=True, fc="#bbb", ec="#555"))
    qx, qz = lk["qm"]
    ax.add_patch(Polygon(cam_poly([(-2.2, 12.0), (-1.17, 12.0), (-1.17, 14.4), (qx + 1.2, qz + 0.8), (qx - 1.2, qz + 0.8), (qx - 1.2, qz - 0.8)], t), closed=True, fc="#f6b26b", ec="#b45f06"))
    ax.plot(T.AX[0], Z(T.AX[1]), "o", ms=7, mfc="white", mec="red", mew=2, label="ось качания (у передней линзы)")
    # качалка и серьга
    h, q = T.horn_tip(lk, t); e = T.elbow(lk["hax"], h, lk["crank"])
    ax.plot([lk["hax"][0], e[0], h[0]], [Z(lk["hax"][1]), Z(e[1]), Z(h[1])], color="#2e7d32", lw=3.5, solid_capstyle="round", label="качалка")
    ax.plot([h[0], q[0]], [Z(h[1]), Z(q[1])], color="#d62728", lw=2.5, solid_capstyle="round", label="серьга")
    ax.plot([lk["hax"][0], h[0], q[0]], [Z(lk["hax"][1]), Z(h[1]), Z(q[1])], "o", ms=4, color="k")
    # шлейф
    pts, ln, rmin = T.ribbon(t)
    ax.plot([p[0] for p in pts] + [pts[-1][0]], [Z(p[1]) for p in pts] + [-34], color="#1f77b4", lw=2.5, label="шлейф камеры")
    # кадр
    for d, ls in ((t + 33.5, "-"), (t - 33.5, "-"), (t, ":")):
        a = math.radians(d); ax.plot([T.AX[0], T.AX[0] + 30 * math.cos(a)], [Z(T.AX[1]), Z(T.AX[1]) + 30 * math.sin(a)], color="#e69f00", lw=1.2, ls=ls)
    ax.text(31, Z(T.AX[1]) + 30 * math.sin(math.radians(t + 33.5)) * 0.78, f"верх кадра {t + 33.5:+.0f}°", color="#a66f00", fontsize=10, ha="left")
    ax.text(31, Z(T.AX[1]) + 30 * math.sin(math.radians(t - 33.5)) * 0.78, f"низ кадра {t - 33.5:+.0f}°", color="#a66f00", fontsize=10, ha="left")
    ax.add_patch(Polygon(rect(-4, 5.4, -34, -16.7), closed=True, fc="#f3d9c4", ec="#b5651d", alpha=0.35))
    ax.text(0.7, -31.5, "шейка", fontsize=9, ha="center", color="#7a4a1a")
    ax.set_xlim(-9, 46); ax.set_ylim(-36, 36); ax.set_aspect("equal"); ax.grid(alpha=0.25)
    ax.set_xlabel("вперёд, мм"); ax.set_ylabel("вверх от оси объектива, мм")


fig, axs = plt.subplots(1, 3, figsize=(19, 8.6), gridspec_kw={"width_ratios": [1, 1, 0.62]})
fig.suptitle("Харви: плата камеры качается внутри глаза — разрез головы сбоку (набросок по габаритам, не чертёж для печати)", fontsize=14)
side(axs[0], T.P0, f"Камера вниз, {T.P0:+.0f}° — как сейчас: видны клешни у стола")
side(axs[1], T.P1, f"Камера вверх, {T.P1:+.1f}° — лицо человека у стола")
axs[0].legend(loc="upper right", fontsize=7.5, framealpha=0.95)

ax = axs[2]; ax.set_title("Лицо глаза спереди", fontsize=12)
th = [math.radians(a) for a in range(-40, 221, 4)]
out = [(14.2 * math.cos(a), 18.6 + 14.2 * math.sin(a)) for a in th]
ax.add_patch(Polygon(out + [(-14.2, -11.3), (14.2, -11.3)], closed=True, fill=False, ls="--", ec="#999", lw=1.0, label="сейчас"))
ax.add_patch(Polygon(out + [(-14.2, -16.7), (14.2, -16.7)], closed=True, fc="#222", ec="#b5651d", lw=1.5, label="новое лицо"))
ax.add_patch(Circle((0, 18.6), 10.0, fc="#9ec5e8", ec="#2b6ca3"))
sl = [(7 * math.cos(math.radians(a)), -0.3 + 7 * math.sin(math.radians(a))) for a in range(0, 181, 6)] + [(7 * math.cos(math.radians(a)), -1.7 + 7 * math.sin(math.radians(a))) for a in range(180, 361, 6)]
ax.add_patch(Polygon(sl, closed=True, fc="#555", ec="white", lw=1.2, label="окно объектива: 14 × 15,4 мм"))
ax.add_patch(Circle((0, -2.9), 7.0, fill=False, ec="#ffcc00", ls="--", lw=1.2, label="окно сейчас: Ø14"))
ax.add_patch(Circle((0, -1.8), 3.5, fc="#111", ec="#888"))
ax.set_xlim(-18, 18); ax.set_ylim(-36, 36); ax.set_aspect("equal"); ax.grid(alpha=0.25); ax.set_xlabel("поперёк, мм")
ax.legend(loc="lower center", fontsize=8.5, framealpha=0.95)
ax.text(0, -21.5, "подбородок ниже на 5,4 мм", ha="center", fontsize=9, color="#7a4a1a")
fig.tight_layout(rect=(0, 0, 1, 0.95))
out_png = os.path.join(HERE, "голова_с_качающейся_камерой.png")
fig.savefig(out_png, dpi=120); print(out_png)
