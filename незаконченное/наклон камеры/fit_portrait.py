"""Вариант В: помещается ли плата Camera Module 3, повёрнутая на 90° (кадр стоя) и наклонённая вверх, в голову глаза из CAD.
Только чтение копии CAD в src/. Полость головы — как в eye_stalk(): _head(1.5, …) (стенка 1,5 мм).
    uv run --offline --no-project --python 3.12 --with manifold3d==4.0.0 --with trimesh==5.2.6 --with numpy python fit_portrait.py > fit_portrait.log
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "src", "модели", "мини")]
import harvey_mini_parts as M
boxr, cyl, G = M.boxr, M.cyl, M.G
l = G["stalk"]


def camera(roll, up, dy=0.0, dz=0.0):
    """Плата с объективом и разъёмом шлейфа в системе глаза: roll — поворот вокруг оси объектива, up — наклон вверх."""
    board = boxr(-1.12, 0, -12.5, 12.5, -9.46, 14.4); lens = boxr(0, 4.23, -5.4, 5.4, -5.4, 5.4) + cyl(8.3, 3.5, 4.15, 0, 0, "x")
    conn = boxr(-3.87, -1.12, -9.8, 9.8, -9.46, -3.75); flex = boxr(0, 2.0, -4.45, 4.45, 0, 12.7)
    tf = lambda m: m.rotate([roll, 0, 0]).rotate([0, -up, 0]).translate([M.CAM_X, dy, l + dz])
    return {"плата": tf(board), "объектив": tf(lens), "разъём шлейфа": tf(conn), "шлейф датчика": tf(flex)}


cavity = M._head(1.5, M.EYE_XB + 1.2, 40)                       # внутренность головы (спереди открыта до лицевой пластины)
shell = M._head(0.0, M.EYE_XB - 5, 40)                           # наружный контур
disp = M.display(1)
cb = cavity.bounding_box(); print(f"полость головы: y {cb[1]:.1f}…{cb[4]:.1f}, низ z = {cb[2] - l:+.1f} от оси объектива (l = {l}); экран: низ z = {disp.bounding_box()[2] - l:+.1f}, x {disp.bounding_box()[0]:.1f}…{disp.bounding_box()[3]:.1f}")
print(f"лицевая пластина: x {M.EYE_XP:.1f}…{M.EYE_XP + 1.5:.1f}; окно экрана: низ z = {M.EYE_DZ - (G['disp_d'] / 2 - 2):+.1f} от оси объектива")
for name, roll, up, dy, dz in (("как сейчас: кадр лёжа, −15°", 0, -15, 0, 0),
                               ("кадр стоя, +5°, разъём к середине робота (−y)", -90, 5, 0, 0), ("кадр стоя, +5°, разъём наружу (+y)", 90, 5, 0, 0),
                               ("кадр стоя, +5°, разъём к середине, плата по центру (объектив сдвинут на 2,47)", -90, 5, -2.47, 0),
                               ("кадр стоя, +5°, разъём наружу, плата по центру", 90, 5, 2.47, 0),
                               ("кадр стоя, +10°, разъём к середине, плата по центру", -90, 10, -2.47, 0),
                               ("кадр стоя, +5°, плата по центру, объектив на 2 мм выше", -90, 5, -2.47, 2.0)):
    c = camera(roll, up, dy, dz); print(f"\n{name}:")
    for k, m in c.items():
        b = m.bounding_box(); out = (m - cavity).volume(); outer = (m - shell).volume()
        print(f"   {k:14s} x {b[0]:5.1f}…{b[3]:5.1f}  y {b[1]:6.1f}…{b[4]:5.1f}  z {b[2] - l:+6.1f}…{b[5] - l:+5.1f} от оси; вне полости {out:6.1f} мм³, сквозь наружную стенку {outer:5.1f} мм³, в экране {(m ^ disp).volume():.1f} мм³")
    tip_z = c["объектив"].bounding_box()[5] - l
    print(f"   верх оправы объектива {tip_z:+.1f} мм от оси; до низа экрана {disp.bounding_box()[2] - l - tip_z:.1f} мм")
    ax = 11.5 * math.tan(math.radians(up))
    print(f"   ось объектива на лицевой пластине: z = {dz + ax:+.1f}; раструб r = 7 → верх {dz + ax + 7:+.1f}, низ окна экрана {M.EYE_DZ - (G['disp_d'] / 2 - 2):+.1f}")
