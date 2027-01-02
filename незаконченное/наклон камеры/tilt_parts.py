"""Вариант Д, предварительные детали: глаз с качающейся платой камеры. Основной CAD не меняется — всё строится здесь поверх копии в src/.
Детали: eye_stalk_tilt (диск, шейка +6 мм, голова), eye_face_tilt (лицо с окном), cam_cradle (люлька), horn_arm (рычаг на вал привода);
серьга — проволока Ø0,9 (скрепка). Привод 1,7 г — по размерам продавца (13,5 × 6,2 × 20,1), положение вала принято.
    uv run --offline --no-project --python 3.12 --with manifold3d==4.0.0 --with trimesh==5.2.6 --with numpy python tilt_parts.py > tilt_parts.log
"""
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "src", "модели", "мини"), HERE]
import harvey_mini_parts as M
import tilt_geom as T
boxr, cyl, G, U, hull, HP, S_ = M.boxr, M.cyl, M.G, M.U, M.hull, M.HP, M.S
Manifold = M.Manifold

# --- неподвижные детали и нынешний глаз — до удлинения шейки (кожухи остаются как есть) ---
fx = M.fixed_parts()
ex, ey, ez = G["eye"]["L"]
old_eye = U(M._flat(M.eye_assembly("L", 0)))
QY = [-10, 0, 8, 15, 20]; QP = [-20, -10, 0, 10, 20, 30, 45, 60, 75, 90]; QE = [-130, -120, -100, -80, -60, -40, -20, 0, 20, 40, 60]
poses = [(a, b, c) for a in QY for b in QP for c in QE if M.claw_ok(a, b, c)]
claws = {p: U(M._flat(M.claw_assembly("L", *p, 10.0))) for p in poses}
tuck = U(M._flat(M.claw_assembly("L", *M.CLAW_TUCK)))

LIFT = float(os.environ.get("TILT_LIFT", "8.0")); FL0 = float(os.environ.get("TILT_FL0", "15.0")); FL1 = FL0 + 3.5      # удлинение шейки; карман под петлю шлейфа: откуда и докуда расширяется
G["stalk"] = T.L0 + LIFT; l = G["stalk"]; DZ = l - T.L0
T.SERVO["z0"] += 1.0                # привод на 1 мм выше: зазор до верхнего края люльки
lk = T.linkage(); assert lk, "передача не найдена"
ax, az = T.AX[0], T.AX[1] + DZ
SV = T.SERVO; sx0, sx1 = SV["x0"], SV["x0"] + SV["dx"]; sz0, sz1 = SV["z0"] + DZ, SV["z0"] + SV["dz"] + DZ
sy0, sy1 = -SV["dy"] / 2 - SV["horn"] / 2, SV["dy"] / 2 - SV["horn"] / 2            # корпус привода по y; качалка — дальше к +y
hax = (lk["hax"][0], lk["hax"][1] + DZ)
AT = 1.2                           # толщина рычага и выступа люльки
Y_ARM = T.Y_ROD + 0.2              # плоскость рычага и выступа люльки: 0,65 мм от корпуса привода
Y_WIRE = Y_ARM + AT / 2 + 0.55     # серьга идёт рядом, ближе к стенке
W = 0.4                            # голова шире на 0,4 мм с каждой стороны: зазор подвижных частей
XB2, XP, XD = T.XB2 - 0.4, M.EYE_XP + 0.3, M.EYE_XD + 0.3      # задняя стенка на 0,4 мм назад, экран и лицо на 0,3 мм вперёд
ZS = sz1 + 1.35                    # винт прижимной планки привода: над приводом, по оси головы
FS_Y, FS_Z = 10.8 + W, l - 7.9 - T.DROP     # два винта лица: в нижних углах; верх лица заходит под зуб на кромке головы
HEAD_R = S_["m2_head"] / 2


def head2(d, x0, x1):
    c = lambda r, y, z: cyl(x1 - x0, r, (x0 + x1) / 2, y, z, "x")
    return hull(c(14.2 + W - d, 0, l + M.EYE_DZ), c(3.4 - d, 10.8 + W, l - 7.9 - T.DROP), c(3.4 - d, -10.8 - W, l - 7.9 - T.DROP))


