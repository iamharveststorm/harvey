"""Вариант Г: глаз кивает вверх-вниз. Нынешний привод глаза повёрнут валом поперёк (ось y), корпус наружу, качалка к середине.
Только чтение копии CAD в src/. Проверяется: привод и грубый кожух против корпуса, клешней и передней ноги; голова на ходе кивка против
привода, корпуса и клешней; обзор камеры (плата как сейчас, лёжа, −15° в голове) и с платой на 90°.
    uv run --offline --no-project --python 3.12 --with manifold3d==4.0.0 --with trimesh==5.2.6 --with numpy python nod_study.py > nod_study.log
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "src", "модели", "мини")]
import harvey_mini_parts as M
boxr, cyl, G, U, inter = M.boxr, M.cyl, M.G, M.U, M.inter
l = G["stalk"]; EX, EY, EZ = G["eye"]["L"]
HALF, HT = M.HALF, M.HT

# ---------- новая посадка привода (система глаза: начало на оси кивка под серединой головы) ----------
COLS = [(1, 0, 0), (0, 0, 1), (0, -1, 0)]            # вал привода → −y (к середине робота), длинная сторона корпуса назад
Y_DISK = 44.0 - 2 * HALF - HT - 4.0 - EY             # наружный торец привода вровень с бортом корпуса (y = 44)
T0 = (0.0, Y_DISK + HALF + HT + 4.0, 0.0)
servo = M.servo_at(COLS, T0)
sb = servo.translate([EX, EY, EZ]).bounding_box()
print(f"привод кивка (левый), система корпуса: x {sb[0]:.1f}…{sb[3]:.1f}, y {sb[1]:.1f}…{sb[4]:.1f}, z {sb[2]:.1f}…{sb[5]:.1f}; борт корпуса y = {G['body'][4]}, крышка z = {G['body'][5]}")
print(f"диск на качалке: y {EY + Y_DISK:.1f}…{EY + Y_DISK + 4:.1f} (правый — зеркально; между дисками {2 * (EY + Y_DISK):.1f} мм)")
cowl = boxr(sb[0] - 1.6, sb[3] + 1.6, sb[1] - 1.6, sb[4] + 1.6, G["body"][5], sb[5] + 1.6)      # грубый кожух: зазор 0,4 + стенка 1,2


def eye(phi):
    """Глаз при кивке phi (+ вверх): голова, лицо, экран, камера из CAD + новая шейка и диск."""
    old = M.eye_stalk(1)
    head = old ^ boxr(-60, 60, -60, 60, l - 12.5, 200)
    neck = boxr(-4, 4, Y_DISK, Y_DISK + 4, 0, l - 6) + cyl(4, 7.0, 0, Y_DISK + 2, 0, "y")
    parts = U([head, neck, M.eye_face(True), M.display(1), M.eye_camera()])
    return parts.rotate([0, -phi, 0])


fx = M.fixed_parts()
skip = ("eye_servo", "eye_cowl", "eye_nose")
print("\n1. Привод кивка против неподвижных деталей (старые приводы глаз, кожухи и носы убраны), мм³:")
sL = servo.translate([EX, EY, EZ])
for k, m in fx.items():
    v = inter(sL, m); v2 = inter(cowl, m)
    if k.startswith(skip):
        if v > 0.5 or v2 > 0.5: print(f"   (старая деталь {k}: привод {v:.0f}, кожух {v2:.0f} — её всё равно переделывать)")
        continue
    if v > 0.5 or v2 > 0.5: print(f"   {k:28s} привод {v:8.1f}   грубый кожух {v2:8.1f}")
body = U([m for k, m in fx.items() if not k.startswith(skip)])
print("   (пересечение с lid — это гнездо в крышке; остальное — конфликт)")
for k in fx:
    if k.startswith("edge_"):
        b = fx[k].bounding_box(); print(f"   датчик {k}: x {b[0]:.1f}…{b[3]:.1f}, y {b[1]:.1f}…{b[4]:.1f}, z {b[2]:.1f}…{b[5]:.1f}")

print("\n2. Привод с кожухом против передней ноги LF и клешни L:")
worst = 0.0
for qf, qk in M.LEG_POSES:
    for qc in M.LEG_QC:
        v = inter(cowl, U(M._flat(M.leg_assembly("LF", qc, qf, qk))))
        if v > 0.5: print(f"   нога LF {qc, qf, qk}: {v:.1f} мм³"); worst = max(worst, v)
print(f"   нога LF: наибольшее пересечение {worst:.1f} мм³ по {len(M.LEG_POSES) * len(M.LEG_QC)} позам")
QY = [-10, 0, 8, 15, 20]; QP = [-20, -10, 0, 10, 20, 30, 45, 60, 75, 90]; QE = [-130, -120, -100, -80, -60, -40, -20, 0, 20, 40, 60]
poses = [(a, b, c) for a in QY for b in QP for c in QE if M.claw_ok(a, b, c)]
claws = {p: U(M._flat(M.claw_assembly("L", *p, 10.0))) for p in poses}
bad = [(p, round(inter(cowl, m), 1)) for p, m in claws.items()]; bad = [x for x in bad if x[1] > 0.5]
print(f"   клешня L: {len(bad)} из {len(poses)} разрешённых поз задевают грубый кожух привода" + (f"; примеры {bad[:6]}" if bad else ""))
old_eye = U(M._flat(M.eye_assembly("L", 0)))
base = sum(1 for m in claws.values() if inter(old_eye, m) > 0.5)
print(f"   для сравнения: нынешний глаз (прямо) задевают {base} поз")

print("\n3. Голова на ходе кивка (левый глаз):")
tuck = U(M._flat(M.claw_assembly("L", *M.CLAW_TUCK)))
for phi in (-20, -10, 0, 15, 30, 45, 55, 65):
    e = eye(phi); eb = e.translate([EX, EY, EZ])
    hit = [p for p, m in claws.items() if inter(eb, m) > 0.5]
    b = eb.bounding_box()
    print(f"   кивок {phi:+3d}°: с приводом {inter(e, servo):6.1f}, с корпусом {inter(eb, body):6.1f}, с кожухом {inter(eb, cowl):6.1f}, с клешнёй в позе ходьбы {inter(eb, tuck):5.1f} мм³; "
          f"клешня задевает в {len(hit)} позах из {len(poses)}; голова x {b[0]:.0f}…{b[3]:.0f}, верх z {b[5]:.0f}")

# ---------- обзор ----------
print("\n4. Обзор (расчёт по углам; лицо ±90 мм, запас 3° от края кадра; высоты — над столешницей)")
H_PIV = 94.0 - (l + 7.0 * math.sin(math.radians(-15)))     # ось глаза над столом: объектив сейчас на 94 мм


def view(phi, p, half):
    a = math.radians(phi); lx, lz = M.CAM_X + 7 * math.cos(math.radians(p)), l + 7 * math.sin(math.radians(p))
    x = lx * math.cos(a) - lz * math.sin(a); z = lx * math.sin(a) + lz * math.cos(a)
    h = H_PIV + z; xl = EX + x; top, bot = p + phi + half, p + phi - half
    def near(c):                                  # с какой дистанции лицо целиком
        t = top - 3
        return float("nan") if t <= 0 else (max(0.0, (c + 90 - h) / math.tan(math.radians(t))) if t < 90 else 0.0)
    x_min = xl + h / math.tan(math.radians(-bot)) if bot < 0 else 1e9      # ближняя к роботу видимая точка стола
    zone = min(1.0, max(0.0, (201 - max(142, x_min)) / 59))
    return h, top, bot, near, zone


for name, p, half, phis in (("плата как сейчас (лёжа, −15° в голове), кадр по высоте 67°", -15, 33.5, (0, 15, 30, 40, 50, 60)),
                            ("плата прямо в голове (лёжа, 0°)", 0, 33.5, (-15, 0, 15, 30, 45)),
                            ("плата на 90° (стоя, +5°), кадр по высоте 102°", 5, 51, (-10, 0, 10, 20, 25))):
    print(f"   {name}:")
    for phi in phis:
        h, top, bot, near, zone = view(phi, p, half)
        print(f"      кивок {phi:+3d}°: объектив {h:5.1f} мм, кадр {bot:+6.1f}…{top:+5.1f}°; сидящий (400–500) от {near(400) / 1000:.2f}–{near(500) / 1000:.2f} м; "
              f"стоящий (600–930) от {near(600) / 1000:.2f}–{near(930) / 1000:.2f} м; зона захвата у стола видна на {zone * 100:.0f} %")

# ---------- шлейф ----------
print("\n5. Шлейф при кивке (плата как сейчас, разъём вниз; шлейф идёт перед приводом в крышку):")
A = (9.0, -6.0); K = (6.7, 7.0)                    # вход в крышку и передний верхний угол привода (с зазором 1 мм), от оси кивка
for phi in (-20, 0, 20, 40, 55):
    a = math.radians(phi); cx, cz = 3.0, l - 9.5
    x = cx * math.cos(a) - cz * math.sin(a); z = cx * math.sin(a) + cz * math.cos(a)
    direct = math.hypot(x - A[0], z - A[1]); zk = z + (A[1] - z) * (K[0] - x) / (A[0] - x) if abs(A[0] - x) > 1e-6 else 99
    wrap = direct if (x >= K[0] or zk >= K[1]) else math.hypot(x - K[0], z - K[1]) + math.hypot(K[0] - A[0], K[1] - A[1])
    print(f"   кивок {phi:+3d}°: разъём камеры в ({x:+5.1f}; {z:+5.1f}) от оси, путь до крышки {wrap:4.1f} мм" + ("" if wrap == direct else " (огибает угол привода)"))
