"""Харви «Компакт мини»: калибры-приспособления для замера STS3032 без штангенциркуля.

Два семейства мелких деталей (1–3 г каждая), печать на столе, без поддержек:

1. gauge_horn_top_X — подкова (С-шайба) высотой X мм. Пододвигается боком на вал
   под качалку; верхняя грань должна быть вровень с БЛИЖНЕЙ гранью диска качалки.
   Версии X = 4,0 / 4,4 / 4,8 / 5,2 / 5,6 (в CAD 4,8).
2. gauge_shaft_end_X — планка с эталонным краем и отверстием Ø8 под вал на
   расстоянии X от края. Эталонный край — заподлицо с торцом корпуса привода,
   планка опускается на вал: соосность вала с отверстием даёт shaft_from_end.
   Версии X = 5,0 / 5,4 / 5,7 / 6,0 (в CAD 5,7).

Запуск: C:\\venvs\\harvey-cad\\Scripts\\python.exe fit_gauges.py
Результат: STL в stl/fit_gauges/, проверка водонепроницаемости и габаритов.
"""
import os
import sys

import numpy as np
import trimesh
from manifold3d import Manifold

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stl", "fit_gauges")

HORN_HEIGHTS = (4.0, 4.4, 4.8, 5.2, 5.6)   # все кратны слою 0,2
SHAFT_DISTANCES = (5.0, 5.4, 5.7, 6.0)


def to_trimesh(solid):
    mesh = solid.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties),
                           faces=np.asarray(mesh.tri_verts), process=False)


def horn_gauge(x):
    """Подкова: кольцо Ø20/Ø12 с прорезью 12 мм на вал, высота x."""
    outer = Manifold.cylinder(x, 10, 10, 96)
    inner = Manifold.cylinder(x, 6, 6, 96)
    slot = Manifold.cube((12, 12, x)).translate((0, -6, 0))
    return outer - inner - slot


def shaft_gauge(x):
    """Планка (x+6) × 14 × 2,5 с отверстием Ø8 в (x, 0); эталонный край — x=0."""
    plate = Manifold.cube((x + 6, 14, 2.5)).translate((0, -7, 0))
    hole = Manifold.cylinder(2.5, 4, 4, 64).translate((x, 0, 0))
    return plate - hole


def check(name, mesh, expected_bounds):
    assert mesh.is_watertight, f"{name}: сетка не водонепроницаема"
    assert mesh.volume > 0, f"{name}: нулевой объём"
    lo, hi = mesh.bounds
    for axis in range(3):
        # допуск 0,05 — дискретизация окружности и пересечения с прорезью
        assert abs(lo[axis] - expected_bounds[0][axis]) < 0.05, f"{name}: низ по оси {axis}: {lo[axis]}"
        assert abs(hi[axis] - expected_bounds[1][axis]) < 0.05, f"{name}: верх по оси {axis}: {hi[axis]}"
    print(f"  {name}: OK, габариты {np.round(hi - lo, 2)}, объём {mesh.volume:.0f} мм³ "
          f"(~{mesh.volume * 1.24e-3:.1f} г PLA)")


def main():
    os.makedirs(OUT, exist_ok=True)
    for x in HORN_HEIGHTS:
        name = f"gauge_horn_top_{x:.1f}"
        mesh = to_trimesh(horn_gauge(x))
        # прорезь срезает кольцо по y = ±6: максимум по x — sqrt(10² − 6²) = 8
        check(name, mesh, ((-10, -10, 0), (8, 10, x)))
        mesh.export(os.path.join(OUT, name + ".stl"))
    for x in SHAFT_DISTANCES:
        name = f"gauge_shaft_end_{x:.1f}"
        mesh = to_trimesh(shaft_gauge(x))
        check(name, mesh, ((0, -7, 0), (x + 6, 7, 2.5)))
        mesh.export(os.path.join(OUT, name + ".stl"))
    print(f"Готово: {len(HORN_HEIGHTS) + len(SHAFT_DISTANCES)} STL в {OUT}")


if __name__ == "__main__":
    main()