servo = boxr(sx0, sx1, sy0, sy1, sz0, sz1)
servo_hub = cyl(1.9, 2.0, hax[0], sy1 + 0.95, hax[1], "y")
cavity = head2(1.5, XB2 + 1.2, 40)


def ribbon_bore():
    zf = l - 7.9 - T.DROP - 3.4
    return boxr(0, 4.2, -8.6, 8.6, 0, FL0 + 0.6) + hull(boxr(0, 4.2, -8.6, 8.6, FL0, FL0 + 0.5), boxr(-0.9, 9.5, -8.6, 8.6, FL1 - 0.5, FL1)) + boxr(-0.9, 9.5, -8.6, 8.6, FL1 - 0.1, zf + 2.2)


SWEEP_POCKET = (cyl(1.2, 9.9, hax[0], 11.8, hax[1], "y") ^ boxr(hax[0] - 1.0, hax[0] + 10.0, 0, 99, hax[1] - 10.0, hax[1] + 1.0)) + (cyl(1.8, 10.9, hax[0], 9.9, hax[1], "y") ^ boxr(hax[0] - 1.0, hax[0] + 11.0, 0, 99, hax[1] - 10.5, hax[1] + 3.0))      # карман в стенке под ход серьги


def eye_stalk_tilt():
    """Стебелёк с новой головой. Печать — задней стенкой на стол, с поддержкой (как нынешний)."""
    _, cols = M.eye_servo_body(1); t0 = (-M.HALF - M.HT - 4.0, 0, 0)
    outer = Manifold.batch_hull([head2(1.2, XB2, XP), head2(0, XB2 + 1.4, XP + 1.5)])
    outer += cyl(4.6, 4.3, hax[0], 10.6, hax[1], "y")                                  # наплыв под ступицу рычага
    outer += cyl(2.4, 10.6, hax[0], 12.0, hax[1], "y") ^ boxr(hax[0] - 1.5, hax[0] + 10.0, 0, 99, hax[1] - 10.5, hax[1] + 4.2)      # наплыв над карманом серьги
    outer += boxr(XB2, sx1 + 1.5, sy0 - 1.5, sy0 + 6.0, sz0 + 5.0, sz1 + 1.5) + boxr(XB2, sx1 + 1.5, sy0 - 1.5, sy1, sz1 - 1.0, sz1 + 1.5)      # наплыв вокруг угла привода
    for sy in (1, -1):                                                           # приливы под цапфы, до лица
        outer += hull(cyl(1.0, 3.5, ax, sy * (14.7 + W), az, "y"), cyl(1.0, 2.6, XP + 0.7, sy * (14.7 + W), az, "y"))
    m = outer - cavity - head2(0.7, XP, 40)
    inner = head2(1.4, XB2 + 0.6, XP)
    seat = (head2(1.4, 7.0, XD - 0.05) - cyl(40, 9.5, 0, 0, l + M.EYE_DZ, "x")) ^ boxr(-9, 40, -40, 40, l + 15.2, 99)
    seat -= boxr(0, 40, Y_ARM - 2.0, 13, l + 10, l + 26)                          # вырез под рычаг и серьгу
    shelf = boxr(XB2 + 1.0, sx1 + 1.2, -8.0, 8.0, sz0 - 1.0, sz0) + boxr(sx1 + 0.25, sx1 + 0.9, -8.0, 8.0, sz0 - 1.0, sz0 + 1.5)      # полка и зуб привода
    ribs = U([boxr(XB2 + 1.0, sx0, y0, y1, sz0 - 1.0, sz1) for y0, y1 in ((-8.0, -5.2), (5.2, 8.0))])                                # рёбра за приводом (скотч)
    duct = boxr(-1.4, -0.9, -6.0, 6.0, l - 13.0, l + 12.0) + U([boxr(XB2 + 1.0, -0.9, sy * 5.2, sy * 6.0, l - 13.0, l + 12.0) if sy > 0 else
                                                               boxr(XB2 + 1.0, -0.9, -6.0, -5.2, l - 13.0, l + 12.0) for sy in (1, -1)])    # щиток и стенки канала проводов
    boss = boxr(XB2 + 1.0, sx1, -3.5, 3.5, sz1 + 0.25, sz1 + 6.0)                                                                  # бобышка под винт планки привода
    fb = []
    for sy in (1, -1):                                                           # бобышки под винты лица, с откосом к стенке (печать без поддержки)
        fb.append(hull(cyl(XP - 12.4, 2.4, (XP + 12.4) / 2, sy * FS_Y, FS_Z, "x"), cyl(0.1, 0.2, 10.6, sy * (FS_Y + 1.4), FS_Z - 1.4, "x")))
    m += (seat + shelf + ribs + duct + boss + U(fb)) ^ inner
    m -= cyl(7.0, 0.8, sx1 - 3.5, 0, ZS, "x")
    m -= SWEEP_POCKET
    m += boxr(XP + 1.55, XP + 2.3, -3.0, 3.0, l + M.EYE_DZ + 14.2 + W - 1.6, l + M.EYE_DZ + 14.2 + W) + boxr(XP, XP + 2.3, -3.0, 3.0, l + M.EYE_DZ + 14.2 + W - 0.7, l + M.EYE_DZ + 14.2 + W)      # зуб над верхней кромкой лица
    for sy in (1, -1):
        m -= cyl(4.0, 0.8, XP - 2.0, sy * FS_Y, FS_Z, "x")
    m -= cyl(4.0, 3.1, hax[0], 10.3, hax[1], "y")
    m -= boxr(sx0 - 0.25, sx1 + 0.25, sy0 - 0.25, sy1 + 0.25, sz0, sz1 + 0.25)                                                        # гнездо привода
    for sy in (1, -1):                                                           # гнёзда цапф с заходом спереди (запирает лицо)
        m -= hull(cyl(1.9, 1.7, ax, sy * (13.65 + W), az, "y"), cyl(1.9, 1.7, XP + 2, sy * (13.65 + W), az, "y"))
    # шейка, щиток над шлейфом, канал шлейфа с карманом под петлю, диск на качалке привода наклона вбок
    x0, x1 = M.VISOR_X; r0, r1 = M.VISOR_R
    vis = M._sector(r1, *M.VISOR_A, x0, x1) - M._sector(r0, M.VISOR_A[0] - 5, M.VISOR_A[1] + 5, x0 + 1.2, x1 + 1) - cyl(40, r0, 0, 0, 0, "x") - boxr(0, 4.2, -8.6, 8.6, 10, 20)
    zf = l - 7.9 - T.DROP - 3.4                                                  # низ головы
    neck = hull(boxr(-4, -1, -4, 4, -4, 4), boxr(-4, -1, -4, 4, zf - 2, zf + 1.5)) + hull(boxr(-4, -1, -4, 4, zf - 10, zf - 9), boxr(XB2, -1, -4, 4, zf - 0.5, zf + 1.0))
    pipe = boxr(-1.2, 5.4, -9.8, 9.8, 11.0, FL0 + 0.5) + hull(boxr(-1.2, 5.4, -9.8, 9.8, FL0, FL0 + 0.5), boxr(-1.2, 10.7, -9.8, 9.8, FL1 - 0.5, FL1)) + boxr(-1.2, 10.7, -9.8, 9.8, FL1 - 0.1, zf + 0.5)
    bore = ribbon_bore()
    horn = HP.hub_pocket() + cyl(20, HP.SCREW_R, 0, 0, 10)
    for x, y in M.HORN_XY:
        horn += cyl(20, S_["m2"] / 2, x, y, 0) + cyl(20, S_["m2_head"] / 2, x, y, 1.8 + 10)
    m += M.disk_on_horn(cols, t0, +1, r=7.0, th=3.0) + neck + vis + pipe
    m -= bore
    return m - HP.place(horn.translate([0, 0, M.HALF + M.HT]), cols, t0)


