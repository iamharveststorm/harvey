"""Картинка сборки глаза с качающейся камерой из STL в _render (их пишет tilt_parts.py).  py -3.14 plot_parts.py"""
import os, glob, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

HERE = os.path.dirname(os.path.abspath(__file__)); RD = os.path.join(HERE, "_render")
COL = {"стебелёк": "#c9ccd1", "лицо": "#33363b", "экран": "#3f6fb5", "привод": "#e0892b", "плата": "#2f9e62", "люлька": "#d64f4f",
       "люлька_зад": "#d64f4f", "люлька_перед": "#d64f4f", "рычаг": "#8a4fd6", "серьга": "#111111", "крепёж": "#f2d21b", "крепёж2": "#f2d21b"}
NAME = {"стебелёк": "стебелёк с головой (печать)", "лицо": "лицо с окном (печать)", "экран": "экран глаза", "привод": "привод 1,7 г (размеры продавца)", "плата": "камера",
        "люлька": "люлька платы (печать)", "рычаг": "рычаг на валу (печать)", "серьга": "серьга из проволоки 0,9", "крепёж": "планка привода и 3 самореза M2"}


def stl(path):
    with open(path, "rb") as f:
        f.seek(80); n = int(np.frombuffer(f.read(4), "<u4")[0])
        d = np.frombuffer(f.read(n * 50), dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    return d["v"].astype(float)


def draw(ax, tag, elev, azim, title, zlim):
    light = np.array([0.4, -0.7, 0.6]); light /= np.linalg.norm(light)
    V, F = [], []
    for p in sorted(glob.glob(os.path.join(RD, f"{tag}__*.stl"))):
        k = os.path.basename(p)[len(tag) + 2:-4]; v = stl(p)
        nrm = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); ln = np.linalg.norm(nrm, axis=1); ln[ln == 0] = 1
        sh = 0.55 + 0.45 * np.abs((nrm / ln[:, None]) @ light)
        c = np.array(matplotlib.colors.to_rgb(COL[k])); fc = np.clip(sh[:, None] * c[None, :], 0, 1)
        V.append(v); F.append(fc)
    ax.add_collection3d(Poly3DCollection(np.concatenate(V), facecolors=np.concatenate(F), edgecolors="none", linewidths=0))
    ax.set_xlim(-8, 52 if tag == "explode" else 22); ax.set_ylim(-17, 17); ax.set_zlim(*zlim)
    ax.set_box_aspect((60 if tag == "explode" else 30, 34, zlim[1] - zlim[0])); ax.view_init(elev=elev, azim=azim); ax.set_axis_off(); ax.set_title(title, fontsize=11)


fig = plt.figure(figsize=(17, 8.2), dpi=150)
a1 = fig.add_subplot(1, 3, 1, projection="3d"); draw(a1, "low", 6, 82, "Камера смотрит вниз (−15°): клешни и стол\nбоковая стенка снята", (6, 70))
a2 = fig.add_subplot(1, 3, 2, projection="3d"); draw(a2, "high", 6, 82, "Камера смотрит вверх (+22,5°): человек у стола\nбоковая стенка снята", (6, 70))
a3 = fig.add_subplot(1, 3, 3, projection="3d"); draw(a3, "explode", 14, 62, "Порядок сборки (детали разнесены вперёд)", (6, 70))
h = [plt.Rectangle((0, 0), 1, 1, color=COL[k]) for k in NAME]
fig.legend(h, list(NAME.values()), loc="lower center", ncol=4, fontsize=10, frameon=False)
fig.suptitle("Глаз Харви с качающейся платой камеры: предварительный механизм (зазоры 0,4 мм, крепёж на винтах; привод ещё не обмерен)", fontsize=13)
fig.subplots_adjust(left=0, right=1, top=0.9, bottom=0.08, wspace=-0.05)
out = os.path.join(HERE, "механизм_качания_камеры.png"); fig.savefig(out); print(out)
