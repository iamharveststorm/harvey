"""Харви «Компакт мини»: все детали для 3D-печати, приводы и электроника габаритами, сборка в любой позе.

Все 28 приводов — STS3032 (размеры и крепления — из модели стенда кисти, модели/стенд кисти/harvey_hand_parts.py;
перед печатью сверить штангенциркулем значения с пометкой «ИЗМЕРИТЬ» там и здесь).
    6 ног × 3 сустава: поворот (привод стоит в корпусе), бедро, колено;
    2 клешни × 4 сустава: поворот плеча (в корпусе), подъём, локоть, захват (губки смыкаются вбок);
    2 глаза: привод крена в корпусе, стебелёк с круглым дисплеем ~0,71″.
Система корпуса — как в симуляции (код/симуляция/мини/harvey_mini.py): начало — на уровне осей бедра в центре,
x — вперёд, y — влево, z — вверх; мм, углы суставов — как в симуляции (градусы).
    python harvey_mini_parts.py           # STL в stl/, масса, проверка столкновений во всех рабочих позах
    python harvey_mini_parts.py --fast    # только стойка и ходьба (быстро)

Звенья (каждое — в своей системе, как тела в симуляции):
  нога  — coxa: ось поворота, x наружу; femur: ось бедра, x к колену; tibia: ось колена, x к стопе.
          Ось бедра и колена — вдоль y звена, «+» — вверх (ось вращения −y).
  клешня — up: ось подъёма (совпадает с осью поворота плеча), x вдоль плеча; fore: ось локтя; hand: конец
          предплечья; jaw: подвижная губка (ось вдоль z кисти).
  глаз  — ось крена вдоль x, стебелёк вверх."""
import os, sys, math, json, itertools, importlib.util, functools, time
import numpy as np
from manifold3d import Manifold
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("hp", os.path.join(HERE, "..", "стенд кисти", "harvey_hand_parts.py"))
HP = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(HP)
S = HP.P                                   # размеры STS3032
box, boxr, cyl, place = HP.box, HP.boxr, HP.cyl, HP.place
SB, SD, ST = S["body_L"], S["body_D"], S["body_T"]       # 23 × 27,5 × 12
X0, X1 = HP.X0, HP.X1                                    # корпус по x в системе привода: −17,3 … 5,7
HT = S["horn_top"]                                       # 3,2 — наружная грань диска качалки над торцом
HD = HT + 4.0                                            # диск на качалке: от торца привода до верха диска
HALF = SD / 2                                            # привод по оси вала симметрично: торцы в ±13,75

# ---------------- геометрия (мм) — общая с симуляцией ----------------
G = dict(
    cox=27.0, fem=30.0, tib=48.0, foot_r=5.0,
    a1=40.0, fore=30.0, tipx=24.0,
    mounts={"RF": (36.0, -40.0, -52.0), "RM": (0.0, -44.0, -90.0), "RB": (-42.0, -38.0, -135.0),
            "LF": (36.0, 40.0, 52.0), "LM": (0.0, 44.0, 90.0), "LB": (-42.0, 38.0, 135.0)},
    arm_s={"L": (57.0, 32.0, 39.5), "R": (57.0, -32.0, 39.5)},   # ось подъёма над крышкой
    eye={"L": (12.0, 30.0, 31.0), "R": (12.0, -30.0, 31.0)},     # приводы глаз лежат на крышке
    body=(-50.0, 64.0, -44.0, 44.0, -15.0, 24.0),         # корпус: x, y, z (от осей бедра); крышка 20…24
    disp_d=24.0, disp_t=4.5, stalk=26.0,                  # дисплей 0,71″ круглый: модуль Ø24 × 4,5 мм   ИЗМЕРИТЬ
    wall=2.0, plate=3.0,
)
PLA = 1.24e-3        # г/мм³
INFILL = 0.45        # доля сплошного материала при печати (стенки 3 периметра + 25 % заполнения ≈ 0,45 для тонких деталей)
TPU = 1.21e-3


# ---------------- приводы ----------------
@functools.lru_cache(None)
def servo_sym():
    """STS3032 в системе привода, сдвинутой так, что торцы в z = ±13,75 (вал — z, рабочая качалка на +z).
    Обе качалки: рабочая на +z, вторая (опора) на −z."""
    return HP.servo_body().translate([0, 0, HALF])


def servo_at(cols, t):
    return place(servo_sym(), cols, t)


# привод с валом вдоль +y звена, корпус к −x (назад к предыдущему суставу), толщина по z
COLS_YB = [(1, 0, 0), (0, 0, -1), (0, 1, 0)]          # x_s → +x, y_s → −z, z_s → +y : корпус x ∈ [−17,3; 5,7]
COLS_YF = [(-1, 0, 0), (0, 0, 1), (0, 1, 0)]          # корпус к +x: x ∈ [−5,7; 17,3]
COLS_ZD = [(1, 0, 0), (0, -1, 0), (0, 0, -1)]         # вал вниз (−z), корпус x ∈ [−17,3; 5,7]
COLS_ZU = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]           # вал вверх


def plate_on_face(cols, t, side=+1, th=None, ext=(0, 0, 0, 0)):
    """Пластина на торец привода (рабочий side=+1 или опорный −1) с окном под качалку; ext — расширить
    (x−, x+, y−, y+) в системе привода."""
    th = th or G["plate"]
    m = boxr(X0 - 2.0 - ext[0], X1 + 2.3 + ext[1], -11 - ext[2], 11 + ext[3], 0, th)
    m -= cyl(th + 2, S["horn_D"] / 2 + 0.6, 0, 0, th / 2)
    for x in S["holes_x"][:2]:
        for y in (S["holes_y"], -S["holes_y"]):
            m -= cyl(th + 2, S["m2"] / 2, x, y, th / 2)
    if side > 0:
        m = m.translate([0, 0, HALF])
    else:
        m = m.mirror([0, 0, 1]).translate([0, 0, -HALF])
    return place(m, cols, t)


def disk_on_horn(cols, t, side=+1, r=8.0, th=4.0):
    """Диск на качалку (рабочую side=+1 или опорную −1) — к нему крепится следующее звено."""
    d = HP.horn_disk(th, r)
    if side > 0:
        d = d.translate([0, 0, HALF + HT])
    else:
        d = d.mirror([0, 0, 1]).translate([0, 0, -HALF - HT])
    return place(d, cols, t)


HORN_T = 4.4        # деталь на качалке: M2 × 6 входит в диск на 1,6 мм и не достаёт до корпуса 1,6 мм
HEAD_H = 2.5        # место над ступицей под головку винта качалки; высота головки НЕ ИЗМЕРЕНА
HORN_SEAT = 2.4     # пластик под утопленной головкой: M2 × 4 входит в диск на те же 1,6 мм
FIT = 0.25          # зазор посадки на сторону
PAD_D = HP.RIB_GAP - 0.05     # опорные полоски пластины до рёбер: 0,05 выбираются при затяжке
DRIVER = 40.0       # свободный путь отвёртки над головкой
HORN_XY = tuple((S["horn_pcd"] / 2 * math.cos(math.radians(90 * k)), S["horn_pcd"] / 2 * math.sin(math.radians(90 * k))) for k in range(4))
RIB_XY = tuple((x, y) for x in S["holes_x"][:2] for y in (S["holes_y"], -S["holes_y"]))


def slab(pts, z0, z1, ch=0.6):
    """Плоская деталь по скруглённому контуру: выпуклая оболочка кругов (x, y, r), фаска ch по обеим кромкам."""
    out = []
    for x, y, r in pts:
        out += [cyl(z1 - z0 - 2 * ch, r, x, y, (z0 + z1) / 2), cyl(z1 - z0, r - ch, x, y, (z0 + z1) / 2)]
    return Manifold.batch_hull(out)


def slab_y(pts, y0, y1, ch=0.6):
    """То же в плоскости xz: круги (x, z, r), толщина от y0 до y1."""
    return slab(pts, -y1, -y0, ch).rotate([90, 0, 0])


def horn_cut(cols, t, th=HORN_T):
    """Вырезы детали на рабочей качалке — вычитать последними, после всех объединений: ступица Ø7, винт качалки,
    4 × M2 на Ø10 и место под головки и отвёртку."""
    z = HALF + HT
    m = cyl(HP.HUB_H + 0.3 + 1, HP.HUB_R + 0.2, 0, 0, z + (HP.HUB_H + 0.3 - 1) / 2) + cyl(30, 3.0, 0, 0, z + 15)
    for x, y in HORN_XY:
        m += cyl(th + 2, S["m2"] / 2, x, y, z + th / 2) + cyl(DRIVER, S["m2_head"] / 2, x, y, z + th + DRIVER / 2)
    return place(m, cols, t)


def rib_strips(cols, t):
    """Две полоски пластины опорного торца до рёбер: винты M2 × 8 стягивают пластину с ребром без пустоты."""
    m = boxr(X0, X0 + 16.0, 6.0 + FIT, HP.RIB_Y, -HALF - 0.01, -HALF + PAD_D)
    return place(m + m.mirror([0, 1, 0]), cols, t)


def rear_cut(cols, t, th=None):
    """Вырезы пластины на опорном торце — вычитать последними: диск и ступица, 4 × M2, головки и отвёртка."""
    th = th or G["plate"]
    m = cyl(40, S["horn_D"] / 2 + 0.6, 0, 0, -HALF - 20 + PAD_D + 0.1)
    for x, y in RIB_XY:
        m += cyl(th + PAD_D + 2, S["m2"] / 2, x, y, -HALF + (PAD_D - th) / 2) + cyl(DRIVER, S["m2_head"] / 2, x, y, -HALF - th - DRIVER / 2)
    return place(m, cols, t)


def front_strips(cols, t):
    """То же со стороны рабочей качалки: полоски до ближних к ней рёбер."""
    m = boxr(X0, X0 + 16.0, 6.0 + FIT, HP.RIB_Y, HALF - PAD_D, HALF + 0.01)
    return place(m + m.mirror([0, 1, 0]), cols, t)


def front_cut(cols, t, seat):
    """Вырезы детали на рабочем торце: диск качалки, 4 × M2 в ближние рёбра, головки на seat мм от середины привода."""
    m = cyl(40, S["horn_D"] / 2 + 0.6, 0, 0, HALF + 20 - PAD_D - 0.1)
    for x, y in RIB_XY:
        m += cyl(20, S["m2"] / 2, x, y, HALF) + cyl(DRIVER, S["m2_head"] / 2, x, y, seat + DRIVER / 2)
    return place(m, cols, t)


def horn_sunk(cols, t):
    """Добавка к horn_cut: головки утоплены на 2 мм — винт M2 × 4, сверху полка гладкая."""
    m = Manifold()
    for x, y in HORN_XY:
        m += cyl(HORN_T - HORN_SEAT + 1, S["m2_head"] / 2, x, y, HALF + HT + HORN_SEAT + (HORN_T - HORN_SEAT + 1) / 2)
    return place(m, cols, t)


def hull(*ms):
    return Manifold.batch_hull(list(ms))


def rod(p0, p1, r):
    """Стержень от точки к точке (цилиндр с шарами на концах, через выпуклую оболочку)."""
    a = Manifold.sphere(r, 24).translate(list(p0)); b = Manifold.sphere(r, 24).translate(list(p1))
    return hull(a, b)