def eye_face_tilt():
    m = head2(0.8, XP, XP + 1.5) - cyl(9, G["disp_d"] / 2 - 2, XP, 0, l + M.EYE_DZ, "x")
    z_lo, z_hi = l - 8.7, l + 6.7
    m -= hull(cyl(9, 7.0, XP, 0, z_lo + 7.0, "x"), cyl(9, 7.0, XP, 0, z_hi - 7.0, "x"))
    for sy in (1, -1):                                                           # язычки запирают цапфы в пазах
        y0, y1 = sorted((sy * (12.8 + W), sy * (14.45 + W))); m += boxr(ax + 1.9, XP + 0.1, y0, y1, az - 1.5, az + 1.5)
        m -= cyl(6, 1.15, XP, sy * FS_Y, FS_Z, "x")                                # винт лица
    return m


def servo_keeper():
    """Прижимная планка привода: один саморез M2 × 5 в бобышку над приводом; низ привода держат полка и зуб."""
    return boxr(sx1 + 0.15, sx1 + 1.35, -3.5, 3.5, sz1 - 4.0, ZS + 1.9) - cyl(4, 1.15, sx1 + 0.7, 0, ZS, "x")


def screws(heads_only=False):
    m = cyl(1.3, HEAD_R, sx1 + 1.35 + 0.65, 0, ZS, "x")
    if not heads_only: m += cyl(5.0, 1.0, sx1 + 1.35 - 2.5, 0, ZS, "x")
    for sy in (1, -1):
        m += cyl(1.3, HEAD_R, XP + 1.5 + 0.65, sy * FS_Y, FS_Z, "x")
        if not heads_only: m += cyl(5.0, 1.0, XP + 1.5 - 2.5, sy * FS_Y, FS_Z, "x")
    return m


