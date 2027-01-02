"""Вариант Д, прорисовка: голова глаза с качающейся платой камеры. Новые детали — только здесь, основной CAD не меняется.
Голова: подбородок ниже на DROP, задняя стенка дальше (канал проводов экрана + щиток). Плата на люльке: два ушка спереди,
цапфы Ø3 — в пазах боковых стенок на оси входного зрачка, спереди пазы запирает лицевая пластина; сзади рамка с выступом над
верхним краем платы. Привод 1,7 г стоит за экраном, качалка через серьгу тянет выступ.
    uv run --offline --no-project --python 3.12 --with manifold3d==4.0.0 --with trimesh==5.2.6 --with numpy python tilt_head.py > tilt_head.log
"""
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "src", "модели", "мини"), HERE]
import harvey_mini_parts as M
import tilt_geom as T
boxr, cyl, G, U, hull = M.boxr, M.cyl, M.G, M.U, M.hull
l = G["stalk"]
assert abs(l - T.L0) < 1e-9 and abs(M.CAM_X - T.CAM_X) < 1e-9 and abs(M.EYE_XP - T.EYE_XP) < 1e-9, "tilt_geom расходится с CAD"
lk = T.linkage()
assert lk, "передача не найдена"
json.dump(lk, open(os.path.join(HERE, "tilt_linkage.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def head2(d, x0, x1):
    c = lambda r, y, z: cyl(x1 - x0, r, (x0 + x1) / 2, y, z, "x")
    return hull(c(14.2 - d, 0, l + M.EYE_DZ), c(3.4 - d, 10.8, l - 7.9 - T.DROP), c(3.4 - d, -10.8, l - 7.9 - T.DROP))


ax, az = T.AX; S = T.SERVO
cavity = head2(1.5, T.XB2 + 1.2, 40)
servo = boxr(S["x0"], S["x0"] + S["dx"], -S["dy"] / 2 - S["horn"] / 2, S["dy"] / 2 - S["horn"] / 2, S["z0"], S["z0"] + S["dz"])   # корпус сдвинут к −y, качалка у +y
shell = M.Manifold.batch_hull([head2(1.2, T.XB2, M.EYE_XP), head2(0, T.XB2 + 1.4, M.EYE_XP + 1.5)]) - cavity - head2(0.7, M.EYE_XP, 40)
bump = (servo - cavity).volume()
for sy in (1, -1):                                   # гнёзда цапф с заходом спереди
    shell -= hull(cyl(1.4, 1.7, ax, sy * 12.9, az, "y"), cyl(1.4, 1.7, M.EYE_XP + 2, sy * 12.9, az, "y"))
seat = (head2(1.4, 7.0, M.EYE_XD - 0.05) - cyl(40, 9.5, 0, 0, l + M.EYE_DZ, "x")) ^ boxr(-9, 40, -40, 40, l + 15.2, 99)      # упор экрана: только передняя часть
seat -= boxr(0, 40, T.Y_ROD - 2.0, 13, l + 10, l + 26)                                                                    # вырез под качалку и серьгу
shield = boxr(-1.4, -0.9, -6.0, 6.0, l - 14.0, l + 12.0)                                                                  # щиток между платой и проводами экрана
wires = boxr(T.XB2 + 1.2, -1.4, -4.0, 4.0, l - 15.0, l + 13.0)                                                            # канал: 8 проводов экрана + 3 провода привода
display = M.display(1)
face = head2(0.8, M.EYE_XP, M.EYE_XP + 1.5) - cyl(9, G["disp_d"] / 2 - 2, M.EYE_XP, 0, l + M.EYE_DZ, "x")
z_lo, z_hi = l - 8.7, l + 6.7                                                                                             # окно объектива по fit_tilt.log
face -= hull(cyl(9, 7.0, M.EYE_XP, 0, z_lo + 7.0, "x"), cyl(9, 7.0, M.EYE_XP, 0, z_hi - 7.0, "x"))


def module():
    return (boxr(-1.12, 0, -12.5, 12.5, -9.46, 14.4) + boxr(0, 4.23, -5.4, 5.4, -5.4, 5.4) + cyl(8.3, 3.5, 4.15, 0, 0, "x")
            + boxr(0, 2.0, -4.45, 4.45, 0, 12.7) + boxr(-3.87, -1.12, -9.8, 9.8, -9.46, -3.75))


def cradle():
    """Люлька в системе камеры: ушки перед платой, бобышки оси и цапфы; сзади рамка 1 мм и выступ под серьгу над верхним краем."""
    m = []
    for sy in (1, -1):
        y0, y1 = sorted((sy * 10.2, sy * 12.2))
        m += [hull(boxr(0.05, 1.3, y0, y1, -2.2, 5.0), cyl(y1 - y0, 2.0, T.PIV, (y0 + y1) / 2, 0, "y")) + boxr(0.05, 1.3, y0, y1, -2.2, 14.3),
              cyl(1.2, 1.5, T.PIV, sy * 12.8, 0, "y"), boxr(-2.2, -1.17, min(sy * 8.7, sy * 12.2), max(sy * 8.7, sy * 12.2), -2.2, 14.3)]

    qx, qz = lk["qm"]
    m.append(hull(boxr(-2.2, -1.17, T.Y_ROD - 0.8, T.Y_ROD + 2.2, 12.0, 14.4), cyl(3.0, 1.4, qx, T.Y_ROD + 0.7, qz, "y")))      # выступ с пальцем серьги
    return U(m)


def to_eye(m, t):
    return m.translate([-T.PIV, 0, 0]).rotate([0, -t, 0]).translate([ax, 0, az])


print(f"ось качания в системе глаза: x {ax:.2f}, z l{az - l:+.2f}; ход камеры {T.P0:+.1f}…{T.P1:+.1f}°")
print(f"привод стоит за экраном: x {S['x0']:.1f}…{S['x0'] + S['dx']:.1f}, z l{S['z0'] - l:+.1f}…l{S['z0'] + S['dz'] - l:+.1f}; вал {lk['end']}: x {lk['hax'][0]:.1f}, z l{lk['hax'][1] - l:+.1f}")
print(f"передача: качалка-рычаг {lk['r']:.0f} мм ходит {lk['a0']:+.0f}…{lk['a1']:+.0f}° (размах {lk['span']:.0f}°), серьга {lk['L']:.1f} мм, палец на люльке в {lk['arm']:.1f} мм от оси качания "
      f"(точка камеры x {lk['qm'][0]}, z {lk['qm'][1]}); худший угол передачи {lk['worst']:.0f}°")
print(f"   момент на люльке ≈ момент привода × {lk['arm'] / lk['r']:.1f} в середине хода и × {lk['arm'] / lk['r'] * math.sin(math.radians(lk['worst'])):.1f} в худшей точке")

ts = [T.P0 + (T.P1 - T.P0) * i / 15 for i in range(16)]
mods = [to_eye(module(), t) for t in ts]; crs = [to_eye(cradle(), t) for t in ts]
sw_mod, sw_cr = U(mods), U(crs)
rods = []
for t in ts:
    h, q = T.horn_tip(lk, t); e = T.elbow(lk["hax"], h, lk["crank"]); y = T.Y_ROD
    rods.append(M.rod((h[0], y + 1.6, h[1]), (q[0], y + 1.6, q[1]), 0.6)                              # серьга — рядом с выступом, со стороны стенки
                + M.rod((lk["hax"][0], y, lk["hax"][1]), (e[0], y, e[1]), 0.8) + M.rod((e[0], y, e[1]), (h[0], y, h[1]), 0.8))
sw_rod = U(rods)
parts = {"корпус головы": shell, "упор экрана": seat, "щиток": shield, "канал проводов": wires, "экран": display, "лицо": face, "привод": servo}
print("\nпересечения на всём ходе, мм³ (0 — свободно):")
for nm, mv in (("камера", sw_mod), ("люлька", sw_cr), ("качалка с серьгой", sw_rod)):
    print(f"   {nm:18s}" + "; ".join(f"{k} {(mv ^ p).volume():.1f}" for k, p in parts.items()))
print(f"   качалка с серьгой против камеры в тех же положениях: {max((r ^ m).volume() for r, m in zip(rods, mods)):.1f} мм³")
print("   неподвижные между собой: " + "; ".join(f"{a}–{b} {(parts[a] ^ parts[b]).volume():.1f}" for a, b in (("привод", "корпус головы"), ("привод", "экран"), ("привод", "упор экрана"), ("привод", "канал проводов"), ("щиток", "канал проводов"), ("экран", "упор экрана"))))
print(f"   привод выходит за нынешний контур полости на {bump:.1f} мм³ (верхний задний угол со стороны −y): там нужен местный наплыв стенки")

print("\nзазоры (наименьшее расстояние, мм):")
for nm, mv in (("камера", sw_mod), ("люлька", sw_cr)):
    print(f"   {nm:8s}" + "; ".join(f"до «{k}» {mv.min_gap(p, 5.0):.2f}" for k, p in parts.items() if k not in ("канал проводов",)))

nb = shell.bounding_box()
print(f"\nголова: было x {M.EYE_XB:.1f}…{M.EYE_XP + 1.5:.1f}, низ l-11.3; стало x {nb[0]:.1f}…{nb[3]:.1f}, низ l{nb[2] - l:+.1f}, ширина {nb[4] - nb[1]:.1f} (без изменений)")
print(f"люлька ≈ {cradle().volume() * M.PLA:.2f} г пластика")

# ---------- опущенный подбородок против кожухов при наклоне глаза вбок ----------
print("\nподбородок против кожухов глаза (наклон вбок 0…−30°), мм³:")
fx = M.fixed_parts(); ex, ey, ez = G["eye"]["L"]
solid_head = M.Manifold.batch_hull([head2(1.2, T.XB2, M.EYE_XP), head2(0, T.XB2 + 1.4, M.EYE_XP + 1.5)])
for lift in (0.0, 2.0, 4.0, 6.0):
    row = []
    for qs in (0, -10, -20, -30):
        hd = solid_head.translate([0, 0, lift]).rotate([qs, 0, 0]).translate([ex, ey, ez])
        row.append(f"{qs}°: нос {(hd ^ fx['eye_nose_L']).volume():.1f}, кожух {(hd ^ fx['eye_cowl_L']).volume():.1f}, крышка {(hd ^ fx['lid']).volume():.1f}")
    print(f"   шейка длиннее на {lift:.0f} мм — " + "; ".join(row))
old = M.eye_stalk(1)
print("   для сравнения, нынешняя голова: " + "; ".join(f"{qs}°: нос {(old.rotate([qs, 0, 0]).translate([ex, ey, ez]) ^ fx['eye_nose_L']).volume():.1f}" for qs in (0, -30)))

print("\nшлейф (кривая-набросок от разъёма до закрепления в шейке):")
for t in (T.P0, 0.0, T.P1):
    pts, ln, rmin = T.ribbon(t)
    print(f"   наклон {t:+5.1f}°: разъём в x {pts[0][0]:+.1f}, z l{pts[0][1] - l:+.1f}; длина свободного участка {ln:.1f} мм, наименьший радиус изгиба {rmin:.1f} мм, самая передняя точка x {max(p[0] for p in pts):.1f}")