# ---------------- нога ----------------
# coxa: привод бедра в кронштейне, вал +y, корпус назад к оси поворота; ось бедра в (cox, 0, 0).
# Привод поворота стоит в корпусе валом вниз; кронштейн висит на его качалке под корпусом и поднимается к приводу бедра.
COXA_FACE = -HALF                 # торец привода поворота (рабочий, вал вниз) — на z = −13,75 в системе ноги


@functools.lru_cache(None)
def coxa_servo_leg():
    """Привод поворота ноги в системе ноги (стоит в корпусе): вал вниз, ось — z, корпус к оси корпуса (−x)."""
    return servo_at(COLS_ZD, (0, 0, 0))


@functools.lru_cache(None)
def coxa_bracket():
    """Кронштейн основания: диск на качалке привода поворота (снизу корпуса), полка наружу и стенка на опорном
    торце привода бедра. Печать — полкой на стол."""
    c = G["cox"]; yf = -HALF; yb = yf - G["plate"]                          # стенка — на опорном торце привода бедра
    z0 = -HALF - HT - HORN_T; z1 = z0 + HORN_T                               # полка с диском качалки: z ∈ [−21,35; −16,95]
    shelf = slab([(0, 0, 8), (c - 14.8, yb + 3, 3), (c + 2, yb + 3, 3)], z0, z1)
    wall = slab_y([(c - 14.8, 8, 3.6), (c, 0, 10.1), (c - 15.4, z0 + 3, 3), (c + 2, z0 + 3, 3)], yb, yf)
    a, b = c - 15, c + 2                                                     # валик в углу полка — стенка
    fillet = hull(boxr(a, b, yf - 0.5, yf, z1 - 0.5, z1 + 3), boxr(a, b, yf - 0.5, yf + 3, z1 - 0.5, z1))
    m = shelf + wall + fillet + rib_strips(COLS_YB, (c, 0, 0))
    return m - horn_cut(COLS_ZD, (0, 0, 0)) - rear_cut(COLS_YB, (c, 0, 0))


@functools.lru_cache(None)
def femur_servo_coxa():
    return servo_at(COLS_YB, (G["cox"], 0, 0))


@functools.lru_cache(None)
def link_plate(f):
    """Звено между двумя приводами на расстоянии f: рычаг на качалке (+y) и пластина на опорном торце следующего привода."""
    t = HALF + HT; w = 8.0
    arm = slab_y([(0, 0, 8), (f - 12.1, 6.2, 4.5), (f - 12.1, -6.2, 4.5)], t, t + HORN_T)      # рычаг: y ∈ [16,95; 21,35]
    plate = slab_y([(f - 16, 6, 3), (f - 16, -6, 3), (f + 14.8, w, 3.6), (f + 14.8, -w, 3.6)], HALF, HALF + G["plate"])
    core = slab_y([(f - 15, 5, 3), (f - 15, -5, 3), (f - 12.1, 6, 4), (f - 12.1, -6, 4)], HALF + 0.5, t + 1, 0.1)   # рычаг и пластина — одно тело
    m = arm + plate + core + rib_strips(COLS_KNEE, (f, 0, 0))
    return m - horn_cut(COLS_YB, (0, 0, 0)) - rear_cut(COLS_KNEE, (f, 0, 0))


@functools.lru_cache(None)
def femur_link():
    """Бедро (в системе бедра: ось бедра в начале, колено в (fem, 0, 0)): диск на качалке привода бедра (+y),
    пластина к колену и пластина на опорном торце привода колена (вал колена −y, тибия — с −y).
    Печать — плашмя, диском на стол."""
    return link_plate(G["fem"])
COLS_KNEE = [(-1, 0, 0), (0, 0, -1), (0, -1, 0)]     # вал −y, корпус развёрнут на 180°: выступы не задевают основание


@functools.lru_cache(None)
def knee_servo_femur():
    return servo_at(COLS_KNEE, (G["fem"], 0, 0))


@functools.lru_cache(None)
def tibia():
    """Голень (в системе голени: ось колена в начале, стопа в (tib − r, 0, 0)): диск на рабочей качалке колена (−y),
    рычаг, уходящий от привода на 20 мм, излом к плоскости ноги, стержень до стопы. Печать — диском на стол."""
    tb, r = G["tib"], G["foot_r"]; t = HALF + HT
    arm = slab_y([(0, 0, 8), (20, 0, 4.4)], -t - HORN_T, -t)                # y ∈ [−21,35; −16,95]
    dog = hull(slab_y([(20, 0, 4.4)], -t - HORN_T, -t), cyl(4, 3.6, 31, -3.0, 0, "x"))
    shaft = hull(cyl(2, 3.6, 31, -3.0, 0, "x"), cyl(2, 3.0, tb - r - 2.5, 0, 0, "x"))
    m = arm + dog + shaft
    return m - horn_cut(COLS_KNEE, (0, 0, 0))


@functools.lru_cache(None)
def foot():
    """Стопа TPU: колпачок на конец голени."""
    tb, r = G["tib"], G["foot_r"]
    return Manifold.sphere(r, 32).translate([tb - r, 0, 0]) + cyl(5, 3.6, tb - r - 4.5, 0, 0, "x") - cyl(5, 3.1, tb - r - 5.5, 0, 0, "x")


# ---------------- клешня ----------------
# Ось поворота плеча — z (привод в корпусе, вал вверх), ось подъёма — y звена, обе через точку arm_s.
YAW_FACE_Z = -(HP.RIB_Y + 0.5 + HORN_T + HT)   # рабочий торец привода поворота под осью подъёма: −17,6 (рёбра + 0,5, полка, качалка)


COLS_YAW = [(2 ** -0.5, 2 ** -0.5, 0), (-(2 ** -0.5), 2 ** -0.5, 0), (0, 0, 1)]  # вал вверх, корпус на 225°: выступы и клешня свободны


@functools.lru_cache(None)
def yaw_servo_arm():
    """Привод поворота плеча (для левой клешни): вал вверх, корпус уходит к средней линии корпуса."""
    return servo_at(COLS_YAW, (0, 0, YAW_FACE_Z - HALF))


@functools.lru_cache(None)
@functools.lru_cache(None)
def yaw_bracket():
    """Кронштейн плеча: полка на качалке привода поворота, стенка на опорном торце привода подъёма. Полка на 0,5 мм
    ниже рёбер привода, винты качалки утоплены: сначала кронштейн на качалку, потом привод. Печать — полкой на стол."""
    yf = -HALF; yb = yf - G["plate"]; z0 = YAW_FACE_Z + HT; z1 = z0 + HORN_T
    shelf = slab([(0, 0, 8), (-14.8, yb + 3, 3), (2, yb + 3, 3)], z0, z1)
    wall = slab_y([(-14.8, 8, 3.6), (0, 0, 10.1), (-14.8, z0 + 3, 3), (2, z0 + 3, 3)], yb, yf)
    m = shelf + wall + rib_strips(COLS_YB, (0, 0, 0))
    yaw = (0, 0, YAW_FACE_Z - HALF)
    return m - horn_cut(COLS_ZU, yaw) - horn_sunk(COLS_ZU, yaw) - rear_cut(COLS_YB, (0, 0, 0))
@functools.lru_cache(None)
def lift_servo_arm():
    return servo_at(COLS_YB, (0, 0, 0))


@functools.lru_cache(None)
@functools.lru_cache(None)
def upper_arm():
    """Плечо (в системе up): как бедро, но длиной a1 — рычаг на качалке подъёма (+y), пластина на приводе локтя (вал −y)."""
    return link_plate(G["a1"])
@functools.lru_cache(None)
def elbow_servo_up():
    return servo_at(COLS_KNEE, (G["a1"], 0, 0))


# Захват: привод валом вниз (−z кисти) над губками, ось губки в (GX, GY, 0); неподвижная губка — на корпусе привода.
GX, GY = 6.0, -4.0                      # ось подвижной губки в системе кисти (для левой; правая — зеркальная)
GRIP_Z = 9.0                            # рабочий торец привода захвата над плоскостью губок


@functools.lru_cache(None)
def grip_servo_hand():
    return servo_at(COLS_ZD, (GX, GY, GRIP_Z + HALF))


@functools.lru_cache(None)
@functools.lru_cache(None)
def forearm():
    """Предплечье (в системе fore): рычаг на качалке локтя (−y) поднимается сбоку от привода захвата к пластине на его
    опорном (верхнем) торце. Печать — рычагом на стол."""
    f = G["fore"]; t = HALF + HT; cx = f + GX; top = GRIP_Z + SD                 # верх привода захвата в системе кисти
    grip = (cx, GY, GRIP_Z + HALF); zc = top + G["plate"]
    arm = slab_y([(0, 0, 8), (13, 0, 5)], -t - HORN_T, -t) + slab_y([(13, 0, 5), (22, zc - 5, 5), (27, zc - 5, 5)], -t - HORN_T, -t)
    hold = slab([(20, -t - HORN_T + 3, 3), (29, -t - HORN_T + 3, 3), (cx - 14.8, GY + 8, 3.6), (cx - 5.8, GY + 8, 3.6)], top, zc)
    rib = hull(boxr(19, 30, -t - 0.5, -t, top - 3, top + 0.5), boxr(19, 30, -t - 0.5, -t + 3, top, top + 0.5))   # валик в углу
    m = arm + hold + rib + rib_strips(COLS_ZD, grip)
    return m - horn_cut(COLS_KNEE, (0, 0, 0)) - rear_cut(COLS_ZD, grip)
@functools.lru_cache(None)
@functools.lru_cache(None)
def fixed_jaw(s=1):
    """Неподвижная губка (в системе кисти; s = +1 левая, −1 правая): пластина на рабочем торце привода захвата,
    4 × M2 × 8 снизу в рёбра, палец вперёд. Раньше губка держалась только на касании — винтов не было."""
    grip = (GX, GY, GRIP_Z + HALF); z1 = GRIP_Z; z0 = z1 - G["plate"]
    plate = slab([(GX - 14.8, GY + 8, 3.6), (GX - 14.8, GY - 8, 3.6), (GX - 5.8, GY - 8, 3.6), (GX + 4, 5.9, 1.6)], z0, z1)
    finger = slab_y([(GX + 0.5, -1, 3), (GX + 0.5, z1 - 3, 3), (GX + 4, z1 - 3, 3)], 4.5, 7.5) + slab_y([(GX + 0.5, 0, 4), (GX + 23, 0, 3)], 4.5, 7.5)
    j = plate + finger + front_strips(COLS_ZD, grip) - front_cut(COLS_ZD, grip, HALF + G["plate"]) - cyl(z1 + 3.9, 8.1, GX, GY, (z1 - 3.9) / 2)
    return j if s > 0 else j.mirror([0, 1, 0])