def module():
    return (boxr(-1.12, 0, -12.5, 12.5, -9.46, 14.4) + boxr(0, 4.23, -5.4, 5.4, -5.4, 5.4) + cyl(8.3, 3.5, 4.15, 0, 0, "x")
            + boxr(0, 2.0, -4.45, 4.45, 0, 12.7) + boxr(-3.87, -1.12, -9.8, 9.8, -9.46, -3.75))


CAM_HOLES = [(y, z) for y in (10.5, -10.5) for z in (12.4, -0.1)]                # отверстия платы (по CAD проекта)


def cam_cradle():
    """Люлька в системе камеры. Две половины на 4 саморезах M2 × 5 (те же, что держат плату сейчас): спереди ушки с цапфами,
    сзади рейки с бобышками под саморезы и выступ под серьгу. Здесь — одной деталью для проверки; печатать половинами."""
    front, back = [], []
    for sy in (1, -1):
        y0, y1 = sorted((sy * 10.2, sy * 12.2))
        front += [hull(boxr(0.05, 1.3, y0, y1, -2.2, 5.0), cyl(y1 - y0, 2.0, T.PIV, (y0 + y1) / 2, 0, "y")) + boxr(0.05, 1.3, y0, y1, -2.2, 13.9),
                  cyl(2.1 + W, 1.5, T.PIV, sy * (13.25 + W / 2), 0, "y")]
        front += [boxr(0.05, 1.3, min(sy * 8.6, sy * 12.2), max(sy * 8.6, sy * 12.2), z - 2.0, min(z + 2.0, 13.9)) for z in (12.3, -0.1)]
        back += [boxr(-2.2, -1.17, min(sy * 8.7, sy * 12.2), max(sy * 8.7, sy * 12.2), -2.2, 13.9)]
    back += [cyl(3.0, 2.0, -2.67, y, z, "x") for y, z in CAM_HOLES]
    qx, qz = lk["qm"]
    back.append(hull(boxr(-2.2, -1.17, Y_ARM - AT / 2, Y_ARM + AT / 2, 11.0, 13.9), cyl(AT, 1.2, qx, Y_ARM, qz, "y")))
    f, b = U(front), U(back)
    for y, z in CAM_HOLES:
        f -= cyl(3, 1.15, 0.7, y, z, "x"); b -= cyl(6, 0.8, -2.5, y, z, "x")
    b -= cyl(4, 0.5, qx, Y_ARM, qz, "y")
    return f, b


def horn_arm(t):
    """Рычаг на валу привода при наклоне камеры t (система глаза)."""
    h, q = T.horn_tip(lk, t); h = (h[0], h[1] + DZ)
    arm = hull(cyl(AT, 2.2, hax[0], Y_ARM, hax[1], "y"), cyl(AT, 1.4, h[0], Y_ARM, h[1], "y")) - cyl(4, 0.5, h[0], Y_ARM, h[1], "y")
    return arm, h, (q[0], q[1] + DZ)


def wire(h, q):
    return M.rod((h[0], Y_WIRE, h[1]), (q[0], Y_WIRE, q[1]), 0.45) + M.rod((h[0], Y_ARM - AT / 2, h[1]), (h[0], Y_WIRE, h[1]), 0.45) + M.rod((q[0], Y_ARM - AT / 2, q[1]), (q[0], Y_WIRE, q[1]), 0.45)


def to_eye(m, t):
    return m.translate([-T.PIV, 0, 0]).rotate([0, -t, 0]).translate([ax, 0, az])


stalk = eye_stalk_tilt(); face = eye_face_tilt(); display = cyl(G["disp_t"], G["disp_d"] / 2, XD + G["disp_t"] / 2, 0, l + M.EYE_DZ, "x"); cr_f, cr_b = cam_cradle(); cradle = cr_f + cr_b
print(f"шейка длиннее на {LIFT:.0f} мм (ось объектива в {l:.0f} мм над осью наклона вбок); ось качания: x {ax:.2f}, z {az:.2f}; ход {T.P0:+.1f}…{T.P1:+.1f}°")
print(f"привод: x {sx0:.1f}…{sx1:.1f}, y {sy0:.2f}…{sy1:.2f}, z {sz0:.1f}…{sz1:.1f}; вал {lk['end']}: x {hax[0]:.1f}, z {hax[1]:.1f}")
print(f"передача: рычаг {lk['r']:.0f} мм ({lk['a0']:+.0f}…{lk['a1']:+.0f}°, размах {lk['span']:.0f}°), серьга {lk['L']:.1f} мм между осями, палец в {lk['arm']:.1f} мм от оси качания, худший угол передачи {lk['worst']:.0f}°")

ts = [T.P0 + (T.P1 - T.P0) * i / 15 for i in range(16)]
mods = [to_eye(module(), t) for t in ts]; crs = [to_eye(cradle, t) for t in ts]
arms, wires = [], []
for t in ts:
    a, h, q = horn_arm(t); arms.append(a); wires.append(wire(h, q))
keeper = servo_keeper(); hw = screws()
static = {"стебелёк с головой": stalk, "лицо": face, "экран": display, "привод": servo + servo_hub, "планка и винты": keeper + hw}
print("\n1. Пересечения на всём ходе камеры, мм³ (норма — 0):")
for nm, mv in (("камера", mods), ("люлька", crs), ("рычаг", arms), ("серьга", wires)):
    row = []
    for k, p in static.items():
        v = max((m ^ p).volume() for m in mv)
        if nm == "рычаг" and k == "привод": v = max((m ^ servo).volume() for m in mv)          # ступица рычага сидит на валу
        row.append(f"{k} {v:.2f}")
    print(f"   {nm:8s}" + "; ".join(row))
print(f"   рычаг–камера {max((a ^ m).volume() for a, m in zip(arms, mods)):.2f}; рычаг–люлька {max((a ^ c).volume() for a, c in zip(arms, crs)):.2f}; "
      f"серьга–камера {max((w ^ m).volume() for w, m in zip(wires, mods)):.2f}; серьга–люлька (кроме пальца) {max(((w ^ c) - cyl(6, 1.0, *[T.horn_tip(lk, t)[1][0]], Y_ARM, T.horn_tip(lk, t)[1][1] + DZ, 'y')).volume() for w, c, t in zip(wires, crs, ts)):.2f}; "
      f"серьга–рычаг (кроме пальца) {max(((w ^ a) - cyl(6, 1.0, horn_arm(t)[1][0], Y_ARM, horn_arm(t)[1][1], 'y')).volume() for w, a, t in zip(wires, arms, ts)):.2f}")