@functools.lru_cache(None)
@functools.lru_cache(None)
def moving_jaw(s=1):
    """Подвижная губка (в системе губки: ось — z через начало): диск на качалке захвата, губка вперёд."""
    d = HP.horn_disk(3.0, 7.5).mirror([0, 0, 1]).translate([0, 0, GRIP_Z - HT])   # z ∈ [2,8; 5,8]
    j = slab_y([(1, 0, 4), (24, 0, 3)], -4.0, -1.0)
    m = d + hull(cyl(1.0, 7.0, 0, 0, GRIP_Z - HT - 3.0), slab_y([(1, 0, 4)], -4.0, -1.0)) + j
    place_ = ((1, 0, 0), (0, -1, 0), (0, 0, -1))
    for x, y in HORN_XY:                                                          # винты качалки — снизу, сквозь губку
        m -= cyl(30, S["m2"] / 2, x, y, 0) + cyl(20, S["m2_head"] / 2, x, y, GRIP_Z - HT - 1.8 - 10)
    m -= place(HP.hub_pocket() + cyl(HP.HUB_H + HEAD_H, HP.SCREW_R, 0, 0, (HP.HUB_H + HEAD_H) / 2), list(place_), (0, 0, GRIP_Z - HT))
    return m if s > 0 else m.mirror([0, 1, 0])
def pads(s=1):
    """Накладки TPU на губки (вставляются в паз)."""
    a = boxr(GX + 8, GX + 25, 3.5, 4.5, -3.5, 3.5)
    b = boxr(8, 25, -1.5, -0.5, -3.5, 3.5).translate([GX, GY, 0])
    return (a if s > 0 else a.mirror([0, 1, 0])), (b if s > 0 else b.mirror([0, 1, 0]))


# ---------------- глаз ----------------
def eye_servo_body(s=1):
    """Привод крена глаза в системе глаза: вал +x (рабочая качалка спереди), корпус к оси корпуса (−y для левого)."""
    cols = [(0, 1, 0), (0, 0, 1), (1, 0, 0)]                 # x_s → +y: корпус к средней линии (−y), y_s → z, вал +x
    return servo_at(cols, (-HALF - HT - 4.0, 0, 0)), cols


@functools.lru_cache(None)
def eye_stalk(s=1):
    """Стебелёк: диск на качалке, стойка вверх, держатель дисплея (кольцо с пазом), дисплей смотрит вперёд."""
    _, cols = eye_servo_body(s)
    t0 = (-HALF - HT - 4.0, 0, 0)
    d = disk_on_horn(cols, t0, +1, r=7.0, th=3.0)                           # x ∈ [−4; −1]
    h = G["stalk"]; R = G["disp_d"] / 2
    post = hull(boxr(-4, -1, -4, 4, -4, 4), boxr(-4, -1, -3, 3, h - 2, h))
    ring = cyl(G["disp_t"] + 2.0, R + 1.6, -4 + (G["disp_t"] + 2.0) / 2, 0, h + R, "x") - cyl(G["disp_t"] + 0.2, R + 0.15, -4 + 1 + (G["disp_t"] + 0.2) / 2, 0, h + R, "x")
    ring -= cyl(3, R - 2.0, -4 + G["disp_t"] + 1.5, 0, h + R, "x")         # окно экрана спереди
    horn = HP.hub_pocket() + cyl(20, HP.SCREW_R, 0, 0, 10)                   # после объединения: ступица, винт качалки, 4 × M2
    for x, y in HORN_XY:
        horn += cyl(20, S["m2"] / 2, x, y, 0) + cyl(20, S["m2_head"] / 2, x, y, 1.8 + 10)
    return d + post + ring - place(horn.translate([0, 0, HALF + HT]), cols, t0)


@functools.lru_cache(None)
def display(s=1):
    h = G["stalk"]; R = G["disp_d"] / 2
    return cyl(G["disp_t"], R, -4 + 1 + G["disp_t"] / 2, 0, h + R, "x")


# ---------------- корпус ----------------
def _leg_tf(n, m):
    x, y, yaw = G["mounts"][n]
    return m.rotate([0, 0, yaw]).translate([x, y, 0])


def coxa_servos():
    return {n: _leg_tf(n, coxa_servo_leg()) for n in G["mounts"]}


def yaw_servos():
    return {"L": yaw_servo_arm().translate(list(G["arm_s"]["L"])), "R": yaw_servo_arm().mirror([0, 1, 0]).translate(list(G["arm_s"]["R"]))}


def eye_servos():
    b, _ = eye_servo_body(1)
    return {"L": b.translate(list(G["eye"]["L"])), "R": b.mirror([0, 1, 0]).translate(list(G["eye"]["R"]))}


CAMERA_BOX = boxr(52.5, 61.5, -12.4, 12.4, -3.0, 20.0) + cyl(4.5, 4.5, 63.7, 0, 8.5, "x")   # плата 25 × 24 + объектив в окне стенки


@functools.lru_cache(None)
def electronics():
    """Габариты электроники (мм, в системе корпуса): между гнёздами приводов, в три этажа."""
    e = {}
    e["батарея 2S 18650"] = cyl(65, 9.3, 0, -9.4, -3.5, "x") + cyl(65, 9.3, 0, 9.4, -3.5, "x")      # 2 банки рядом, вдоль x
    e["Pi Zero 2 W"] = boxr(-32.5, 32.5, -15, 15, 6.5, 8.0) + boxr(-26, 26, -12, -7, 8.0, 14.0)       # плата + гребёнка
    e["RP2350-Zero"] = boxr(-20, 3.5, -9, 9, 15.0, 19.0)                                              # над Pi Zero
    e["DC-DC 6 В ≥ 6 А"] = boxr(33, 50.5, -11.5, 11.5, -12.5, -3.5)        # модуль ~17 × 23 × 9 мм между гнёздами плеч
    e["DC-DC 5 В 3 А"] = boxr(34, 47, -7.5, 7.5, -2.5, 3.5)
    e["BMS 2S + заряд"] = boxr(-47.5, -34, -16, 16, -12.5, -8.0)
    e["микрофоны + усилитель"] = boxr(-47.5, -34, -16, 2, -7, -3.0)
    e["IMU + INA226"] = boxr(-47.5, -38, 4, 16, -7, -3.0)
    e["камера Module 3"] = CAMERA_BOX
    e["динамик Ø20"] = cyl(5.0, 10.0, -32, 0, 17.0)
    return e


def edge_sensors():
    """6 датчиков VL53L4CD (модуль 13 × 18 × 4) снаружи стенок у дна: 2 вперёд, 2 назад, по 1 в стороны."""
    x0, x1, y0, y1, z0, z1 = G["body"]
    zc = z0 + 6.5
    out = [boxr(x1, x1 + 4, y - 6.5, y + 6.5, zc - 6, zc + 6) for y in (9.0, -9.0)]
    out += [boxr(x0 - 4, x0, y - 6.5, y + 6.5, zc - 6, zc + 6) for y in (9.0, -9.0)]
    out += [boxr(-27, -14, y1, y1 + 4, zc - 6, zc + 6), boxr(-27, -14, y0 - 4, y0, zc - 6, zc + 6)]
    return out


# ИК-приёмники маяка TSOP38238 (документы/TSOP382 — даташит Vishay.pdf: корпус 5,0 × 6,95 × 4,8 мм, приём ±45°)
# снаружи передней стенки. Боковые — по бокам от камеры, развёрнуты наружу на ±30°: прямо по курсу маяк видят оба,
# сбоку — один. Центральный — под объективом камеры, смотрит вперёд: по нему видно, по какую сторону оси станции корпус.
IR_Y, IR_Z, IR_SPLAY, IR_HALF = 22.0, -6.0, 30.0, 45.0     # низко у дна: выше их задевает клешня, сложенная внутрь
IR_C_Z = 0.0                     # центральный: между объективом (z 4…13) и передними датчиками края (до z −3,5, y ±2,5)


def ir_receivers():
    x1 = G["body"][1]
    out = []
    for sg in (1, -1):
        m = boxr(0, 4.8, -2.5, 2.5, -3.475, 3.475).rotate([0, 0, sg * IR_SPLAY]).translate([x1 + 2.0, sg * IR_Y, IR_Z])   # 2 мм от стенки: развёрнутый корпус не врезается в неё
        out.append(m)
    out.append(boxr(x1 + 2.0, x1 + 6.8, -2.5, 2.5, IR_C_Z - 3.475, IR_C_Z + 3.475))
    return out


def ir_axis(sg):
    """(точка — середина линзы, направление приёма) приёмника слева (sg = 1), по центру (0) или справа (−1)."""
    a = math.radians(sg * IR_SPLAY)
    x1 = G["body"][1]
    z = IR_C_Z if sg == 0 else IR_Z
    return (x1 + 2.0 + 4.8 * math.cos(a), sg * IR_Y + 4.8 * math.sin(a), z), (math.cos(a), math.sin(a), 0.0)


BELLY_Y = (16.0, -16.0)          # середины контактных пластин на дне
LID_SCREWS = ((-46.5, 0.0), (-20.5, 40.5), (-20.5, -40.5), (60.0, 15.5), (60.0, -15.5))   # винты крышки M2 во вставки ванны — там, где нет приводов
DOCK_H = 4.0                     # высота площадки станции
POGO_TOP = 11.0                  # верх подпружиненных контактов в свободном состоянии (ход 1,5 мм)
REST_DROP = 13.0                 # на станции Харви опускает корпус на 13 мм: кронштейны ног ещё в 2 мм над столом


@functools.lru_cache(None)
def dock_pad():
    """Станция-«гнездо», площадка 64 × 56 × 4 мм со скосами — помещается между кронштейнами ног, стопы на столе.
    Два гнезда под подпружиненные контакты (pogo Ø5, ход 1,5 мм) против пластин на брюхе. Печать — низом на стол."""
    top = boxr(-29, 29, -25, 25, DOCK_H - 0.01, DOCK_H); bot = boxr(-32, 32, -28, 28, 0, 0.01)
    m = Manifold.batch_hull([top, bot])
    for y in BELLY_Y:
        m -= cyl(DOCK_H + 2, 2.6, 0, y, DOCK_H / 2 + 0.5)                     # гнездо контакта
        m -= boxr(0, 33, y - 1.5, y + 1.5, -0.1, 1.6)                           # канал провода к башенке
    return m


def dock_pogo():
    return [cyl(POGO_TOP - 0.5, 2.5, 0, y, 0.5 + (POGO_TOP - 0.5) / 2) for y in BELLY_Y]


DOCK_X0 = 140.0                              # передняя стенка башенки: поджатые клешни (привод захвата до 131 мм) не достают
# маяк: два ИК-светодиода TSAL6200 (левый — +y) и перегородка между ними к Харви — оба видны только в клине вдоль оси.
# Клин: половина ширины ≈ 2,75 · D / 42,5 − 3,5 мм на расстоянии D от светодиодов (тень даёт ближняя к светодиоду грань
# перегородки толщиной 1,5 мм): у контактов ~1 мм, в 30 см ~16 мм. Предварительно — проверить на стенде.
# Перегородка ниже метки, иначе камера на оси видит её ребром поперёк метки.
DOCK_LEDS = {"L": (DOCK_X0 + 4, 3.5, 12.0), "R": (DOCK_X0 + 4, -3.5, 12.0)}
FIN = (DOCK_X0 - 42.5, DOCK_X0, 31.0)        # перегородка: x от … до стенки, высота; толщина 1,5 мм
TOWER_H, TAG_Z = 67.0, (33.0, 63.0)          # высота башенки; окно метки AprilTag 30 × 30 — над перегородкой
BAY = (DOCK_X0 + 8, DOCK_X0 + 28, -26.0, 26.0, 0.0, 52.0)   # отсек электроники позади стенки: плата USB-C и маяк RP2350-Zero


@functools.lru_cache(None)
def dock_tower():
    """Башенка станции позади площадки: метка AprilTag 30 × 30 мм (её ищет камера), два ИК-светодиода маяка с
    перегородкой между ними (их видят приёмники без ПК и в темноте), сзади — отсек электроники (USB-C 5 В и маяк на
    RP2350-Zero), закрытый крышкой dock_cover. Харви заходит лицом к башенке. Печать — основанием на стол, отсек открыт
    назад; перегородка печатается вместе с башенкой, стоя."""
    x0 = DOCK_X0
    bx0, bx1, by0, by1, bz0, bz1 = BAY
    body = boxr(x0, x0 + 8, -30, 30, 0, TOWER_H) + boxr(x0 - 2, bx1, -32, 32, 0, 3) + boxr(32, x0, -8, 8, 0, 2.0)   # перемычка с проводами
    body += boxr(FIN[0], FIN[1] + 0.1, -0.75, 0.75, 0, FIN[2])                 # перегородка маяка
    body += boxr(bx0, bx1, by0, by1, bz0, bz1) - boxr(bx0 - 0.1, bx1 - 1.6, by0 + 1.6, by1 - 1.6, 3.0, bz1 - 1.6)
    body -= boxr(bx1 - 1.6, bx1 + 0.1, by0 + 1.6, by1 - 1.6, 3.0, bz1 - 1.6)      # задняя стенка — крышка dock_cover
    body -= boxr(x0 - 0.5, x0 + 1.0, -16, 16, *TAG_Z)                           # окно метки
    for led in DOCK_LEDS.values():                                              # ИК-светодиоды Ø5: выводы — в отсек
        body -= cyl(12, 2.6, led[0], led[1], led[2], "x")
    body -= boxr(x0 - 0.1, bx0 + 0.1, -5, 5, 3.0, 8.0)                          # проход проводов контактов в отсек
    for y in (by0 + 5.0, by1 - 5.0):                                            # 2 винта M2 крышки: отверстие Ø1,6 под саморез
        body -= cyl(8, 0.8, bx1 - 4.0, y, bz1 - 6.0, "x").translate([0, 0, 0])
    return body


@functools.lru_cache(None)
def dock_cover():
    """Крышка отсека станции 1,6 мм: окно под разъём USB-C (9,5 × 3,8 мм) и 2 отверстия M2. Печать — плашмя."""
    bx0, bx1, by0, by1, bz0, bz1 = BAY
    m = boxr(bx1 - 1.6, bx1, by0 + 1.7, by1 - 1.7, 3.1, bz1 - 1.7)
    m -= boxr(bx1 - 2, bx1 + 1, -4.75, 4.75, 8.0, 11.8)                          # USB-C
    for y in (by0 + 5.0, by1 - 5.0):
        m -= cyl(4, 1.1, bx1 - 0.8, y, bz1 - 6.0, "x")
    return m


@functools.lru_cache(None)
def leg_stand():
    """Стенд одной ноги: привод поворота висит на крышке гнезда за опорные рёбра — 4 винта M2 × 8 сверху, путь отвёртки
    открыт. Колонна под задней частью привода, спереди и снизу у качалки пусто: кронштейн поворачивается ±30°.
    Привод вдвигается горизонтально со стороны ноги; окно под опорный диск открыто вперёд. Основание — 2 шурупа или
    струбцины. Печать — основанием на стол, поддержки под крышку гнезда."""
    zj = stand_zj(); face = zj - HALF; roof = zj + HALF
    xb, xc, xr = X0 - FIT - 3.0, -10.5, -2.5              # спинка, край колонны и щёк, край крышки
    yi, yo = HP.RIB_Y + FIT, HP.RIB_Y + FIT + 2.5
    r = yo - 3.0
    m = slab([(xb + 3, r, 3), (xb + 3, -r, 3), (xc + 6, r, 3), (xc + 6, -r, 3)], 0, roof + 3.0) ^ boxr(xb, xc, -yo, yo, 0, 99)   # колонна
    m += slab([(xb + 3, r, 3), (xb + 3, -r, 3), (xr - 3, r, 3), (xr - 3, -r, 3)], roof, roof + 3.0)         # крышка 3 мм
    lid = slab([(xb + 3, r, 3), (xb + 3, -r, 3), (xr - 3, r, 3), (xr - 3, -r, 3)], 0, 99)
    for y0 in (10.4, -yo):                                                   # рёбра крышки сходят на нет к краю
        m += hull(boxr(xb + 3, xb + 7, y0 + 0.01, y0 + yo - 10.41, roof + 2, roof + 6.5), boxr(xr - 4, xr - 3, y0 + 0.01, y0 + yo - 10.41, roof + 2, roof + 3.0)) ^ lid
    m -= boxr(X0 - FIT, xc + 1, -yi, yi, face - 0.4, roof)                    # гнездо, 0,4 под приводом — чтобы вдвигался
    for sg in (1, -1):                                                       # полоски до рёбер привода
        m += boxr(X0 - FIT - 0.01, xr, min(sg * (6.0 + FIT), sg * HP.RIB_Y), max(sg * (6.0 + FIT), sg * HP.RIB_Y), roof - PAD_D, roof + 0.01)
    m += slab([(-62, 27, 8), (-62, -27, 8), (xc - 8, 27, 8), (xc - 8, -27, 8)], 0, 4)                       # основание
    m += Manifold.batch_hull([boxr(-45, xb + 1, -2.5, 2.5, 3.9, 4), boxr(xb, xb + 1, -2.5, 2.5, roof - 6, roof - 5)])   # косынка
    m -= rear_cut(COLS_ZD, (0, 0, zj)) + boxr(0, 30, -S["horn_D"] / 2 - 0.6, S["horn_D"] / 2 + 0.6, roof - 0.01, roof + 30)
    m -= boxr(-S["horn_D"] / 2 - 0.6, 0, -S["horn_D"] / 2 - 0.6, S["horn_D"] / 2 + 0.6, roof - 0.01, roof + 30)
    for x, y in ((-60, 25), (-60, -25)):
        m -= cyl(10, 2.3, x, y, 2)                                              # шурупы в доску
    return m


def stand_zj():
    """Высота осей бедра над столом в стойке."""
    return G["tib"] - G["fem"] * math.sin(math.radians(20))


LID_SEAT = G["body"][5] - 2.2 - (YAW_FACE_Z - HALF + G["arm_s"]["L"][2])     # опора утопленных головок в крышке, от середины привода плеча
EYE_FEET = ((-32.0, 16.5), (-32.0, 25.5))
THIN = 9.0          # сечение стенки, мм²: меньше — ломкий обрезок
FLOOR_SEAT = 2.2    # головки M2 × 6 утоплены в дно: кронштейн ноги проходит под ним
CRADLE_Z = 4.0      # верх ложемента привода ноги: ниже разъёмов (они на z 5,2…8,5)
WIN_Y = 15.0        # вырез стенки до верха: штекер торчит до 10 мм от середины привода, дальше изгиб провода
CABLE_LID = {"claw": (39.0, 15.0), "eye": (20.0, 15.0)}     # проходы проводов в крышке (левые; правые — зеркально)


def leg_drop():
    """Место, которое привод ноги проходит при установке сверху (в системе ноги), с зазором посадки."""
    a, b = X0 - FIT, X1 + FIT
    m = boxr(a, b, -6.0 - FIT, 6.0 + FIT, -HALF, 40) + boxr(a, b, -HP.RIB_Y - FIT, HP.RIB_Y + FIT, -HALF + PAD_D, 40)
    return m + cyl(60, S["horn_D"] / 2 + 0.6, 0, 0, 0)


def yaw_drop():
    """То же для привода плеча, который висит под крышкой и опускается в ванну вместе с ней."""
    z = YAW_FACE_Z + G["arm_s"]["L"][2] - HALF
    m = boxr(X0 - 0.8, X1 + 0.8, -HP.RIB_Y - 0.8, HP.RIB_Y + 0.8, -HALF - 0.8, 40) + cyl(60, S["horn_D"] / 2 + 0.8, 0, 0, 30 - HALF - 5.4)
    m = place(m, COLS_YAW, (0, 0, z)); x, y, _ = G["arm_s"]["L"]
    return m.translate([x, y, 0]) + m.mirror([0, 1, 0]).translate([x, -y, 0])


def body_slab(z0, z1, inset=0.0, r=8.0, ch=0.6):
    x0, x1, y0, y1, _, _ = G["body"]; d = r
    return slab([(x, y, r - inset) for x in (x0 + d, x1 - d) for y in (y0 + d, y1 - d)], z0, z1, ch)


@functools.lru_cache(None)
def chassis():
    """Корпус-ванна: дно, стенки со скруглёнными углами, шесть низких ложементов под приводы ног. Привод ставится
    сверху, 4 × M2 × 6 снизу в рёбра; выше ложемента стенка вырезана — туда входят штекеры, оттуда провод
    идёт к бедру. Печать — дном на стол, без поддержек. Сверху — крышка (lid)."""
    x0, x1, y0, y1, z0, z1 = G["body"]; w = G["wall"]; top = z1 - 4.0
    m = body_slab(z0, top) - body_slab(z0 + w, top + 5, w, ch=0.01)
    cr = boxr(X0 - FIT - w, X1, -HP.RIB_Y - FIT - w, HP.RIB_Y + FIT + w, z0 + w - 0.01, CRADLE_Z)
    for n in G["mounts"]:
        m += _leg_tf(n, cr)
    m = m ^ body_slab(z0, top)                       # ложементы не выходят за габарит ванны
    for n in G["mounts"]:
        m -= _leg_tf(n, leg_drop() + boxr(-9.0, 30, -WIN_Y, WIN_Y, CRADLE_Z, 40))
        for x, y in RIB_XY:                           # винты снизу, в рабочий торец привода поворота
            m -= _leg_tf(n, cyl(20, S["m2"] / 2, x, -y, -HALF) + cyl(DRIVER, S["m2_head"] / 2, x, -y, z0 + FLOOR_SEAT - DRIVER / 2))
    m -= yaw_drop()
    for sg in (1, -1):
        m -= boxr(40, 70, min(sg * 26, sg * 50), max(sg * 26, sg * 50), CRADLE_Z, 40)     # передние углы открыты: там два привода рядом
        m -= cyl(66, 9.8, 0, sg * 9.4, -3.5, "x") ^ boxr(-40, 40, -30, 30, z0 + w, 40)      # место банок 18650 с зазором 0,5
    m -= cyl(6, 5.0, x1 - 1.0, 0, 8.5, "x")          # окно объектива камеры
    for z, low in ((0.0, z0 + w), (10.0, CRADLE_Z)):    # обрезки стенок тоньше печатаемого и узкие столбики — убрать
        for c in m.slice(z).decompose():
            if c.area() < THIN:
                m -= Manifold.extrude(c.offset(0.05), 60).translate([0, 0, low])
    for x, y in LID_SCREWS:                           # стойки Ø6 с отверстием под латунную вставку M2 × 3 (Ø3,2), снизу скос к стенке
        wx = (x0 + 1, y) if x < x0 + 9 else (x1 - 1, y) if x > x1 - 9 else (x, math.copysign(y1 - 1, y))
        m += hull(cyl(8.0, 3.0, x, y, top - 4.0), cyl(14.0, 0.8, wx[0], wx[1], top - 7.0)) ^ body_slab(z0, top)
    for x, y in LID_SCREWS:
        m -= cyl(5, 1.6, x, y, top - 2.0)
    # контакты зарядки: две латунные пластины 40 × 12 мм на дне (в пазах 0,8 мм), «+» слева, «−» справа
    for y in BELLY_Y:
        m -= boxr(-20, 20, y - 6, y + 6, z0 - 1, z0 + 0.8)
    return U([p for p in m.decompose() if p.volume() > 50.0])      # без отрезанных вырезами крошек