print(f"   неподвижные: привод–стебелёк {(servo ^ stalk).volume():.2f}; ступица–стебелёк {(servo_hub ^ stalk).volume():.2f}; экран–стебелёк {(display ^ stalk).volume():.2f}; лицо–стебелёк {(face ^ stalk).volume():.2f}; лицо–экран {(face ^ display).volume():.2f}")
sw_mod, sw_cr = U(mods), U(crs)
print(f"   крепёж: планка–привод {(keeper ^ servo).volume():.2f}; планка–стебелёк {(keeper ^ stalk).volume():.2f}; планка–экран {(keeper ^ display).volume():.2f}; винты–экран {(hw ^ display).volume():.2f}; головки винтов–стебелёк {(screws(True) ^ stalk).volume():.2f}; головки–лицо {(screws(True) ^ face).volume():.2f}; стержни винтов лица мимо камеры: {min(m_.min_gap(hw, 5.0) for m_ in (sw_mod, sw_cr)):.2f} мм")
cr_ns = U([to_eye(cradle ^ boxr(-99, 99, -12.25, 12.25, -99, 99), t) for t in ts])
REG = {"низ": boxr(-99, 99, -99, 99, -99, l - 9), "зад": boxr(-99, -0.5, -99, 99, l - 9, 999), "бока": boxr(-0.5, 99, -99, 99, l - 9, l + 12) - boxr(-99, 99, -11.5, 11.5, -99, 999), "верх": boxr(-0.5, 99, -99, 99, l + 12, 999), "середина": boxr(-0.5, 99, -11.5, 11.5, l - 9, l + 12)}
REG2 = {"полка и зуб": boxr(-99, 99, -8.1, 8.1, sz0 - 1.1, sz0 + 1.6), "гнездо экрана": boxr(6.9, 99, -99, 99, l + 15.1, 999)}
print("   люлька без цапф: " + "; ".join(f"{k} {cr_ns.min_gap(stalk ^ b_, 5.0):.2f}" for k, b_ in REG2.items()))
for nm, sw in (("камера", sw_mod), ("люлька без цапф", cr_ns), ("рычаг", U(arms)), ("серьга", U(wires))):
    print(f"   зазор до стебелька по зонам, {nm}: " + "; ".join(f"{k} {sw.min_gap(stalk ^ b_, 5.0):.2f}" for k, b_ in REG.items()) + f"; до планки и винтов {sw.min_gap(keeper + hw, 5.0):.2f}")
print("   зазоры, мм: " + "; ".join(f"{a}–{b} {x.min_gap(y, 5.0):.2f}" for a, x, b, y in (("камера", sw_mod, "стебелёк", stalk), ("люлька", sw_cr, "стебелёк", stalk), ("камера", sw_mod, "экран", display),
                                                                                     ("люлька", sw_cr, "экран", display), ("люлька", sw_cr, "привод", servo), ("камера", sw_mod, "привод", servo), ("люлька", sw_cr, "лицо", face))))

print("\n2. Глаз в сборе против корпуса при наклоне вбок (камера вверху и внизу), мм³:")
body_wo = U([m for k, m in fx.items() if k != "eye_servo_L"])
for tcam in (T.P0, T.P1):
    i = 0 if tcam == T.P0 else -1
    asm = U([stalk, face, display, servo, servo_hub, mods[i], crs[i], arms[i], wires[i], keeper, hw])
    for qs in (0, -10, -20, -30):
        e = asm.rotate([qs, 0, 0]).translate([ex, ey, ez])
        print(f"   камера {tcam:+5.1f}°, наклон вбок {qs:+3d}°: нос кожуха {(e ^ fx['eye_nose_L']).volume():6.2f}; кожух {(e ^ fx['eye_cowl_L']).volume():6.2f}; крышка {(e ^ fx['lid']).volume():6.2f}; "
              f"весь корпус {M.inter(e, body_wo):6.2f}; клешня в позе ходьбы {M.inter(e, tuck):5.2f}")
asm0 = U([stalk, face, display, servo, servo_hub, mods[0], crs[0], hw])
e0 = asm0.translate([ex, ey, ez]); eR = asm0.mirror([0, 1, 0]).translate([ex, -ey, ez])
hit_new = [p for p, m in claws.items() if M.inter(e0, m) > 0.5]; hit_old = [p for p, m in claws.items() if M.inter(old_eye.translate([0, 0, 0]), m) > 0.5]
print(f"   клешня L задевает новый глаз в {len(hit_new)} позах из {len(poses)} разрешённых (нынешний — в {len(hit_old)})" + (f": {hit_new[:8]}" if hit_new else ""))
print(f"   левый глаз против правого (оба прямо): {(e0 ^ eR).volume():.2f} мм³, зазор {e0.min_gap(eR, 20.0):.2f} мм")
room = cavity + ribbon_bore()
for t in (T.P0, 0.0, T.P1):
    pts = T.ribbon(t); pts = pts[0] if isinstance(pts, tuple) else pts
    out_ = sum(1 for x, z in pts if (room ^ boxr(x - 0.05, x + 0.05, -1, 1, z + DZ - 0.05, z + DZ + 0.05)).volume() < 1e-4)
    print(f"   шлейф (эскиз) при {t:+5.1f}°: точек вне канала и полости {out_} из {len(pts)}")