@functools.lru_cache(None)
@functools.lru_cache(None)
def lid():
    """Крышка 4 мм на винтах M2 в стойки ванны. Снизу к ней 4 × M2 × 6 подвешены приводы плеч, сверху — пазы под рёбра
    приводов глаз (их держит eye_bracket), проходы проводов, решётка динамика. Печать — верхом на стол."""
    x0, x1, y0, y1, z0, z1 = G["body"]
    m = body_slab(z1 - 4.0, z1)
    for sg in (1, -1):
        x, y, z = G["arm_s"]["L"]; t = (0, 0, YAW_FACE_Z - HALF); mv = lambda q: (q if sg > 0 else q.mirror([0, 1, 0])).translate([x, sg * y, z])
        deep = HALF - PAD_D; low = z1 - 4.0 - (YAW_FACE_Z - HALF + z)           # низ крышки в системе привода
        st = boxr(X0, X0 + 16.0, 6.0 + FIT, HP.RIB_Y, deep, low + 0.01)
        m += mv(place(st + st.mirror([0, 1, 0]), COLS_YAW, t))
        m -= mv(place(boxr(X0 - FIT, X1 + FIT, -6.0 - FIT, 6.0 + FIT, 0, HALF + 0.05), COLS_YAW, t))
        m -= mv(front_cut(COLS_YAW, t, LID_SEAT))
        sv = eye_servos()["L" if sg > 0 else "R"]
        b = sv.bounding_box(); ex, ey, ez = G["eye"]["L"]
        fx = ex - HT - 4.0                                                     # рабочий торец привода глаза
        for a in (fx + HP.RIBS[1][0], fx + HP.RIBS[0][0]):                     # пазы под нижние рёбра
            m -= boxr(a - 0.15, a + 2.1, b[1] - FIT, b[4] + FIT, b[2] - 0.2, z1 + 1)
        px = fx + (HP.PLUG[2] + HP.PLUG[3]) / 2; py = ey + (HP.PLUG[0] + HP.PLUG[1]) / 2      # нижний штекер глаза — сквозь крышку
        m -= boxr(px - 2.4, px + 2.4, sg * py - 3.6, sg * py + 3.6, z1 - 5, z1 + 1)
        for bx, by in EYE_FEET:
            m -= cyl(10, 0.8, bx, sg * by, z1)
        for k, (cx, cy) in CABLE_LID.items():                                  # скруглённое окно под два штекера
            m -= slab([(cx - 1.5, sg * cy, 3.5), (cx + 1.5, sg * cy, 3.5)], z1 - 5, z1 + 1, 0.01)
    for i in range(-2, 3):
        for j in range(-2, 3):
            m -= cyl(10, 0.9, -32 + 3.2 * i, 3.2 * j, z1)
    for x, y in LID_SCREWS:                                                    # головки M2 утоплены: над ними ходит кронштейн плеча
        m -= cyl(10, 1.15, x, y, z1) + cyl(4.4, S["m2_head"] / 2, x, y, z1)
    return m


@functools.lru_cache(None)
def eye_bracket(s=1):
    """Уголок привода глаза (в системе корпуса): стенка на опорном торце, 2 × M2 × 8 в верхние отверстия рёбер; нижние рёбра
    стоят в пазах крышки; подошва — 2 самореза M2 × 6 в крышку. Раньше привод глаза ничем не крепился. Печать — стенкой на стол."""
    x, y, z = G["eye"]["L"]; z1 = G["body"][5]; _, cols = eye_servo_body(1); t = (x - HALF - HT - 4.0, y, z)
    xf = t[0] - HALF; xb = xf - G["plate"]; a, b = y + X0 + 2.5, y - 5.8       # ширина стенки — под два дальних столбца
    wall = slab([(-(z1 + 3), a, 3), (-(z1 + 3), b, 3.6), (-(z + 8), a, 3.6), (-(z + 8), b, 3.6)], xb, xf).rotate([0, 90, 0])
    foot = slab([(xb, a, 3), (xb, b, 3), (EYE_FEET[0][0], EYE_FEET[0][1], 3.4), (EYE_FEET[1][0], EYE_FEET[1][1], 3.4)], z1, z1 + 3.0)
    st = boxr(X0, X0 + 16.0, 6.0 + FIT, HP.RIB_Y, -HALF - 0.01, -HALF + PAD_D)
    m = wall + foot + place(st, cols, t) - rear_cut(cols, t)
    for bx, by in EYE_FEET:
        m -= cyl(10, 1.15, bx, by, z1 + 2) + cyl(20, 2.1, bx, by, z1 + 13)
    m = m ^ boxr(-99, 99, -99, 99, z1, 99)
    return m if s > 0 else m.mirror([0, 1, 0])
def leg_assembly(n, qc, qf, qk):
    """{звено: [(имя, деталь)]} в системе корпуса. Углы в градусах."""
    x, y, yaw = G["mounts"][n]
    def T_leg(m): return m.rotate([0, 0, yaw + qc]).translate([x, y, 0])
    def T_fem(m): return T_leg(m.rotate([0, -qf, 0]).translate([G["cox"], 0, 0]))
    def T_tib(m): return T_fem(m.rotate([0, -qk, 0]).translate([G["fem"], 0, 0]))
    return {"coxa": [("coxa_bracket", T_leg(coxa_bracket())), ("femur_servo", T_leg(femur_servo_coxa()))],
            "femur": [("femur_link", T_fem(femur_link())), ("knee_servo", T_fem(knee_servo_femur()))],
            "tibia": [("tibia", T_tib(tibia())), ("foot", T_tib(foot()))]}


def claw_assembly(s, qy, qp, qe, qg):
    """Клешня в системе корпуса. Правая — зеркало левой (углы те же, что в симуляции)."""
    sg = 1 if s == "L" else -1
    qy_l = qy                                  # «+» — наружу у обеих (у правой после зеркала — по часовой)
    def T_ay(m): return m.rotate([0, 0, qy_l])
    def T_up(m): return T_ay(m.rotate([0, -qp, 0]))
    def T_fore(m): return T_up(m.rotate([0, -qe, 0]).translate([G["a1"], 0, 0]))
    def T_hand(m): return T_fore(m.translate([G["fore"], 0, 0]))
    jaw = moving_jaw(1).rotate([0, 0, qg]).translate([GX, GY, 0])
    a = {"ay": [("yaw_bracket", T_ay(yaw_bracket())), ("lift_servo", T_ay(lift_servo_arm()))],
         "up": [("upper_arm", T_up(upper_arm())), ("elbow_servo", T_up(elbow_servo_up()))],
         "fore": [("forearm", T_fore(forearm())), ("grip_servo", T_hand(grip_servo_hand())), ("fixed_jaw", T_hand(fixed_jaw(1)))],
         "jaw": [("moving_jaw", T_hand(jaw))]}
    x, y, z = G["arm_s"][s]
    fin = (lambda m: m.translate([x, y, z])) if sg > 0 else (lambda m: m.mirror([0, 1, 0]).translate([x, y, z]))
    return {k: [(nm, fin(m)) for nm, m in v] for k, v in a.items()}


def eye_assembly(s, qs):
    """Глаз: крен qs (+ внутрь, − наружу), правый — зеркало левого."""
    sg = 1 if s == "L" else -1
    parts = [("eye_stalk", eye_stalk(1).rotate([qs, 0, 0])), ("display", display(1).rotate([qs, 0, 0]))]
    x, y, z = G["eye"][s]
    fin = (lambda m: m.translate([x, y, z])) if sg > 0 else (lambda m: m.mirror([0, 1, 0]).translate([x, y, z]))
    return {"eye": [(nm, fin(m)) for nm, m in parts]}


def fixed_parts():
    """Всё, что неподвижно в корпусе: ванна, крышка, приводы в корпусе, электроника, датчики края."""
    f = {"chassis": chassis(), "lid": lid()}
    for n, m in coxa_servos().items(): f[f"coxa_servo_{n}"] = m
    for s, m in yaw_servos().items(): f[f"yaw_servo_{s}"] = m
    for s, m in eye_servos().items(): f[f"eye_servo_{s}"] = m
    for s_, k_ in (("L", 1), ("R", -1)): f[f"eye_bracket_{s_}"] = eye_bracket(k_)
    for k, m in electronics().items(): f[k] = m
    for i, m in enumerate(edge_sensors()): f[f"edge_{i}"] = m
    for s, m in zip("LRC", ir_receivers()): f[f"ir_{s}"] = m
    return f


# ---------------- проверка столкновений ----------------
def inter(a, b):
    """Объём пересечения, мм³ (с быстрым отсевом по габаритам)."""
    if a.is_empty() or b.is_empty():
        return 0.0
    ba, bb = a.bounding_box(), b.bounding_box()
    if any(ba[i] > bb[i + 3] or bb[i] > ba[i + 3] for i in range(3)):
        return 0.0
    return (a ^ b).volume()


def U(ms):
    import manifold3d
    ms = [m for m in ms if not m.is_empty()]
    return Manifold.batch_boolean(ms, manifold3d.OpType.Add) if len(ms) > 1 else (ms[0] if ms else Manifold())


STAND = (0.0, 20.0, -110.0)                 # стойка ног: бедро +20°, голень вертикально
LEG_POSES = [(20, -110), (40, -110), (0, -90), (-20, -70), (60, -130), (85, -130), (-45, -60), (20, -60), (50, -90)]
LEG_QC = [-20, -10, 0, 10, 20]
CLAW_TUCK = (8.0, 50.0, -130.0, 10.0)   # «поджато»: кисти подняты и чуть наружу — камере закрыто 18 % кадра (было 48 %), центр свободен, глаза видно


def _flat(asm):
    return [m for parts in asm.values() for _, m in parts]


RULES = """Правила движения «Компакт мини» (соблюдают симуляция и прошивка):
1. Клешни: подъём −20…+90° (вверх-назад на спину не нужно; до стола клешня достаёт, когда Харви приседает),
   локоть −130…+60°; поворот внутрь до −10° (другая клешня), наружу до 30°, но пока клешня ниже крышки —
   наружу не больше 8° (там передняя нога); поднятая выше 60° — только прямо или наружу (глаза).
2. Подъём клешни выше 60° — свой глаз отклонён наружу на 45°.
4. Локоть, запястье и губки ниже крышки не заходят за переднюю кромку корпуса (x ≤ 67 мм) — там камера, ноги и датчики.
3. Ноги: поворот ±20° (соседние ноги навстречу — не больше 20° суммарно сверх стойки), бедро −45…+85°, колено −130…−60°."""