b = e0.bounding_box(); ob = old_eye.bounding_box()
print(f"   верх глаза над осями бёдер: было {ob[5]:.1f}, стало {b[5]:.1f} мм; объектив над столом ≈ {94.0 + LIFT:.0f} мм (было 94); удлинение шейки {LIFT:.0f} мм, карман шлейфа с z {FL0:.1f}")

print("\n3. Детали:")
out = os.path.join(HERE, "stl_tilt_preview"); os.makedirs(out, exist_ok=True)
a0, _, _ = horn_arm(T.P0)
for nm, m, dens in (("eye_stalk_tilt_L", stalk, M.PLA * M.INFILL), ("eye_face_tilt_cam", face, M.PLA), ("cam_cradle_front", cr_f, M.PLA), ("cam_cradle_back", cr_b, M.PLA), ("horn_arm", a0, M.PLA), ("servo_keeper", keeper, M.PLA)):
    bb = m.bounding_box(); tm = HP.to_trimesh(m); tm.export(os.path.join(out, nm + ".stl"))
    print(f"   {nm:20s} {bb[3] - bb[0]:5.1f} × {bb[4] - bb[1]:5.1f} × {bb[5] - bb[2]:5.1f} мм, ≈ {m.volume() * dens:4.1f} г, тел: {len(m.decompose())}, водонепроницаем: {tm.is_watertight}")
HP.to_trimesh(stalk.mirror([0, 1, 0])).export(os.path.join(out, "eye_stalk_tilt_R.stl"))
mass = (stalk.volume() * M.PLA * M.INFILL + (face.volume() + cradle.volume() + a0.volume()) * M.PLA) + 5.0 + 4.0 + 1.7
print(f"   глаз в сборе ≈ {mass:.1f} г (экран 5, камера 4, привод 1,7 г); было ≈ {(M.eye_stalk(1).volume() * M.PLA * M.INFILL + M.eye_face(True).volume() * M.PLA) + 9.0:.1f} г — внимание: нынешний считан уже с длинной шейкой")

# --- сцены для картинки: стенка со стороны +y снята ---
rd = os.path.join(HERE, "_render"); os.makedirs(rd, exist_ok=True)
cutbox = boxr(-99, 99, -99, 11.9, -99, 999)
scene = {}
for tag, i in (("low", 0), ("high", -1)):
    scene[tag] = {"стебелёк": stalk ^ cutbox, "лицо": face ^ cutbox, "экран": display, "привод": servo + servo_hub, "крепёж": keeper + hw, "плата": mods[i], "люлька": crs[i], "рычаг": arms[i], "серьга": wires[i]}
    for k, m in scene[tag].items():
        HP.to_trimesh(m).export(os.path.join(rd, f"{tag}__{k}.stl"))
ex_ = {"стебелёк": (stalk, 0), "привод": (servo + servo_hub, 0), "рычаг": (arms[0], 0), "серьга": (wires[0], 0), "крепёж": (keeper + (hw ^ boxr(-99, XD, -99, 99, -99, 999)), 6), "крепёж2": ((hw ^ boxr(XD, 99, -99, 99, -99, 999)), 54), "люлька_зад": (to_eye(cr_b, T.P0), 14), "плата": (mods[0], 22),
       "люлька_перед": (to_eye(cr_f, T.P0), 32), "экран": (display, 30), "лицо": (face, 46)}
for k, (m, dx) in ex_.items():
    HP.to_trimesh(m.translate([dx, 0, 0])).export(os.path.join(rd, f"explode__{k}.stl"))
json.dump({"l": l, "ax": ax, "az": az, "lk": lk, "hax": hax}, open(os.path.join(rd, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(f"\nSTL: {out}")