def claw_points(s, qy, qp, qe):
    """Локоть, запястье и кончик губок клешни в системе корпуса (мм) — прямая кинематика."""
    x, y, z = G["arm_s"][s]
    a, b = math.radians(qp), math.radians(qp + qe)
    pts = [(G["a1"] * math.cos(a), G["a1"] * math.sin(a))]
    pts.append((pts[0][0] + G["fore"] * math.cos(b), pts[0][1] + G["fore"] * math.sin(b)))
    pts.append((pts[1][0] + (GX + 26) * math.cos(b), pts[1][1] + (GX + 26) * math.sin(b)))
    c, sn = math.cos(math.radians(qy)), math.sin(math.radians(qy)); sg = 1 if s == "L" else -1
    return [(x + r * c, y + sg * r * sn, z + h) for r, h in pts]


def claw_ok(qy, qp, qe, s="L"):
    """Разрешённые позы клешни (правила 1, 4, 5): на запрещённые проверку не тратим, прошивка их не даёт."""
    if not (-10 <= qy <= 30 and -20 <= qp <= 90 and -130 <= qe <= 60):
        return False
    x1, z1 = G["body"][1], G["body"][5]
    pts = claw_points(s, qy, qp, qe)
    low = any(pz <= z1 + 3 for _, _, pz in pts)
    if low and qy > 8:                         # низко: наружу ≤ 8° (передняя нога)
        return False
    if qp >= 60 and qy < 0:                    # поднята: только прямо или наружу (глаза)
        return False
    return all(px > x1 + 3 or pz > z1 + 3 for px, py, pz in pts)


def check(fast=False, verbose=True):
    """Столкновения в рабочих позах. Возвращает список (что, с чем, поза, мм³)."""
    t0 = time.time()
    fx = fixed_parts()
    body = U(list(fx.values()))
    hits = []
    def rec(a, b, pose, v):
        if v > 0.5: hits.append((a, b, pose, round(v, 1)))
    # 1. нога сама с собой и с корпусом
    n = "LM"; own = fx["coxa_servo_LM"]; body_wo = U([m for k, m in fx.items() if k != "coxa_servo_LM"])
    for qf, qk in (LEG_POSES[:3] if fast else LEG_POSES):
        for qc in ([0] if fast else LEG_QC):
            a = leg_assembly(n, qc, qf, qk)
            cx, fe, ti = U([m for _, m in a["coxa"]]), U([m for _, m in a["femur"]]), U([m for _, m in a["tibia"]])
            rec("нога: основание", "голень", (qc, qf, qk), inter(cx, ti))
            rec("нога: бедро", "корпус", (qc, qf, qk), inter(fe, body))
            rec("нога: голень", "корпус", (qc, qf, qk), inter(ti, body))
            rec("нога: основание", "корпус", (qc, qf, qk), inter(cx, body_wo))
            rec("нога: привод колена", "основание", (qc, qf, qk), inter(a["femur"][1][1], cx))
            rec("нога: голень", "бедро (без своего диска)", (qc, qf, qk), inter(a["tibia"][0][1], a["femur"][0][1]))
    # 2. соседние ноги одной стороны
    for na, nb in (("LF", "LM"), ("LM", "LB")):
        for qa in ([-20, 0, 20] if fast else LEG_QC):
            for qb in ([-20, 0, 20] if fast else LEG_QC):
                for qf, qk in (((20, -110),) if fast else ((20, -110), (60, -130))):
                    if qa - qb > 20: continue                       # правило 3: навстречу не больше 20°
                    A = U(_flat(leg_assembly(na, qa, qf, qk))); B = U(_flat(leg_assembly(nb, qb, qf, qk)))
                    rec(f"нога {na}", f"нога {nb}", (qa, qb, qf, qk), inter(A, B))
    # 3. клешни: с корпусом, передней ногой, глазом, другой клешнёй, сама с собой
    legF = U(_flat(leg_assembly("LF", 0, 20, -110))); legF2 = U(_flat(leg_assembly("LF", 30, 20, -110)))
    eye0 = U(_flat(eye_assembly("L", 0))); eye_out = U(_flat(eye_assembly("L", -45)))
    tuckR = U(_flat(claw_assembly("R", *CLAW_TUCK)))
    body_wo = U([m for k, m in fx.items() if k != "yaw_servo_L"])
    QY = [0, 30] if fast else [-10, 0, 8, 15, 30, 50, 70]
    QP = [0, 30] if fast else [-20, -10, 0, 10, 20, 30, 45, 60, 75, 90]
    QE = [-120, -60] if fast else [-140, -120, -100, -80, -60, -40, -20, 0, 20, 40, 60]
    for qy in QY:
        for qp in QP:
            for qe in QE:
                if not claw_ok(qy, qp, qe): continue
                a = claw_assembly("L", qy, qp, qe, 10.0)
                ay = U([m for _, m in a["ay"]]); rest = U([m for k in ("up", "fore", "jaw") for _, m in a[k]])
                arm = U([ay, rest]); pose = (qy, qp, qe)
                rec("клешня L", "корпус", pose, inter(rest, body))
                rec("клешня L: стойка плеча", "корпус", pose, inter(ay, body_wo))
                rec("клешня L", "нога LF", pose, inter(arm, legF)); rec("клешня L", "нога LF (вперёд 30°)", pose, inter(arm, legF2))
                rec("клешня L", "клешня R (поджата)", pose, inter(arm, tuckR))
                rec("клешня L", "глаз L", pose, inter(arm, eye_out if qp >= 60 else eye0))
                rec("клешня L: предплечье", "плечо и стойка", pose, inter(U([m for _, m in a["fore"]] + [a["jaw"][0][1]]), ay))
    # 4. глаза: крен −90 … +20 с поджатыми клешнями
    tuckL = U(_flat(claw_assembly("L", *CLAW_TUCK))); body_we = U([m for k, m in fx.items() if k != "eye_servo_L"])
    for qs in (-90, -60, -30, 0, 20):
        e = U(_flat(eye_assembly("L", qs)))
        rec("глаз L", "корпус", qs, inter(e, body_we))
        rec("глаз L", "клешня L (поджата)", qs, inter(e, tuckL))
        rec("глаз L", "нога LF", qs, inter(e, legF))
    # 5. корпус: детали внутри не пересекают друг друга
    keys = list(fx.keys())
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            rec(f"корпус: {keys[i]}", keys[j], "-", inter(fx[keys[i]], fx[keys[j]]))
    if verbose:
        print(f"проверка: {len(hits)} столкновений за {time.time() - t0:.0f} с")
        seen = {}
        for h in hits:
            seen.setdefault((h[0], h[1]), []).append((h[2], h[3]))
        for k, v in seen.items():
            print(f"  {k[0]} × {k[1]}: {len(v)} поз, напр. {v[0][0]} — до {max(x[1] for x in v)} мм³")
    return hits


# ---------------- масса ----------------
PRINTED = {   # деталь: (функция, сколько штук, материал)
    "coxa_bracket": (coxa_bracket, 6, "PLA"), "femur_link": (femur_link, 6, "PLA"), "tibia": (tibia, 6, "PLA"),
    "foot": (foot, 6, "TPU"), "yaw_bracket": (yaw_bracket, 2, "PLA"), "upper_arm": (upper_arm, 2, "PLA"),
    "forearm": (forearm, 2, "PLA"), "fixed_jaw": (lambda: fixed_jaw(1), 2, "PLA"), "moving_jaw": (lambda: moving_jaw(1), 2, "PLA"),
    "eye_stalk": (lambda: eye_stalk(1), 2, "PLA"), "eye_bracket": (lambda: eye_bracket(1), 2, "PLA"), "chassis": (chassis, 1, "PLA"), "lid": (lid, 1, "PLA"),
    "dock_pad": (dock_pad, 1, "PLA"), "dock_tower": (dock_tower, 1, "PLA"), "dock_cover": (dock_cover, 1, "PLA"), "leg_stand": (leg_stand, 1, "PLA"),
}
PARTS_G = {"STS3032 × 28": 28 * 20.0, "2 × 18650": 2 * 47.0, "Pi Zero 2 W": 11.0, "RP2350-Zero": 3.0, "DC-DC 6 В + 5 В": 18.0,
           "BMS + заряд 2S": 6.0, "IMU + INA226": 3.0, "камера Module 3 Wide": 4.0, "микрофоны + усилитель": 4.0, "динамик Ø20": 6.0,
           "6 × VL53L4CD": 9.0, "2 дисплея 0,71″": 10.0, "провода и разъёмы": 25.0, "винты M2, контакты зарядки": 18.0, "накладки TPU": 2.0}


def printed_mass():
    out = {}
    for k, (fn, n, mat) in PRINTED.items():
        if k.startswith(("dock", "calib")) or k == "leg_stand": continue   # станция, стенд и подставка — не на роботе
        v = fn().volume()
        out[k] = round(v * (TPU if mat == "TPU" else PLA * INFILL) * n, 1)
    return out


def check_dock(verbose=True):
    """Станция: стоя над ней — ноги и корпус её не задевают; лёжа (корпус ниже на REST_DROP) — пластины брюха
    ложатся на контакты, остальное не касается. Станция — в системе стола, Харви по центру, лицом к башенке."""
    z_stand = G["tib"] - G["fem"] * math.sin(math.radians(20))      # оси бедра над столом в стойке
    out = {}
    pad = U([dock_pad(), dock_tower(), dock_cover()] + dock_pogo())
    for name, dz in (("стоя", 0.0), ("лёжа", REST_DROP)):
        zj = z_stand - dz
        robot = U([m.translate([0, 0, zj]) for m in fixed_parts().values()])
        legs = []
        for n in G["mounts"]:
            for parts in leg_assembly(n, 0, *leg_pose_for_drop(dz)).values():
                legs += [m.translate([0, 0, zj]) for _, m in parts]
        claws = [m.translate([0, 0, zj]) for sd in "LR" for parts in claw_assembly(sd, *CLAW_TUCK).values() for _, m in parts]
        out[name] = {"корпус × станция мм³": round(inter(robot, U([dock_pad(), dock_tower(), dock_cover()])), 1),
                     "ноги × станция мм³": round(inter(U(legs), pad), 1), "клешни × станция мм³": round(inter(U(claws), pad), 1),
                     "зазор брюхо — контакты мм": round(zj + G["body"][4] - POGO_TOP, 1)}
    if verbose: print("станция:", out)
    return out


# ---------------- калибровочная подставка ----------------
# Поза A для калибровки нулей приводов (код/голова/harvey_head/calibrate.py): ноги — поворот 0, бедро горизонтально,
# голень отвесно (стопа в гнезде плиты), корпус на опоре; клешни: плечо прямо и горизонтально, предплечье отвесно вниз,
# губки сомкнуты до упора и стоят кончиком на столбике (так подставка помещается на стол принтера 220 × 220);
# стебельки глаз вертикально. Углы — в mini_geometry.json (export_head).
CALIB_LEG, CALIB_CLAW, CALIB_EYE = (0.0, 0.0, -90.0), (0.0, 0.0, -90.0, 12.0), 0.0
JIG_PLATE, JIG_POCKET = 3.0, 2.0


def calib_feet():
    """(x, y) стоп в позе A, мм (система корпуса)."""
    out = {}
    for n, (x, y, yaw) in G["mounts"].items():
        r = G["cox"] + G["fem"]
        out[n] = (x + r * math.cos(math.radians(yaw)), y + r * math.sin(math.radians(yaw)))
    return out


def calib_zj():
    """Оси бедра над столом на подставке: низ стопы (48 мм под осью) — на дне гнезда."""
    return JIG_PLATE - JIG_POCKET + G["tib"]


@functools.lru_cache(None)
def calib_jig():
    """Подставка для калибровки нулей: плита с гнёздами под 6 стоп, опора под дно корпуса, 2 столбика под губки клешней.
    Печать — плитой на стол."""
    zj = calib_zj()
    m = boxr(-90, 105, -108, 108, 0, JIG_PLATE)
    for fx, fy in calib_feet().values():
        m -= cyl(JIG_POCKET + 0.1, G["foot_r"] + 0.6, fx, fy, JIG_PLATE - JIG_POCKET / 2 + 0.05)
    m += boxr(-12, 12, -10, 10, JIG_PLATE - 0.01, zj + G["body"][4])               # опора под дно — между кронштейнами ног
    for sd in "LR":
        _, _, tip = claw_points(sd, *CALIB_CLAW[:3])
        hand = U([m_ for parts in claw_assembly(sd, *CALIB_CLAW).values() for _, m_ in parts])
        top = zj + hand.bounding_box()[2]
        m += boxr(tip[0] - 5, tip[0] + 5, tip[1] - 5, tip[1] + 5, JIG_PLATE - 0.01, top)
    return m


PRINTED["calib_jig"] = (calib_jig, 1, "PLA")


def check_calib(verbose=True):
    """Харви в позе A на подставке: что задевает (касание стоп, дна и кистей — норма, мм³ ≈ 0)."""
    zj = calib_zj()
    jig = calib_jig()
    robot = U([m.translate([0, 0, zj]) for m in fixed_parts().values()])
    legs = U([m.translate([0, 0, zj]) for n in G["mounts"] for parts in leg_assembly(n, *CALIB_LEG).values() for _, m in parts])
    stance = U([m.translate([0, 0, zj]) for n in G["mounts"] for parts in leg_assembly(n, 0.0, *leg_pose_for_drop(0.0)).values()
                for _, m in parts])
    claws = U([m.translate([0, 0, zj]) for sd in "LR" for parts in claw_assembly(sd, *CALIB_CLAW).values() for _, m in parts])
    out = {"корпус × подставка мм³": round(inter(robot, jig), 1), "ноги × подставка мм³": round(inter(legs, jig), 1),
           "клешни × подставка мм³": round(inter(claws, jig), 1), "ноги × корпус сверх стойки мм³": round(inter(legs, robot) - inter(stance, robot), 1),
           "клешни × корпус мм³": round(inter(claws, robot), 1), "клешни × ноги мм³": round(inter(claws, legs), 1), "оси бедра над столом мм": round(zj, 1),
           "клешни разрешены": claw_ok(*CALIB_CLAW[:3])}
    if verbose:
        print("подставка:", out)
    return out


def check_beacon(verbose=True):
    """Маяк станции: какие светодиоды (L, R) видит каждый приёмник Харви (слева, по центру, справа) при заходе —
    расстояние от передней стенки корпуса до башенки и сдвиг вбок. Видит — светодиод в конусе приёма ±45° и луч не
    задевают поджатые клешни, сам корпус и перегородка станции. Ожидание: прямо — центральный видит оба, сбоку — один."""
    zj = G["tib"] - G["fem"] * math.sin(math.radians(20))
    claws = U([m for sd in "LR" for parts in claw_assembly(sd, *CLAW_TUCK).values() for _, m in parts])
    robot = U([m for k, m in fixed_parts().items() if not k.startswith("ir_")] + [claws])
    fin = boxr(FIN[0], FIN[1] + 0.1, -0.75, 0.75, 0, FIN[2])
    out = {}
    for gap in (20.0, 100.0, 300.0):                       # от передней стенки корпуса до стенки башенки, мм
        for dy in (0.0, 15.0, -15.0, 40.0):
            dx = DOCK_X0 - G["body"][1] - gap               # где стоит центр Харви в системе станции
            row = []
            for sg, name in ((1, "слева"), (0, "центр"), (-1, "справа")):
                p, ax = ir_axis(sg)
                seen = ""
                for k, (lx, ly, lz) in DOCK_LEDS.items():
                    led = (lx - dx, ly - dy, lz - zj)          # светодиод в системе корпуса
                    v = [led[i] - p[i] for i in range(3)]
                    n = math.sqrt(sum(c * c for c in v))
                    ang = math.degrees(math.acos(max(-1.0, min(1.0, sum(v[i] * ax[i] for i in range(3)) / n))))
                    start = [p[i] + v[i] / n * 6.0 for i in range(3)]          # луч от линзы, мимо своего корпуса
                    hit_robot = inter(rod(start, led, 0.8), robot) > 0.05
                    hit_fin = inter(rod(start, led, 0.3), fin.translate([-dx, -dy, -zj])) > 0.01
                    if ang <= IR_HALF and not hit_robot and not hit_fin:
                        seen += k
                row.append(f"{name} {seen or '—'}")
            out[f"{gap:.0f} мм, вбок {dy:+.0f}"] = ", ".join(row)
    if verbose:
        print("маяк:", json.dumps(out, ensure_ascii=False, indent=1))
    return out


def joints():
    """Узлы стенда и ноги: (имя, деталь, cols, t, сторона, длина винта). Деталь и привод — в одной системе."""
    return [("стойка — привод поворота", leg_stand(), COLS_ZD, (0, 0, stand_zj()), -1, 8.0),
            ("кронштейн — качалка поворота", coxa_bracket(), COLS_ZD, (0, 0, 0), +1, 6.0),
            ("кронштейн — привод бедра", coxa_bracket(), COLS_YB, (G["cox"], 0, 0), -1, 8.0),
            ("бедро — качалка бедра", femur_link(), COLS_YB, (0, 0, 0), +1, 6.0),
            ("бедро — привод колена", femur_link(), COLS_KNEE, (G["fem"], 0, 0), -1, 8.0),
            ("голень — качалка колена", tibia(), COLS_KNEE, (0, 0, 0), +1, 6.0)]


def joint_screws(side, length, driver=0.0):
    """4 винта M2 DIN 912 узла в системе привода (стержень Ø2, головка Ø3,8 × 2), driver — свободный путь над ними."""
    xy, z = (HORN_XY, HALF + HT + HORN_T) if side > 0 else (RIB_XY, HALF + G["plate"])
    m = Manifold()
    for x, y in xy:
        m += cyl(length, 1.0, x, y, side * (z - length / 2)) + cyl(2.0 + driver, 1.9, x, y, side * (z + 1.0 + driver / 2))
    return m


def bearing(part, side, cols, t):
    """Наименьшая доля кольца под головкой винта (Ø2,4–3,8), под которой есть пластик на глубину 0,3 мм."""
    xy, z = (HORN_XY, HALF + HT + HORN_T) if side > 0 else (RIB_XY, HALF + G["plate"])
    rings = [cyl(0.3, 1.9, x, y, side * (z - 0.15)) - cyl(1, 1.2, x, y, side * z) for x, y in xy]
    return min(inter(part, place(k, cols, t)) / k.volume() for k in rings)


def fit_report():
    """Каждый узел: деталь × свой привод, винты с отвёрткой × деталь, сколько резьбы занято и запас до корпуса."""
    out = []
    for name, part, cols, t, side, length in joints():
        if side > 0:
            deep = length - HORN_T; thread = min(deep, HP.DISC_T); spare = HT - deep          # конец винта — торец корпуса
        else:
            tip = -SD + length - G["plate"]                         # z конца винта; дальше — место штекера
            thread = min(tip, HP.RIBS[1][1]) - HP.RIBS[1][0]; spare = HP.PLUG[2] - tip
        out.append({"узел": name, "винт": f"M2 × {length:.0f}", "пересечение мм³": inter(part, servo_at(cols, t)),
                    "винт и отвёртка мм³": inter(part, place(joint_screws(side, length, DRIVER - 2.0), cols, t)),
                    "опора головки %": round(100 * bearing(part, side, cols, t)),
                    "резьба мм": round(thread, 2), "запас за резьбой мм": round(spare, 2)})
    return out


def body_joints():
    """Узлы корпуса и клешни: (имя, деталь, cols, t, вид, длина винта, плоскость под головкой от середины привода).
    Вид: horn — в качалку, rear — в дальние от качалки рёбра, front — в ближние."""
    f = G["fore"]; grip = (GX, GY, GRIP_Z + HALF); cz = (0, 0, YAW_FACE_Z - HALF); ax, ay, az = G["arm_s"]["L"]
    ex, ey, ez = G["eye"]["L"]; _, ec = eye_servo_body(1); h = HALF + HT + HORN_T
    out = [(f"дно — привод поворота {n}", _leg_inv(n, chassis()), COLS_ZD, (0, 0, 0), "front", 6.0, -G["body"][4] - FLOOR_SEAT) for n in G["mounts"]]
    return out + [("крышка — привод плеча", lid().translate([-ax, -ay, -az]), COLS_YAW, cz, "front", 6.0, LID_SEAT),
                  ("кронштейн плеча — качалка", yaw_bracket(), COLS_ZU, cz, "horn", 4.0, HALF + HT + HORN_SEAT),
                  ("кронштейн плеча — привод подъёма", yaw_bracket(), COLS_YB, (0, 0, 0), "rear", 8.0, HALF + G["plate"]),
                  ("плечо — качалка подъёма", upper_arm(), COLS_YB, (0, 0, 0), "horn", 6.0, h),
                  ("плечо — привод локтя", upper_arm(), COLS_KNEE, (G["a1"], 0, 0), "rear", 8.0, HALF + G["plate"]),
                  ("предплечье — качалка локтя", forearm(), COLS_KNEE, (0, 0, 0), "horn", 6.0, h),
                  ("предплечье — привод захвата", forearm().translate([-f, 0, 0]), COLS_ZD, grip, "rear", 8.0, HALF + G["plate"]),
                  ("неподвижная губка — привод захвата", fixed_jaw(1), COLS_ZD, grip, "front", 8.0, HALF + G["plate"]),
                  ("подвижная губка — качалка", moving_jaw(1).translate([GX, GY, 0]), COLS_ZD, grip, "horn", 4.0, HALF + HT + 1.8),
                  ("уголок — привод глаза", eye_bracket(1).translate([-ex, -ey, -ez]), ec, (-HALF - HT - 4.0, 0, 0), "eye", 8.0, HALF + G["plate"])]


def _leg_inv(n, m):
    x, y, yaw = G["mounts"][n]
    return m.translate([-x, -y, 0]).rotate([0, 0, -yaw])


def body_report():
    """Каждый узел корпуса и клешни: деталь × привод, 4 винта с отвёрткой × деталь, опора головок, занятая резьба."""
    out = []
    for name, part, cols, t, kind, length, seat in body_joints():
        side = 1 if kind in ("horn", "front") else -1
        xy = HORN_XY if kind == "horn" else RIB_XY if kind != "eye" else tuple(q for q in RIB_XY if q[1] > 0)
        scr = U([cyl(length, 1.0, x, y, side * (seat - length / 2)) + cyl(DRIVER, 1.9, x, y, side * (seat + DRIVER / 2)) for x, y in xy])
        rings = [cyl(0.3, 1.9, x, y, side * (seat - 0.15)) - cyl(1, 1.2, x, y, side * seat) for x, y in xy]
        tip = seat - length
        if kind == "horn": thread = min(HALF + HT - tip, HP.DISC_T); spare = tip - HALF
        else: thread = min(HALF - 3.0 - tip, HP.RIBS[1][1] - HP.RIBS[1][0]); spare = None
        out.append({"узел": name, "винт": f"{len(xy)} × M2 × {length:.0f}", "пересечение мм³": inter(part, servo_at(cols, t)),
                    "винт и отвёртка мм³": inter(part, place(scr, cols, t)), "опора головки %": round(100 * min(inter(part, place(k, cols, t)) / k.volume() for k in rings)),
                    "резьба мм": round(thread, 2), "запас до корпуса мм": spare if spare is None else round(spare, 2)})
    return out


def body_assembly_path():
    """Сборка корпуса: наибольшее пересечение, мм³, пока деталь опускают на место сверху (40 мм)."""
    ch = chassis(); legs = coxa_servos(); ys = yaw_servos(); out = {}
    for n, sv in legs.items():
        out[f"привод {n} в ванну"] = max(inter(sv.translate([0, 0, k]), ch) for k in range(41))
    out["привод плеча в крышку снизу"] = max(inter(ys["L"].translate([0, 0, -k]), lid()) for k in range(41))
    down = U([ch] + list(legs.values())); up = U([lid()] + list(ys.values()))
    out["крышка с приводами плеч на ванну"] = max(inter(up.translate([0, 0, k]), down) for k in range(41))
    return out


def body_plug_space():
    """Место под оба штекера каждого привода ноги в корпусе (7 мм от боковины): ванна, крышка, начинка, мм³."""
    x0, x1, z0, z1 = HP.PLUG; out = {}
    rest = {k: m for k, m in fixed_parts().items() if not k.startswith("coxa_servo")}
    b = boxr(x0 - 0.3, x1 + 0.3, 6.0, 13.0, z0, z1).translate([0, 0, HALF]); both = place(b + b.mirror([0, 1, 0]), COLS_ZD, (0, 0, 0))
    for n in G["mounts"]:
        out[n] = round(inter(_leg_tf(n, both), U(list(rest.values()) + [m for k, m in coxa_servos().items() if k != n])), 2)
    return out


def side_gaps():
    """Свободный ход привода вбок в каждом гнезде (мм на сторону, предел поиска 0,5)."""
    out = {}
    for name, part, cols, t, side, _ in joints():
        if side > 0: continue
        sv = servo_sym()
        for axis in ("y", "x") if part is leg_stand() else ("y",):
            dirs = ((0, 1, 0), (0, -1, 0)) if axis == "y" else ((-1, 0, 0),)
            free = 0.0
            for k in range(1, 11):
                d = 0.05 * k
                if any(inter(part, place(sv.translate([c * d for c in u]), cols, t)) > 0.01 for u in dirs): break
                free = d
            out[f"{name}, {axis}"] = round(free, 2)
    return out


def stand_insertion():
    """Наибольшее пересечение, мм³, пока привод вдвигают в стойку горизонтально (60 → 0 мм, на 0,2 ниже крышки)."""
    sv = servo_at(COLS_ZD, (0, 0, stand_zj() - 0.2))
    return max(inter(leg_stand(), sv.translate([0.5 * k, 0, 0])) for k in range(121))


def plug_space():
    """Место под штекер 1,25 мм и провод с обеих сторон привода: пересечение с деталью, мм³."""
    x0, x1, z0, z1 = HP.PLUG; out = {}
    for name, part, cols, t, side, _ in joints():
        if side > 0: continue
        for sg in (1, -1):
            b = boxr(x0 - 0.3, x1 + 0.3, 6.0, 13.0, z0, z1).translate([0, 0, HALF])
            b = b if sg > 0 else b.mirror([0, 1, 0])
            out[f"{name}, сторона {sg:+d}"] = round(inter(part, place(b, cols, t)), 2)
    return out


def check_stand(verbose=True):
    """Стенд ноги: нога во всех рабочих позах не задевает стенд; в стойке стопа на столе."""
    zj = G["tib"] - G["fem"] * math.sin(math.radians(20))
    st = leg_stand(); hits = 0
    for qf, qk in LEG_POSES:
        for qc in LEG_QC:                       # правило 3: поворот ±20°
            a = leg_assembly("LM", 0, qf, qk)   # стенд — в системе ноги: перенесём ногу в начало
            x, y, yaw = G["mounts"]["LM"]
            parts = [m.translate([-x, -y, 0]).rotate([0, 0, -yaw + qc]).translate([0, 0, zj]) for p_ in a.values() for _, m in p_]
            v = inter(U(parts), st)
            if v > 0.5: hits += 1
    if verbose: print(f"стенд ноги: {hits} столкновений из {len(LEG_POSES) * len(LEG_QC)} поз")
    return hits


def leg_pose_for_drop(dz):
    """Углы бедра и колена (градусы), чтобы стопа осталась на месте при корпусе ниже на dz мм."""
    f, t, r = G["fem"], G["tib"] - G["foot_r"], G["foot_r"]
    rr = G["fem"] * math.cos(math.radians(20)); h = -(G["tib"] - G["fem"] * math.sin(math.radians(20)) - r) + dz
    d = math.hypot(rr, h)
    qf = math.atan2(h, rr) + math.acos((f * f + d * d - t * t) / (2 * f * d))
    qk = -(math.pi - math.acos((f * f + t * t - d * d) / (2 * f * t)))
    return math.degrees(qf), math.degrees(qk)


def mass_report():
    pm = printed_mass(); tot = sum(pm.values()) + sum(PARTS_G.values())
    return {"печать_г": pm, "печать_всего_г": round(sum(pm.values())), "покупное_г": PARTS_G, "всего_г": round(tot)}


def link_masses():
    """Массы звеньев для симуляции (кг): деталь + приводы на этом звене."""
    pm = {k: v / PRINTED[k][1] for k, v in printed_mass().items()}
    sv = 0.020
    return {"coxa": pm["coxa_bracket"] / 1000 + sv, "femur": pm["femur_link"] / 1000 + sv, "tibia": (pm["tibia"] + pm["foot"]) / 1000,
            "ay": pm["yaw_bracket"] / 1000 + sv, "up": pm["upper_arm"] / 1000 + sv, "fore": pm["forearm"] / 1000,
            "hand": pm["fixed_jaw"] / 1000 + sv + 0.001, "jaw": pm["moving_jaw"] / 1000 + 0.0005, "eye": (pm["eye_stalk"] + 5.0) / 1000,
            "total": mass_report()["всего_г"] / 1000}


# ---------------- выгрузка ----------------
def to_tm(m):
    mm = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)


def export_stl(out=None):
    out = out or os.path.join(HERE, "stl"); os.makedirs(out, exist_ok=True)
    for k, (fn, n, mat) in PRINTED.items():
        to_tm(fn()).export(os.path.join(out, f"{k}{'_x' + str(n) if n > 1 else ''}_{mat}.stl"))
    for k, fn in (("fixed_jaw_R", lambda: fixed_jaw(-1)), ("moving_jaw_R", lambda: moving_jaw(-1)), ("eye_stalk_R", lambda: eye_stalk(1).mirror([0, 1, 0])), ("eye_bracket_R", lambda: eye_bracket(-1))):
        to_tm(fn()).export(os.path.join(out, f"{k}_PLA.stl"))
    return out


def export_head(path):
    """Размеры ног и поза «поджато» для походки головы (код/голова/harvey_head/gait.py) — мм и градусы."""
    data = {"cox": G["cox"], "fem": G["fem"], "tib": G["tib"], "foot_r": G["foot_r"], "mounts": G["mounts"],
            "stance_deg": 20.0, "tuck_deg": list(CLAW_TUCK[:3]), "rest_drop": REST_DROP,
            "calib_deg": {"leg": list(CALIB_LEG), "claw": list(CALIB_CLAW), "eye": CALIB_EYE},
            "note": "выгружено из модели/мини/harvey_mini_parts.py (export_head) — не править руками"}
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return path


def export_sim(out):
    """Видимые детали для симуляции: STL на тело (м), в системе тела — как в код/симуляция/мини/harvey_mini.py."""
    os.makedirs(out, exist_ok=True); man = {}
    def put(body, mat, ms):
        m = U(ms)
        if m.is_empty(): return
        tm = to_tm(m); tm.vertices = tm.vertices / 1000.0
        f = f"{body}__{mat}.stl"; tm.export(os.path.join(out, f)); man.setdefault(body, []).append([f, mat])
    fx = fixed_parts()
    put("torso", "grey", [fx["chassis"], fx["lid"], fx["eye_bracket_L"], fx["eye_bracket_R"]])
    put("torso", "servo", [m for k, m in fx.items() if "servo" in k])
    put("torso", "pcb", [m for k, m in fx.items() if k not in ("chassis", "lid", "eye_bracket_L", "eye_bracket_R") and "servo" not in k and "18650" not in k])
    put("torso", "battery", [fx["батарея 2S 18650"]])
    put("leg_coxa", "orange", [coxa_bracket()]); put("leg_coxa", "servo", [femur_servo_coxa()])
    put("leg_femur", "orange", [femur_link()]); put("leg_femur", "servo", [knee_servo_femur()])
    put("leg_tibia", "orange", [tibia()]); put("leg_tibia", "tpu", [foot()])
    for s, sg in (("L", 1), ("R", -1)):
        mir = (lambda m: m) if sg > 0 else (lambda m: m.mirror([0, 1, 0]))
        put(f"{s}_ay", "grey", [mir(yaw_bracket())]); put(f"{s}_ay", "servo", [mir(lift_servo_arm())])
        put(f"{s}_up", "orange", [mir(upper_arm())]); put(f"{s}_up", "servo", [mir(elbow_servo_up())])
        put(f"{s}_fore", "orange", [mir(forearm())])
        put(f"{s}_hand", "servo", [mir(grip_servo_hand())]); put(f"{s}_hand", "tpu", [mir(fixed_jaw(1))])
        put(f"{s}_jaw", "tpu", [mir(moving_jaw(1).translate([0, 0, 0]))])
        put(f"{s}_eye", "orange", [mir(eye_stalk(1))]); put(f"{s}_eye", "screen", [mir(display(1))])
    for k, fn in (("dock_pad", dock_pad), ("dock_tower", dock_tower), ("dock_cover", dock_cover)):
        tm = to_tm(fn()); tm.vertices = tm.vertices / 1000.0; tm.export(os.path.join(out, f"{k}.stl")); man.setdefault("dock", []).append([f"{k}.stl", "grey"])
    json.dump({"bodies": man, "G": G, "GX": GX, "GY": GY, "masses": link_masses(), "belly_y": BELLY_Y, "dock_h": DOCK_H,
               "pogo_top": POGO_TOP, "rest_drop": REST_DROP},
              open(os.path.join(out, "mini_visual.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return out


if __name__ == "__main__":
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass
    fast = "--fast" in sys.argv
    print(json.dumps(mass_report(), ensure_ascii=False, indent=1))
    hits = check(fast)
    check_dock(); check_beacon(); check_stand(); check_calib()
    if not fast:
        print("STL:", export_stl())
        print("для симуляции:", export_sim(os.path.join(HERE, "..", "..", "код", "симуляция", "мини", "assets")))
    print("для головы:", export_head(os.path.join(HERE, "..", "..", "код", "голова", "harvey_head", "mini_geometry.json")))
    print(RULES)
