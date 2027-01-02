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
    a1=50.0, fore=36.0, tipx=24.0,
    mounts={"RF": (45.0, -51.0, -50.0), "RM": (0.0, -44.0, -90.0), "RB": (-42.0, -38.0, -135.0),
            "LF": (45.0, 51.0, 50.0), "LM": (0.0, 44.0, 90.0), "LB": (-42.0, 38.0, 135.0)},
    arm_s={"L": (60.0, 24.0, 0.0), "R": (60.0, -24.0, 0.0)}, arm_cox=27.0,   # ось поворота плеча низко спереди; ось подъёма на 27 мм дальше, как у ноги
    eye={"L": (38.0, 17.0, 28.0), "R": (38.0, -17.0, 28.0)},     # приводы глаз утоплены в крышку на 3 мм, под кожухами
    body=(-50.0, 64.0, -44.0, 44.0, -15.0, 24.0),         # корпус: x, y, z (от осей бедра); крышка 20…24
    disp_d=24.0, disp_t=4.5, stalk=28.0,                  # дисплей 0,71″ круглый: модуль Ø24 × 4,5 мм   ИЗМЕРИТЬ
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
# Ось поворота плеча — z через точку arm_s (привод в ванне, вал вниз), ось подъёма — y звена, на arm_cox дальше.
@functools.lru_cache(None)
def yaw_servo_arm():
    """Привод поворота плеча (для левой клешни): вал вниз, корпус назад — стоит в ванне, как приводы ног."""
    return coxa_servo_leg()


@functools.lru_cache(None)
def shoulder_bracket(s=1):
    """Кронштейн плеча — то же основание, что у ноги; правый — зеркальный."""
    return coxa_bracket() if s > 0 else coxa_bracket().mirror([0, 1, 0])


@functools.lru_cache(None)
def lift_servo_arm():
    return femur_servo_coxa()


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
    arm = slab_y([(0, 0, 8), (13, 0, 5)], -t - HORN_T, -t) + slab_y([(13, 0, 5), (f - 8, zc - 5, 5), (f - 3, zc - 5, 5)], -t - HORN_T, -t)
    hold = slab([(f - 10, -t - HORN_T + 3, 3), (f - 1, -t - HORN_T + 3, 3), (cx - 14.8, GY + 8, 3.6), (cx - 5.8, GY + 8, 3.6)], top, zc)
    rib = hull(boxr(f - 11, f, -t - 0.5, -t, top - 3, top + 0.5), boxr(f - 11, f, -t - 0.5, -t + 3, top, top + 0.5))   # валик в углу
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


# ---------------- глаз: сверху экран, под ним камера; привод наклоняет голову вбок ----------------
CAM_EYE = "L"                    # камера в левом глазу робота: справа повёрнутая Pi задела бы привод средней ноги
RIBBON_L = 60                    # полная длина шлейфа 15↔22, мм, с заходом в разъёмы (есть расчёты 49…78). ИЗМЕРИТЬ: от неё зависят лента и скос кожуха
CAM_PITCH = 15.0                 # камера в голове наклонена вниз: видно губки клешней у стола
EYE_LIM = (-30.0, 0.0)           # наклон глаза: − наружу; внутрь нельзя — головы встречаются уже при 5°
CAM_X, EYE_DZ = 5.9, 18.6        # передняя грань платы камеры от оси диска; центр экрана над объективом
EYE_XD = CAM_X + 5.4             # задняя грань экрана
EYE_XP = EYE_XD + 4.6            # задняя грань чёрной лицевой пластины 1,5 мм
EYE_XB = -1.8                    # задняя стенка головы
VISOR_R, VISOR_A, VISOR_X = (13.6, 14.8), (-52.0, 66.0), (-4.0, 8.0)     # щиток на шейке: радиусы, углы от верха (+ наружу), x


def eye_servo_body(s=1):
    """Привод наклона глаза в системе глаза: вал +x (рабочая качалка спереди), корпус наружу."""
    cols = [(0, -1, 0), (0, 0, -1), (1, 0, 0)]
    return servo_at(cols, (-HALF - HT - 4.0, 0, 0)), cols


def _head(d, x0, x1):
    """Контур головы с отступом d внутрь: сверху круг под экран, снизу прямоугольник под плату камеры."""
    l = G["stalk"]; c = lambda r, y, z: cyl(x1 - x0, r, (x0 + x1) / 2, y, z, "x")
    return hull(c(14.2 - d, 0, l + EYE_DZ), c(3.4 - d, 10.8, l - 7.9), c(3.4 - d, -10.8, l - 7.9))


def _cam_tf(m):
    """Из системы камеры (ось объектива — x, передняя грань платы — x = 0) в систему глаза."""
    return m.rotate([0, CAM_PITCH, 0]).translate([CAM_X, 0, G["stalk"]])


@functools.lru_cache(None)
def eye_camera():
    """Camera Module 3 Wide по чертежу Raspberry Pi RP-008155-DS: плата 25 × 23,862 × 1,12, ось объектива в 14,4 мм от края; разъём шлейфа вниз."""
    m = boxr(-1.12, 0, -12.5, 12.5, -9.46, 14.4) + boxr(0, 4.23, -5.4, 5.4, -5.4, 5.4) + cyl(8.3, 3.5, 4.15, 0, 0, "x")
    return _cam_tf(m + boxr(0, 2.0, -4.45, 4.45, 0, 12.7) + boxr(-3.87, -1.12, -9.8, 9.8, -9.46, -3.75))


def _sector(r, a0, a1, x0, x1):
    t = np.linspace(math.radians(a0), math.radians(a1), 25)
    return U([hull(boxr(x0, x1, -.01, .01, -.01, .01), *[cyl(x1 - x0, .01, (x0 + x1) / 2, r * math.sin(u), r * math.cos(u), "x") for u in p]) for p in zip(t, t[1:])])


@functools.lru_cache(None)
def eye_stalk(s=1):
    """Глаз: диск на качалке, шейка, голова под экран и камеру, щиток над шлейфом. Оба глаза одинаковы (правый — зеркало),
    стойки под камеру есть в обоих. Спереди голова открыта, её закрывает eye_face. Печать — задней стенкой на стол, с поддержкой."""
    _, cols = eye_servo_body(1); t0 = (-HALF - HT - 4.0, 0, 0); l = G["stalk"]
    head = Manifold.batch_hull([_head(1.2, EYE_XB, EYE_XP), _head(0, EYE_XB + 1.4, EYE_XP + 1.5)]) - _head(1.5, EYE_XB + 1.2, 40) - _head(0.7, EYE_XP, 40)
    seat = (_head(1.4, EYE_XB + 1.0, EYE_XD - 0.05) - cyl(40, 9.5, 0, 0, l + EYE_DZ, "x")) ^ boxr(-9, 40, -40, 40, l + 15.0, 99)        # упор экрана над платой камеры
    posts = U([_cam_tf(cyl(12, 2.1, -7.17, y, z, "x")) for y in (10.5, -10.5) for z in (12.4, -0.1)]) ^ _head(1.4, EYE_XB + 0.6, 40)
    x0, x1 = VISOR_X; r0, r1 = VISOR_R
    vis = _sector(r1, *VISOR_A, x0, x1) - _sector(r0, VISOR_A[0] - 5, VISOR_A[1] + 5, x0 + 1.2, x1 + 1) - cyl(40, r0, 0, 0, 0, "x") - boxr(0, 4.2, -8.6, 8.6, 10, 20)
    neck = hull(boxr(-4, -1, -4, 4, -4, 4), boxr(-4, -1, -4, 4, l - 6, l + 8)) + boxr(-4, EYE_XB + 1, -4, 4, l - 9, l + 8)
    pipe = boxr(-1.2, 5.4, -9.8, 9.8, 11.0, l - 9.0) - boxr(0, 4.2, -8.6, 8.6, 0, l)
    horn = HP.hub_pocket() + cyl(20, HP.SCREW_R, 0, 0, 10)
    for x, y in HORN_XY:
        horn += cyl(20, S["m2"] / 2, x, y, 0) + cyl(20, S["m2_head"] / 2, x, y, 1.8 + 10)
    m = disk_on_horn(cols, t0, +1, r=7.0, th=3.0) + neck + vis + pipe + head + seat + posts
    m -= boxr(-0.4, 4.2, -8.6, 8.6, 12.0, l - 7.0)                                             # проход шлейфа и проводов экрана в голову
    for y in (10.5, -10.5):
        for z in (12.4, -0.1): m -= _cam_tf(cyl(5.5, 0.8, -3.9, y, z, "x")) ^ boxr(EYE_XB + 0.7, 40, -40, 40, -99, 99)      # саморезы M2 × 5
    m -= _cam_tf(boxr(-4.1, 0.2, -10.0, 10.0, -9.7, -3.5) + boxr(-1.14, 0.2, -12.62, 12.62, -9.6, 14.5))      # место платы камеры
    return m - place(horn.translate([0, 0, HALF + HT]), cols, t0)


@functools.lru_cache(None)
def eye_face(cam=True):
    """Чёрная лицевая пластина 1,5 мм: окно экрана и раструб объектива (102° × 67°); у глаза без камеры вместо него глухая ямка. Держится на скотче по кромке."""
    l = G["stalk"]; m = _head(0.8, EYE_XP, EYE_XP + 1.5) - cyl(9, G["disp_d"] / 2 - 2, EYE_XP, 0, l + EYE_DZ, "x")
    z = l - 2.9; bell = Manifold.cylinder(1.6, 4.3, 7.0, SEG_).rotate([0, 90, 0]).translate([EYE_XP - 0.05, 0, z])
    return m - bell if cam else m - bell.translate([1.0, 0, 0])


SEG_ = 96


@functools.lru_cache(None)
def display(s=1):
    return cyl(G["disp_t"], G["disp_d"] / 2, EYE_XD + G["disp_t"] / 2, 0, G["stalk"] + EYE_DZ, "x")


def _ribbon_grid():
    return np.load(os.path.join(HERE, "шлейф глаза.npz"))[f"L{RIBBON_L}"].astype(float) + np.array(G["eye"][CAM_EYE])


@functools.lru_cache(None)
def eye_ribbon(q=0, th=0.3):
    """Шлейф камеры (расчёт тонкой ленты) при наклоне глаза q = 0, −5 … −30°, в системе корпуса."""
    X = _ribbon_grid()[int(round(-q / 5))]; n = np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1)); n /= np.linalg.norm(n, axis=-1)[..., None]
    a, b = X + n * th / 2, X - n * th / 2
    return U([Manifold.hull_points(np.concatenate([k[i:i + 2, j:j + 2].reshape(-1, 3) for k in (a, b)])) for i in range(X.shape[0] - 1) for j in range(X.shape[1] - 1)])


# ---------------- корпус ----------------
SOCKETS = {**G["mounts"], "AL": (*G["arm_s"]["L"][:2], 0.0), "AR": (*G["arm_s"]["R"][:2], 0.0)}     # гнёзда ванны: шесть ног и два плеча


def _leg_tf(n, m):
    x, y, yaw = SOCKETS[n]
    return m.rotate([0, 0, yaw]).translate([x, y, 0])


def coxa_servos():
    return {n: _leg_tf(n, coxa_servo_leg()) for n in G["mounts"]}


def yaw_servos():
    return {k: yaw_servo_arm().translate(list(p)) for k, p in G["arm_s"].items()}


def eye_servos():
    b, _ = eye_servo_body(1)
    return {"L": b.translate(list(G["eye"]["L"])), "R": b.mirror([0, 1, 0]).translate(list(G["eye"]["R"]))}


TAIL = (-66.0, 25.0)            # выступ корпуса сзади под преобразователь 6 В: до x, полуширина
DECK_Z = (8.0, 10.0)            # полка над аккумуляторами: держит их сверху и несёт Pi
DECK_POSTS = ((17.0, 26.0), (17.0, -26.0), (-17.0, 26.0), (-17.0, -26.0))     # стойки полки: мимо банок, приводов и штекеров ног
TIE_SLOTS = tuple((sx * 17.0, sy * y) for sx in (1, -1) for sy in (1, -1) for y in (16.6, 23.2))
PI_Z, PI_HOLES = 12.0, tuple((x, y) for x in (29.0, -29.0) for y in (11.5, -11.5))      # низ платы; отверстия по чертежу Raspberry Pi


PI_TURN = (6.0, 0.0, 9.0)       # Pi повёрнута на 6° и сдвинута на 9 мм влево: её разъём смотрит под левый глаз, шлейф идёт вниз без складки


def pi_tf(m):
    return m.rotate([0, 0, PI_TURN[0]]).translate([PI_TURN[1], PI_TURN[2], 0])


@functools.lru_cache(None)
def electronics():
    """Платы настоящих размеров (мм, в системе корпуса). Источники: чертежи Raspberry Pi и Waveshare, страницы Hobbywing и Pololu,
    карточки продавцов (BMS, заряд, Mini560). «ПРЕДВ.» — модель ещё не утверждена, перед печатью измерить."""
    e = {}
    e["батарея 2S 18650"] = cyl(65, 9.3, 0, -9.4, -3.5, "x") + cyl(65, 9.3, 0, 9.4, -3.5, "x") + boxr(-34.5, 34.5, -14, 14, -8, 1)     # банки и приваренные выводы
    t = PI_Z + 1.4                                    # Pi: разъём камеры к +x, USB и HDMI к −y; без гребёнки — провода паять
    e["Pi Zero 2 W"] = pi_tf(boxr(-32.5, 32.5, -15, 15, PI_Z, t) + boxr(-31, 31, -12, 14, t, t + 1.5) + boxr(-25.8, -14.4, -15.5, -7.5, t, t + 3.4)
                        + boxr(4.9, 12.9, -16, -10, t, t + 3.0) + boxr(17.5, 25.5, -16, -10, t, t + 3.0) + boxr(29, 32.5, -8.5, 8.5, t, t + 1.5))
    e["USB Pi — RP2350"] = pi_tf(boxr(4, 14, -25, -16.1, PI_Z - 0.4, PI_Z + 6.1))                               # угловой штекер в разъём OTG (x = 8,9)
    e["DC-DC 6 В Hobbywing 10 А, ПРЕДВ."] = boxr(-61.3, -48.8, -22.8, 20.3, -12.7, 19.6)             # сзади и слева щели 2,7 мм под провода задних датчиков
    e["плата шин 30 × 32, ПРЕДВ."] = boxr(-40.8, -35.0, -15, 15, -12.8, 19.2)
    e["RP2350-Zero"] = boxr(-43.0, -42.0, -9, 9, -12.8, 10.7) + boxr(-46.2, -43.0, -7, 7, -12.8, 10.7)                                    # стоит в пазах, USB-C вверх
    e["штекер USB-C угловой"] = boxr(-47.9, -41.3, -6, 6, 10.8, 19.2)
    e["BMS HX-2S-D20, ПРЕДВ."] = boxr(-23, 22.8, 19.3, 22.8, -12.8, 7.6)
    e["заряд IP2326, ПРЕДВ."] = boxr(-15.5, 15.5, -23.3, -19.0, -12.8, 7.2)
    e["DC-DC 5 В Pololu S13V30F5, ПРЕДВ."] = boxr(35.5, 45.2, -11.45, 11.45, -12.8, 10.1)               # карман между приводами плеч
    e["динамик Ø20"] = cyl(4.0, 10.0, *SPK, 18.0)
    e.update({n: _lid_part(n) for n in UNDER_LID})
    e["выключатель нагрузки Pololu 2815"] = boxr(45.7, 50.7, -10.5, 10.5, -12.8, 11.2)
    e["INA226, ПРЕДВ."] = boxr(22.0, 26.0, -40.8, -21.4, -12.6, 5.4)               # плата CJMCU-226 18 × 19,4
    e["XT30"] = boxr(-48, -42, -21.3, -10.9, -12.9, 13)
    e["предохранитель мини"] = boxr(-48, -42, 12.4, 21.3, -12.9, 9)
    e["конденсатор 1"] = cyl(16.0, 4.0, 0.0, -21.9, 12.1, "x"); e["конденсатор 2"] = cyl(16.0, 4.0, 30.1, -28.9, 11.5, "x")
    e["конденсатор 3"] = cyl(12.0, 4.0, 27.0, 33.0, 12.1, "x")
    return e


EDGE_Z, EDGE_TILT, SIDE_TILT = -14.5, 23.5, 16.0     # низ платы, наклон луча вниз: вперёд и назад 2,3 : 1, вбок 3,5 : 1
SIDE_IN = 3.6                    # боковые датчики утоплены в стенку: снаружи их задевает средняя нога


# два передних — по оси робота друг над другом, утоплены между приводами плеч: кронштейны плеч ходят перед ними.
# (низ платы z, наклон луча вниз, x задней грани внизу). Нижний стоит торчком, верхний лежит.
FRONT_EDGE = ((EDGE_Z, EDGE_TILT, 53.0), (4.2, 30.0, 52.2))


# два угловых — над передними ногами, смотрят наружу: к краю, который подходит наискосок. Стоят на приливах носов кожухов глаз.
# (x, y, низ платы z, разворот наружу, наклон луча вниз)
CORNER = (57.0, 45.0, 28.0, 20.0, 38.0)
N_EDGE = 8                       # FL, FR, BL, BR, L, R, CL, CR


def _tilt(i): return CORNER[4] if i > 5 else SIDE_TILT if i > 3 else EDGE_TILT if i > 1 else FRONT_EDGE[i][1]
def _edge_z(i): return CORNER[2] if i > 5 else FRONT_EDGE[i][0] if i < 2 else EDGE_Z


def _stand_up(m, i):
    """Нижняя передняя плата повёрнута на 90° в своей плоскости: длинная сторона вверх."""
    return m.translate([0, 0, -6.35]).rotate([90, 0, 0]).translate([0, 0, 8.9]) if i == 0 else m


def _edge_places():
    """Переводы из системы датчика (x — наружу от стенки) в корпус."""
    x0, x1, y0, y1, z0, z1 = G["body"]
    out = [(lambda m, x=x: m.translate([x, 0, 0])) for _, _, x in FRONT_EDGE]
    out += [(lambda m, y=y: m.rotate([0, 0, 180]).translate([TAIL[0], y, 0])) for y in (10.0, -10.0)]
    out += [lambda m: m.rotate([0, 0, 90]).translate([-20.5, y1 - SIDE_IN, 0]), lambda m: m.rotate([0, 0, -90]).translate([-20.5, y0 + SIDE_IN, 0])]
    return out + [(lambda m, sg=sg: m.rotate([0, 0, sg * CORNER[3]]).translate([CORNER[0], sg * CORNER[1], 0])) for sg in (1, -1)]


def _edge_tf(m, i):
    """Из системы платы (x — наружу, низ платы z = 0) в корпус."""
    t = _tilt(i); return _edge_places()[i](_stand_up(m, i).rotate([0, t, 0]).translate([0.3, 0, _edge_z(i) + 2.3 * math.sin(math.radians(t))]))


def _edge_board(i, grow=0.0, out=0.0):
    """Плата Pololu 3692 (12,7 × 17,8 × 2,3 по чертежу 0J1194), нижний край у стенки."""
    return _edge_tf(boxr(0, 2.3 + out, -8.9 - grow, 8.9 + grow, -grow, 12.7 + grow), i)


def edge_sensors():
    """8 датчиков VL53L4CD с наклоном луча: 2 вперёд, 2 назад, по 1 в стороны, 2 над передними ногами."""
    return [_edge_board(i) for i in range(N_EDGE)]


def edge_beam(i, far=60.0):
    """Конус зрения датчика 18° от середины платы."""
    a = math.tan(math.radians(9)); return _edge_tf(Manifold.cylinder(far, 1.0, 1.0 + far * a, 32).rotate([0, 90, 0]).translate([2.4, 0, 6.35]), i)


def edge_mounts():
    """(клинья под платы и карманы боковых, вырезы: сами платы, отверстия саморезов M2 и проводов)."""
    add, cut = Manifold(), Manifold(); z0 = G["body"][4]; pl = _edge_places()[:6]          # угловые — на носах кожухов: corner_wing
    for i, f in enumerate(pl):
        t = _tilt(i); hw, tall = (6.35, 17.8) if i == 0 else (8.9, 12.7); top = _edge_z(i) + tall * math.cos(math.radians(t))
        if i < 2:                                                                  # перегородка 2 мм за платой до ложементов плеч; снаружи ниша
            add += (_edge_tf(boxr(-2.0, 0.0, -30, 30, -6, 20), 1) ^ boxr(51.2, 64, -12.7, 12.7, 2.2, 16.0)) if i else (_edge_tf(boxr(-2.0, 0.0, -6, 30, -30, 30), 0) ^ boxr(51.2, 64, -12.7, 12.7, z0, 3.4))
            if i: add += boxr(51.2, 61.0, -12.7, 12.7, 1.9, 3.9) ^ _edge_tf(boxr(-30, 30, -30, 30, -3, 30), 1)
        elif i > 3: add += f(boxr(-2.2, SIDE_IN, -10.4, 10.4, z0, top + 1.5))
        else: add += f(boxr(-0.5, 8.0, -hw, hw, z0, top)) - _edge_board(i, 20.0, 30.0)        # клин: всё, что позади платы
        cut += _edge_board(i, 0.15, 12.0)
        for y in (6.4, -6.4): cut += _edge_tf(cyl(8, 0.8, -1.9, y, 2.5, "x"), i)                          # отверстия платы — у нижнего края
        cut += _edge_tf(boxr(-2.0, 1, -8.0, 8.0, 10.2, 12.9) + cyl(14, 1.6, -5, 0, 10.5, "x"), i)    # пайка выводов у верхнего края и провод внутрь
    return add, cut


def corner_wire():
    """Ход жгута углового датчика: от пайки за платой вниз сквозь прилив и крышку."""
    a = _edge_tf(cyl(0.2, 1.7, -3.4, 0, 11.0, "x"), 6)
    return hull(a, cyl(0.2, 1.7, *CORNER_HOLE, 23.0)) + cyl(8.0, 1.7, *CORNER_HOLE, 21.0)


CORNER_HOLE = (52.5, 38.5)       # отверстие в крышке: под ним до дна свободно


def corner_wing():
    """(прилив левого носа под угловую плату, вырезы): печатается вместе с носом, широким низом на столе."""
    z1 = G["body"][5]; cut = _edge_board(6, 0.15, 30.0) + corner_wire() + _edge_tf(boxr(-3.0, 1, -8.0, 8.0, 10.0, 12.9), 6)
    add = hull(boxr(49.0, 57.0, 29.0, 43.2, z1, z1 + 0.6), _edge_tf(boxr(-2.0, 0.2, -9.2, 9.2, -0.9, 12.7), 6))
    for y in (6.4, -6.4): cut += _edge_tf(cyl(8, 0.8, -1.9, y, 2.5, "x"), 6)
    return add, cut


def front_niche():
    """Ниша в передней стенке перед датчиками: открыта вперёд, сверху остаётся перемычка под крышкой."""
    return boxr(50, 80, -11.9, 11.9, G["body"][4] - 1, 15.5)


# ИК-приёмники маяка TSOP38238 (документы/TSOP382 — даташит Vishay.pdf: корпус 5,0 × 6,95 × 4,8 мм, приём ±45°)
# снаружи передней стенки. Боковые — по бокам от камеры, развёрнуты наружу на ±30°: прямо по курсу маяк видят оба,
# сбоку — один. Центральный — под объективом камеры, смотрит вперёд: по нему видно, по какую сторону оси станции корпус.
IR_Y, IR_Z, IR_SPLAY, IR_HALF = 24.0, 20.25, 30.0, 45.0     # боковые — на передней кромке крышки, над приводами плеч
IR_C_Z = 17.3                    # центральный: над объективом — под ним передние датчики края, сбоку они закрыли бы ему обзор


def ir_receivers():
    x1 = G["body"][1]
    out = []
    for sg in (1, -1):
        m = boxr(0, 4.8, -2.5, 2.5, -3.475, 3.475).rotate([0, 0, sg * IR_SPLAY]).translate([x1 + 2.0, sg * IR_Y, IR_Z])   # 2 мм от стенки: развёрнутый корпус не врезается в неё
        out.append(m)
    out.append(boxr(x1 + 2.0, x1 + 6.8, -2.5, 2.5, IR_C_Z - 3.475, IR_C_Z + 3.475))
    return out


def ir_leads():
    """Три провода Ø1,8 в жгуте от отверстия в стенке до выводов приёмника, снаружи."""
    x1 = G["body"][1]
    return [rod((x1 - 2.0, sg * 19.0, 18.4), (x1 + 1.4, sg * 21.0, 18.4), 0.9) for sg in (1, -1)] + [rod((x1 - 0.5, 0, IR_C_Z), (x1 + 1.0, 0, IR_C_Z), 0.9)]


def ir_axis(sg):
    """(точка — середина линзы, направление приёма) приёмника слева (sg = 1), по центру (0) или справа (−1)."""
    a = math.radians(sg * IR_SPLAY)
    x1 = G["body"][1]
    z = IR_C_Z if sg == 0 else IR_Z
    return (x1 + 2.0 + 4.8 * math.cos(a), sg * IR_Y + 4.8 * math.sin(a), z), (math.cos(a), math.sin(a), 0.0)


BELLY_Y = (16.0, -16.0)          # середины контактных пластин на дне
LID_SCREWS = ((-46.5, 24.8), (-46.5, -24.8), (-20.5, 40.5), (-20.5, -40.5), (60.0, 11.6), (60.0, -11.6))   # винты крышки M2 во вставки ванны — там, где нет приводов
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
# ступенька у основания перегородки: передние датчики края стоят на оси и саму перегородку 1,5 мм видят ненадёжно
# (сдвиг на 1–2 мм — и луч идёт мимо до башенки). Ступенька начинается там же, верх ниже отверстий светодиодов.
STEP = (FIN[0], DOCK_X0, 15.0, 9.0)          # x от … до, половина ширины, высота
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
    body += boxr(STEP[0], STEP[1] + 0.1, -STEP[2], STEP[2], 0, STEP[3]) - boxr(STEP[0] - 1, STEP[1] + 1, -5, 5, 2.0, 8.0)   # внутри канал проводов контактов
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


THIN = 9.0          # сечение стенки, мм²: меньше — ломкий обрезок
FLOOR_SEAT = 2.2    # головки M2 × 6 утоплены в дно: кронштейн ноги проходит под ним
CRADLE_Z = 4.0      # верх ложемента привода ноги: ниже разъёмов (они на z 5,2…8,5)
WIN_Y = 15.0        # вырез стенки до верха: штекер торчит до 10 мм от середины привода, дальше изгиб провода


def leg_drop():
    """Место, которое привод ноги проходит при установке сверху (в системе ноги), с зазором посадки."""
    a, b = X0 - FIT, X1 + FIT
    m = boxr(a, b, -6.0 - FIT, 6.0 + FIT, -HALF, 40) + boxr(a, b, -HP.RIB_Y - FIT, HP.RIB_Y + FIT, -HALF + PAD_D, 40)
    return m + cyl(60, S["horn_D"] / 2 + 0.6, 0, 0, 0)


def body_slab(z0, z1, inset=0.0, r=8.0, ch=0.6):
    x0, x1, y0, y1, _, _ = G["body"]; d = r
    return slab([(x, y, r - inset) for x in (x0 + d, x1 - d) for y in (y0 + d, y1 - d)], z0, z1, ch)


def tail_slab(z0, z1, inset=0.0, ch=0.6):
    """Выступ сзади: отсек преобразователя 6 В между задними ногами."""
    x, w = TAIL
    return slab([(x + 3, w - 3, 3 - inset), (x + 3, 3 - w, 3 - inset), (-42.0, w - 3, 3 - inset), (-42.0, 3 - w, 3 - inset)], z0, z1, ch)


SPK = (-17.0, 12.4)              # динамик Ø20 под крышкой
TOUCH_SKIN = 1.5                # пластик над сенсорной кнопкой
# мелочь на двустороннем скотче под крышкой: x, y угла, размеры x, y, толщина. Размеры модулей — по карточкам, перед печатью измерить
UNDER_LID = {"кнопка 1": (-43.3, 13.25, 15, 11, 3), "кнопка 2": (-43.3, 0.75, 15, 11, 3), "кнопка 3": (-43.3, -11.75, 15, 11, 3), "кнопка 4": (-43.3, -24.25, 15, 11, 3),
             "микрофон левый": (-38.3, 26.3, 14, 14, 3), "микрофон правый": (-38.3, -40.3, 14, 14, 3), "IMU BMI270, ПРЕДВ.": (-26.0, -25.0, 20, 15, 2.6),
             "магнитометр BMM150": (29.6, -37.0, 21, 26, 4), "усилитель MAX98357A": (27.5, -9.2, 20, 18, 3.3), "движок питания SS12D00": (-13.0, -39.0, 4, 9, 4)}

BEFORE_SERVOS = {}                # что ставится до приводов: имя → (сдвиг x, сдвиг y, высота z)


def _lid_part(n):
    """Модуль под крышкой; кнопки и движок утоплены в карман, остальные прижаты к низу крышки."""
    x, y, a, b, h = UNDER_LID[n]; up = G["body"][5] - 4.0 - 0.1
    if n.startswith("кнопка"): up = G["body"][5] - TOUCH_SKIN - 0.1
    if n.startswith("движок"): up = G["body"][5] - 1.3
    return boxr(x, x + a, y, y + b, up - h, up)


def lid_seats():
    """(бортики 1,2 мм вокруг модулей, вырезы: карманы кнопок и движка, отверстия микрофонов)."""
    lo = G["body"][5] - 4.0; z1 = lo + 4.0; add, cut = Manifold(), Manifold()
    for n, (x, y, a, b, h) in UNDER_LID.items():
        g = 0.25; cx, cy = x + a / 2, y + b / 2
        if n.startswith("кнопка"):
            cut += boxr(x - g, x + a + g, y - g, y + b + g, lo - 1, z1 - TOUCH_SKIN)
        elif n.startswith("движок"):                                       # рычажок 2 мм ходит на 2 мм вдоль y
            cut += boxr(x - g, x + a + g, y - g, y + b + g, lo - 3, z1 - 1.2) + boxr(cx - 1.1, cx + 1.1, cy - 2.4, cy + 2.4, lo, z1 + 1)
        else:
            r = boxr(x - g - 1.2, x + a + g + 1.2, y - g - 1.2, y + b + g + 1.2, lo - 2.0, lo + 0.01) - boxr(x - g, x + a + g, y - g, y + b + g, lo - 3, lo + 1)
            add += r - boxr(cx - a / 4, cx + a / 4, y - 9, y + b + 9, lo - 3, lo)          # проходы проводов
            if n.startswith("микрофон"): cut += cyl(10, 1.0, cx, cy, z1)
    return add, cut


def deck_bosses():
    """Стойки полки от дна: Ø6, сверху отверстие под вставку M2 × 3."""
    z0 = G["body"][4] + G["wall"]; m = Manifold()
    for x, y in DECK_POSTS:
        m += cyl(DECK_Z[0] - z0 + 0.01, 3.0, x, y, (DECK_Z[0] + z0) / 2 - 0.005)
    for x, y in DECK_POSTS:                           # вставка M2 × 3
        m -= cyl(5.0, 1.6, x, y, DECK_Z[0] - 2.5 + 0.01)
    return m


def vents(z0, z1, rows):
    """Щели 2 мм для воздуха: rows — (x от, x до, y)."""
    return U([slab([(a + 1, y, 1.0), (b - 1, y, 1.0)], z0, z1, 0.01) for a, b, y in rows])


PI_XY = tuple(tuple(pi_tf(cyl(1, 1, x, y, 0)).bounding_box()[k] + 1 for k in (0, 1)) for x, y in PI_HOLES)


@functools.lru_cache(None)
def deck():
    """Полка над аккумуляторами: 4 × M2 × 6 в стойки дна. Прижимает банки через мягкую прокладку и несёт Pi на 4 стойках
    (винты M2,5 × 5 снизу не выходят — банки целы). Снял полку — аккумуляторы свободны. Печать — плоской стороной на стол."""
    a, b = DECK_Z
    m = slab([(x, y, 3.0) for x in (30.0, -30.0) for y in (12.5, -12.5)], a, b, 0.4) + slab([(*p, 3.2) for p in PI_XY], a, b, 0.4)
    for sx in (1, -1):
        m += slab([(sx * 17.0, 26.0, 3.8), (sx * 17.0, -26.0, 3.8)], a, b, 0.4)
    for x, y in PI_XY:
        m += cyl(PI_Z - b + 0.01, 2.9, x, y, (PI_Z + b) / 2 - 0.005)
    for x, y in PI_XY:
        m -= cyl(3.5, 1.05, x, y, PI_Z - 1.74)                       # глухое: до банок остаётся 0,7 мм пластика
    for x, y in DECK_POSTS:                                           # головки утоплены на 0,7: над двумя из них лежит край Pi
        m -= cyl(10, 1.15, x, y, b) + cyl(5, S["m2_head"] / 2, x, y, b - 0.7 + 2.5)
    for x, y in TIE_SLOTS:                                            # стяжка 2,5 мм вокруг лапы держит жгуты в стороне от дисков приводов
        m -= boxr(x - 1.6, x + 1.6, y - 0.75, y + 0.75, a - 1, b + 1)
    for y in (-6.0, 0.0, 6.0):                                        # воздух от банок и к Pi
        m -= slab([(-22.0, y, 2.0), (22.0, y, 2.0)], a - 1, b + 1, 0.01)
    return m


@functools.lru_cache(None)
def chassis():
    """Корпус-ванна: дно, стенки со скруглёнными углами, шесть низких ложементов под приводы ног. Привод ставится
    сверху, 4 × M2 × 6 снизу в рёбра; выше ложемента стенка вырезана — туда входят штекеры, оттуда провод
    идёт к бедру. Печать — дном на стол, без поддержек. Сверху — крышка (lid)."""
    x0, x1, y0, y1, z0, z1 = G["body"]; w = G["wall"]; top = z1 - 4.0
    m = body_slab(z0, top) - body_slab(z0 + w, top + 5, w, ch=0.01)
    cr = boxr(X0 - FIT - w, X1, -HP.RIB_Y - FIT - w, HP.RIB_Y + FIT + w, z0 + w - 0.01, CRADLE_Z)
    for n in SOCKETS:
        m += _leg_tf(n, cr)
    m = m ^ body_slab(z0, top)                       # ложементы не выходят за габарит ванны
    for n in ("LF", "RF", "AL", "AR"):               # передние приводы стоят снаружи борта: ушко дна под четвёртый винт
        ear = hull(*[_leg_tf(n, cyl(CRADLE_Z - z0, 3.6, x, y, (CRADLE_Z + z0) / 2)) for x in S["holes_x"][:2] for y in (S["holes_y"], -S["holes_y"])])
        m += ear
    m += tail_slab(z0, top) - body_slab(z0 - 1, top + 1)
    m -= tail_slab(z0 + w, top + 5, w, 0.01) ^ boxr(-70, -47.0, -40, 40, z0 + w, 40)         # отсек выступа открыт внутрь ванны
    m -= boxr(-35.0, 35.0, -19.0, 19.0, -3.5, 40) ^ body_slab(z0 + w, 40, w, ch=0.01)     # банки опускаются сверху мимо углов ложементов
    m += deck_bosses()
    for n in SOCKETS:
        m -= _leg_tf(n, leg_drop() + boxr(-9.0, 30, -WIN_Y, WIN_Y, CRADLE_Z, 40))
        for x, y in RIB_XY:                           # винты снизу, в рабочий торец привода поворота
            m -= _leg_tf(n, cyl(20, S["m2"] / 2, x, -y, -HALF) + cyl(DRIVER, S["m2_head"] / 2, x, -y, z0 + FLOOR_SEAT - DRIVER / 2))
    f = z0 + w - 0.01
    for sg in (1, -1):                                # пазы под RP2350: стоит сзади
        rp = boxr(-47.2, -41.3, 7.6, 10.8, f, 4.0) - boxr(-43.2, -41.8, 0, 9.25, f + 0.1, 40) - boxr(-50, -40, 0, 7.6, 0, 40)
        m += rp if sg > 0 else rp.mirror([0, 1, 0])
    for sg in (1, -1):
        m -= boxr(40, 70, min(sg * 26, sg * 50), max(sg * 26, sg * 50), CRADLE_Z, 40)     # передние углы открыты: там два привода рядом
        m -= cyl(66, 9.8, 0, sg * 9.4, -3.5, "x") ^ boxr(-40, 40, -30, 30, z0 + w, 40)      # место банок 18650 с зазором 0,5
    m -= front_sweeps()                               # спереди ходят основания передних ног и плеч
    for z, low in ((0.0, z0 + w), (10.0, CRADLE_Z)):    # обрезки стенок тоньше печатаемого и узкие столбики — убрать
        for c in m.slice(z).decompose():
            if c.area() < THIN:
                m -= Manifold.extrude(c.offset(0.05), 60).translate([0, 0, low])
    for x, y in LID_SCREWS:                           # стойки Ø6 с отверстием под латунную вставку M2 × 3 (Ø3,2), снизу скос к стенке
        wx = (x0 + 1, y) if x < x0 + 9 else (x1 - 1, y) if x > x1 - 9 else (x, math.copysign(y1 - 1, y))
        gh = 7.0 if x < -40 or x > 50 else 14.0      # сзади под стойкой штекер ноги, спереди под ней заводится BMI270
        m += hull(cyl(min(8.0, gh), 3.0, x, y, top - min(8.0, gh) / 2), cyl(gh, 0.8, wx[0], wx[1], top - gh / 2)) ^ body_slab(z0, top)
    for x, y in LID_SCREWS:
        m -= cyl(5, 1.6, x, y, top - 2.0)
    # контакты зарядки: две латунные пластины 40 × 12 мм на дне (в пазах 0,8 мм), «+» слева, «−» справа
    for y in BELLY_Y:
        m -= boxr(-20, 20, y - 6, y + 6, z0 - 1, z0 + 0.8)
    m -= vents(z0 - 1, z0 + w + 1, [(-60, -50, y) for y in (-12.0, -6.0, 0.0, 6.0, 12.0)] + [(-46, -37, y) for y in (-13.0, 13.0)] + [(38, 48, y) for y in (-9.0, -4.5, 0.0, 4.5, 9.0)])
    for y in (9.0, -9.0):                             # провода задних и боковых датчиков; у передних отверстия — в edge_mounts
        m -= cyl(8, 2.0, TAIL[0], y, 1.0, "x")
    m -= cyl(8, 1.6, x1, 0, IR_C_Z, "x")
    for y in (y1, y0):
        m -= cyl(8, 2.0, -20.5, y, 1.0, "y")
    for y in BELLY_Y:                                 # провод 20 AWG к каждой контактной пластине
        m -= cyl(8, 1.3, 24.5 - 6.0, math.copysign(19.8, y), z0 + 1)
    m -= front_niche() - boxr(0, 99, -99, 99, 0, 99).mirror([1, 0, 0])
    add, cut = edge_mounts(); m = m + (add - U([_leg_tf(n, boxr(X0 - 0.5, X1 + 0.5, -HP.RIB_Y - 0.5, HP.RIB_Y + 0.5, z0, 40)) for n in SOCKETS])) - cut
    m += boxr(x1 - w, x1, -13.0, 13.0, 16.4, top) - cyl(8, 1.6, x1, 0, IR_C_Z, "x")            # перемычка над нишей датчиков
    for n in ("AL", "AR"): m -= _leg_tf(n, leg_drop())                    # приводы плеч опускаются сверху мимо стоек и перегородки
    return U([p for p in m.decompose() if p.volume() > 50.0])      # без отрезанных вырезами крошек

COXA_GAP = 1.0      # зазор корпуса до качающегося основания передней ноги


@functools.lru_cache(None)
def coxa_sweep(n):
    """Место, которое основание ноги или плеча (кронштейн, привод, винты) занимает на всём повороте, с зазором."""
    base = coxa_bracket() + femur_servo_coxa() + place(joint_screws(-1, 8.0), COLS_YB, (G["cox"], 0, 0))
    x, y, yaw = SOCKETS[n]; out = []; z = -24.0
    if n == "AR": return coxa_sweep("AL").mirror([0, 1, 0])
    arms = U([base.rotate([0, 0, yaw + q]) for q in (range(-12, 33, 4) if n == "AL" else range(-20, 21, 4))]).translate([x, y, 0])
    while z < 18.0:
        pr = (arms ^ boxr(-150, 150, -150, 150, z, z + 2.0)).project().offset(COXA_GAP)
        out.append(Manifold.extrude(pr, 2.0 + 2 * COXA_GAP).translate([0, 0, z - COXA_GAP])); z += 2.0
    return U([m for m in out if not m.is_empty()])


@functools.lru_cache(None)
def front_sweeps():
    return U([coxa_sweep(n) for n in ("LF", "RF", "AL", "AR")])


SKIRT_Z, SKIRT_T = 10.6, 1.6      # юбка крышки закрывает проёмы стенок над приводами ног; ниже выходят штекеры и провода ног


@functools.lru_cache(None)
def lid_skirt():
    """Юбка по краю крышки: закрывает вырезы стенок у приводов. Опускается вместе с крышкой, поэтому под каждой деталью ванны вырез сквозной вниз."""
    _, _, _, _, _, z1 = G["body"]; lo = z1 - 4.0; g = 0.5
    m = body_slab(SKIRT_Z, lo + 0.01, ch=0.01) - body_slab(SKIRT_Z - 1, lo + 1, SKIRT_T, ch=0.01)
    for n in SOCKETS:
        sv = _leg_tf(n, coxa_servo_leg())
        for a, b in ((SKIRT_Z, 12.0), (12.0, HALF), (HALF, lo)):             # по слоям: ребро, корпус, диск
            pr = (sv ^ boxr(-90, 90, -90, 90, a, b)).project().offset(g)
            m -= Manifold.extrude(pr, b + g - SKIRT_Z + 1).translate([0, 0, SKIRT_Z - 1])
    m -= Manifold.extrude((chassis() ^ boxr(-90, 90, -90, 90, SKIRT_Z - 0.5, lo)).project().offset(0.4), 40).translate([0, 0, SKIRT_Z - 1])
    m -= front_sweeps()
    m -= boxr(-60, -40, -TAIL[1], TAIL[1], 0, 40)                  # сзади внутренний проход в выступ
    return U([p for p in m.decompose() if p.volume() > 15.0 and p.bounding_box()[5] > lo - 0.1])


def grow_box(p, g, top):
    """Контур детали p ниже top с запасом g (столбом по высоте)."""
    b = p.bounding_box(); z = [max(b[2], 8.0), min(b[5], top)]
    if z[1] <= z[0]: return Manifold()
    return Manifold.extrude((p ^ boxr(-99, 99, -99, 99, *z)).project().offset(g), z[1] - z[0] + g).translate([0, 0, z[0] - 0.01])


def grow_wall():
    z1 = G["body"][5]
    return body_slab(8, z1 - 4.0, -2.0, ch=0.01) - body_slab(7, z1, G["wall"] + 0.4, ch=0.01) - boxr(-80, -46, -TAIL[1], TAIL[1], 0, 40) - boxr(60, 90, -35, 35, 0, 40)


@functools.lru_cache(None)
def lid():
    """Крышка 4 мм на винтах M2 в стойки ванны. В ней гнёзда приводов глаз (сверху их держат кожухи на винтах
    снизу), проёмы шлейфа и проводов экранов, гнёзда боковых ИК-приёмников, решётка динамика. Печать — верхом на стол."""
    x0, x1, y0, y1, z0, z1 = G["body"]
    m = body_slab(z1 - 4.0, z1) + tail_slab(z1 - 4.0, z1)
    m += lid_skirt()
    rims, cuts = lid_seats(); add = rims + cyl(2.0, 11.6, *SPK, z1 - 5.0) - cyl(3.0, 10.2, *SPK, z1 - 5.0) + ir_holders()     # бортики модулей и динамика Ø20
    under = list(coxa_servos().values()) + list(yaw_servos().values()) + [_lid_part(n) for n in UNDER_LID] + [cyl(9, 3.0, x, y, z1 - 8.5) for x, y in LID_SCREWS]
    for p in under: add -= grow_box(p, 0.35, z1 - 4.0)                       # бортики не задевают соседей и то, что под крышкой
    m += U([p for p in (add - grow_wall()).decompose() if p.volume() > 3.0])
    m -= eye_openings() + cover_screws()
    for i in range(-2, 3):
        for j in range(-2, 3):
            m -= cyl(10, 0.9, SPK[0] + 3.2 * i, SPK[1] + 3.2 * j, z1)
    m -= vents(z1 - 6, z1 + 1, [(-60, -50, y) for y in (-12.0, -6.0, 0.0, 6.0, 12.0)]  + [(-26, -7, y) for y in (-7.0, -3.0)])
    m -= cuts + corner_wire() + corner_wire().mirror([0, 1, 0])
    for x, y in LID_SCREWS:                                                    # головки M2 утоплены: над ними ходит кронштейн плеча
        m -= cyl(10, 1.15, x, y, z1) + cyl(4.4, S["m2_head"] / 2, x, y, z1)
    return m


# ---------------- кожухи глаз ----------------
NOSE_K = 0.92                    # уклон скоса: 0,92 ≈ 43°
NOSE_GAP = 1.1                   # просвет от шлейфа до стенки
COVER_T = 1.2
COWL_SCREWS = ((-0.4, 29.5), (20.0, 6.4))          # саморезы M2 × 8 снизу сквозь крышку
NOSE_SCREWS = ((56.2, 28.7), (40.0, 35.4))


def nose_shape():
    """(высота скоса при x = 51, передний край кожуха) — под ленту длины RIBBON_L."""
    p = _ribbon_grid().reshape(-1, 3); p = p[(p[:, 0] > G["eye"]["L"][0] + VISOR_X[1]) & (p[:, 2] > G["body"][5])]
    h = (p[:, 2] + NOSE_K * (p[:, 0] - 51)).max() + (NOSE_GAP + 0.15 + COVER_T) * math.hypot(1, NOSE_K)
    return max(37.7, float(h)), max(61.8, float(p[:, 0].max()) + NOSE_GAP + 0.15 + COVER_T + 1.5)


def _nose(d=0.0):
    cz, xf = nose_shape(); r = 3.0 - d; zt = 41.2; zl = lambda x: cz + (51 - x) * NOSE_K; z0 = G["body"][5]
    pts = ((35.5, zt - 3, 33.4), (51 - (zt - cz) / NOSE_K - 1, zt - 3, 32.6), (xf - 3, zl(xf - 3) - 3 * math.hypot(1, NOSE_K), 29.6), (xf - 3, z0, 29.6), (35.5, z0, 33.4))
    return Manifold.batch_hull([Manifold.sphere(r, 28).translate([x, y, z]) for x, z, yo in pts for y in (8.4, yo - 3)])


@functools.lru_cache(None)
def eye_room():
    """Место левого глаза на всём ходе (с запасом 2°): голова, щиток и шейка, зазор 0,5 мм."""
    x, y, z = G["eye"]["L"]; l = G["stalk"]; qs = list(range(-32, 3, 4)) + [2]
    hd = [boxr(EYE_XB - 0.8, EYE_XP + 2.2, -14.8, 14.8, l - 12.0, 75).rotate([q, 0, 0]) for q in qs]
    nk = [boxr(VISOR_X[0] - 0.5, 6.0, -10.3, 10.3, 0, l).rotate([q, 0, 0]) for q in qs]
    sw = U([hull(a, b) for k in (hd, nk) for a, b in zip(k, k[1:])]) + cyl(VISOR_X[1] - VISOR_X[0] + 1.0, VISOR_R[1] + 0.5, sum(VISOR_X) / 2, 0, 0, "x")
    return sw.translate([x, y, z])


def _servo_room(d=0.3):
    b = eye_servos()["L"]; m = U([b.translate([0, i * d, j * d]) for i in (-1, 0, 1) for j in (-1, 0, 1)])
    x, y, z = G["eye"]["L"]; f = x - 4.0 - HT; x0, x1, z0, z1 = HP.PLUG
    return m + boxr(f + z0 - 0.3, f + z1 + 0.3, y - x1 - 0.4, y - x0 + 0.4, z - 13.0, z)          # штекер снизу, 7 мм от боковины


@functools.lru_cache(None)
def eye_cowl(s=1):
    """Кожух привода глаза: задняя стенка на опорном торце привода (2 × M2 × 8 в верхние рёбра), снизу привод держит гнездо
    крышки. К крышке — 2 самореза M2 × 8 снизу. Печать — вверх дном."""
    if s < 0: return eye_cowl(1).mirror([0, 1, 0])
    b = eye_servos()["L"].bounding_box(); z0 = G["body"][5]; zt = b[5] + 0.3; x0, x1 = b[0] - 0.4, 33.2; y0, y1 = b[1] - 0.4, b[4] + 0.4; r = 4.0; w = COVER_T
    def box(d): return Manifold.batch_hull([Manifold.sphere(r - d, 32).translate([x, y, zt + w - r]) for x in (x0 - w + r + 2, x1 - r) for y in (y0 - w + r, y1 + w - r)]
                                          + [cyl(1, r - d, x, y, z0 - 0.5) for x in (x0 - w + r - 1.5, x1 - r) for y in (y0 - w + r, y1 + w - r)]
                                          + [boxr(x1 - 2, x1 - d, y0 - w + d + 1, y1 + w - d - 1, z0 - 1, zt + w - d - 1)])
    _, cols = eye_servo_body(1); ex, ey, ez = G["eye"]["L"]; t = (ex - HALF - HT - 4.0, ey, ez); xf = t[0] - HALF
    solid = box(0) ^ boxr(xf - G["plate"], xf, -99, 99, z0, 99)                                          # стенка под винты привода
    foot = box(0) ^ boxr(-99, xf, 25.2, 99, z0, 32.5)
    lug = hull(cyl(5, 3.0, *COWL_SCREWS[1], z0 + 2.5), cyl(7, 3.0, COWL_SCREWS[1][0], 9.5, z0 + 3.5))
    m = (box(0) - (box(w) ^ boxr(-99, x1 - w, -99, 99, -99, 99))) + solid + foot + lug
    m = m - _servo_room() - rear_cut(cols, t)
    for x, y in COWL_SCREWS: m -= cyl(12, 0.85, x, y, z0)
    return (m ^ boxr(-99, 99, -99, 99, z0, 99)) - eye_room()


@functools.lru_cache(None)
def eye_nose(s=1):
    """Нос кожуха со скосом: закрывает шлейф, щёчка — диск шарнира. Ставится спереди, когда глаз уже прикручен; 2 самореза M2 × 8 снизу."""
    if s < 0: return eye_nose(1).mirror([0, 1, 0])
    x, y, z = G["eye"]["L"]; z0 = G["body"][5]; lo = boxr(-99, 99, -99, 99, z0, 99); inn = _nose(COVER_T)
    m = (_nose() - inn) ^ boxr(33.6, 99, -99, 99, z0, 99)
    bx, by = NOSE_SCREWS[0]; m += hull(cyl(7, 1.9, bx, by, z0 + 3.5), cyl(7, 1.0, bx + 1.5, by + 1.0, z0 + 3.5)) ^ _nose()
    bx, by = NOSE_SCREWS[1]; m += hull(boxr(33.6, 47, 32.9, 34.6, z0, 33.0), cyl(5.0, 2.5, bx, by, z0 + 2.5), cyl(5.0, 1.2, 46, 33.8, z0 + 2.5))      # щёчка
    for bx, by in NOSE_SCREWS: m -= cyl(11, 0.85, bx, by, z0)
    add, cut = corner_wing(); m = ((m + (add - inn)) ^ lo) - eye_room() - cut
    return max(m.decompose(), key=lambda p: p.volume())


def eye_openings():
    """Вырезы крышки под глаза: гнёзда приводов, ход щитка и диска, проёмы шлейфа и проводов экрана."""
    x, y, z = G["eye"]["L"]; lo = G["body"][5] - 9.0
    w = _servo_room() + cyl(9.4, 7.6, x - 0.1, y, z, "x")
    rb = _ribbon_grid().reshape(-1, 3); rb = rb[(rb[:, 2] < G["body"][5] + 0.5) & (rb[:, 2] > G["body"][5] - 9)]
    a = rb.min(0) - 1.0; b = rb.max(0) + 1.0; hole = boxr(x + 1, b[0], a[1], b[1], lo, z)
    return w + w.mirror([0, 1, 0]) + (hole if CAM_EYE == "L" else hole.mirror([0, 1, 0])) + boxr(51.6, 57.5, -19, -11, lo, z)


def cover_screws():
    """Саморезы кожухов: проход Ø2,3 и утопленная снизу головка."""
    z1 = G["body"][5]; m = U([cyl(12, S["m2"] / 2, x, sg * y, z1) + cyl(10, S["m2_head"] / 2, x, sg * y, z1 - 2.0 - 5.0) for x, y in COWL_SCREWS + NOSE_SCREWS for sg in (1, -1)])
    return m


def ir_holders():
    """Гнёзда боковых ИК-приёмников на передней кромке крышки."""
    x1 = G["body"][1]; z1 = G["body"][5]; out = Manifold()
    for sg in (1, -1):
        tf = lambda m: m.rotate([0, 0, sg * IR_SPLAY]).translate([x1 + 2.0, sg * IR_Y, 0])
        out += tf(boxr(-4.0, 3.4, -3.8, 3.8, IR_Z - 3.475 - 0.9, z1 - 0.4) - boxr(-0.1, 9, -2.6, 2.6, IR_Z - 3.575, 40))
    return out - U([m for m in ir_leads()])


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
    def T_up(m): return T_ay(m.rotate([0, -qp, 0]).translate([G["arm_cox"], 0, 0]))
    def T_fore(m): return T_up(m.rotate([0, -qe, 0]).translate([G["a1"], 0, 0]))
    def T_hand(m): return T_fore(m.translate([G["fore"], 0, 0]))
    jaw = moving_jaw(1).rotate([0, 0, qg]).translate([GX, GY, 0])
    a = {"ay": [("yaw_bracket", T_ay(shoulder_bracket())), ("lift_servo", T_ay(lift_servo_arm()))],
         "up": [("upper_arm", T_up(upper_arm())), ("elbow_servo", T_up(elbow_servo_up()))],
         "fore": [("forearm", T_fore(forearm())), ("grip_servo", T_hand(grip_servo_hand())), ("fixed_jaw", T_hand(fixed_jaw(1)))],
         "jaw": [("moving_jaw", T_hand(jaw))]}
    x, y, z = G["arm_s"][s]
    fin = (lambda m: m.translate([x, y, z])) if sg > 0 else (lambda m: m.mirror([0, 1, 0]).translate([x, y, z]))
    return {k: [(nm, fin(m)) for nm, m in v] for k, v in a.items()}


def eye_assembly(s, qs):
    """Глаз: крен qs (+ внутрь, − наружу), правый — зеркало левого."""
    sg = 1 if s == "L" else -1
    cam = s == CAM_EYE
    parts = [("eye_stalk", eye_stalk(cam)), ("eye_face", eye_face(cam)), ("display", display(1))] + ([("камера Module 3", eye_camera())] if cam else [])
    parts = [(k, m.rotate([qs, 0, 0])) for k, m in parts]
    x, y, z = G["eye"][s]
    fin = (lambda m: m.translate([x, y, z])) if sg > 0 else (lambda m: m.mirror([0, 1, 0]).translate([x, y, z]))
    return {"eye": [(nm, fin(m)) for nm, m in parts]}


def fixed_parts():
    """Всё, что неподвижно в корпусе: ванна, крышка, приводы в корпусе, электроника, датчики края."""
    f = {"chassis": chassis(), "deck": deck(), "lid": lid()}
    for n, m in coxa_servos().items(): f[f"coxa_servo_{n}"] = m
    for s, m in yaw_servos().items(): f[f"yaw_servo_{s}"] = m
    for s, m in eye_servos().items(): f[f"eye_servo_{s}"] = m
    for s_, k_ in (("L", 1), ("R", -1)): f[f"eye_cowl_{s_}"] = eye_cowl(k_); f[f"eye_nose_{s_}"] = eye_nose(k_)
    for k, m in electronics().items(): f[k] = m
    for i, m in enumerate(edge_sensors()): f[f"edge_{i}"] = m
    for s, m in zip("LRC", ir_receivers()): f[f"ir_{s}"] = m
    for s, m in zip("LRC", ir_leads()): f[f"провод приёмника {s}"] = m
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
CLAW_TUCK = (5.0, -10.0, 20.0, 10.0)    # для ходьбы: руки вытянуты вперёд низко — камере закрыто 36 % середины кадра, лучи датчиков края свободны
CLAW_REST = (5.0, 0.0, 10.0, 10.0)     # лёжа не на станции: ниже кронштейнов ног ничего нет (3,4 мм до стола; в позе ходьбы было 2,0)
CLAW_DOCK = (10.0, 75.0, 10.0, 10.0)   # для станции: руки подняты и разведены, не дальше 120 мм от середины корпуса


# рабочий ход суставов, ° (правила 1, 3, 7) — единственный источник: export_head отдаёт голове, прошивке и симуляции
JOINT_LIMITS = {"c": (-20, 20), "f": (-45, 85), "k": (-130, -60), "y": (-10, 20), "p": (-20, 90), "e": (-130, 60), "g": (-50, 12), "s": (-30, 0)}


def edge_nominal():
    """Расстояние по лучу от каждого датчика края до стола в стойке, мм (порядок edge_sensors)."""
    tab = -(G["tib"] - G["fem"] * math.sin(math.radians(20))); out = []
    for i in range(N_EDGE):
        c = _edge_tf(Manifold.sphere(0.5, 16).translate([2.4, 0, 6.35]), i).bounding_box(); z = (c[2] + c[5]) / 2
        out.append(round((z - tab) / math.sin(math.radians(_tilt(i)))))
    return out


def _flat(asm):
    return [m for parts in asm.values() for _, m in parts]


RULES = """Правила движения «Компакт мини» (соблюдают симуляция и прошивка):
1. Клешни: подъём −20…+90°, локоть −130…+60°, поворот от −10° (внутрь) до 20° (наружу).
2. Подъём клешни от 45° — подъём + локоть не больше 80°: дальше губки ложатся назад, на глаза.
3. Ноги: поворот ±20° (соседние ноги навстречу — не больше 20° суммарно сверх стойки), бедро −45…+85°, колено −130…−60°.
4. Клешня повёрнута наружу — передняя нога на её стороне повёрнута вперёд не больше 10°; наружу больше 10° — нога вперёд не повёрнута.
5. Клешня работает у стола (не в позе ходьбы и не в позе станции) — Харви стоит: подъём от стола проверяется по высоте губок.
6. Две клешни: обе повёрнуты наружу на 8° и больше — свободны; одна повёрнута внутрь или прямо — другая наружу на 18° и больше.
7. Глаза наклоняются только наружу, до 30°: внутрь они встречаются уже при 5°.
8. Ходить только в полный рост: присев, стопы ближе, чем пускает колено.
9. К станции — с поднятыми клешнями (CLAW_DOCK): вытянутые упёрлись бы в башенку."""


def claw_points(s, qy, qp, qe):
    """Локоть, запястье и кончик губок клешни в системе корпуса (мм) — прямая кинематика."""
    x, y, z = G["arm_s"][s]
    a, b = math.radians(qp), math.radians(qp + qe)
    pts = [(G["arm_cox"] + G["a1"] * math.cos(a), G["a1"] * math.sin(a))]
    pts.append((pts[0][0] + G["fore"] * math.cos(b), pts[0][1] + G["fore"] * math.sin(b)))
    pts.append((pts[1][0] + (GX + 26) * math.cos(b), pts[1][1] + (GX + 26) * math.sin(b)))
    c, sn = math.cos(math.radians(qy)), math.sin(math.radians(qy)); sg = 1 if s == "L" else -1
    return [(x + r * c, y + sg * r * sn, z + h) for r, h in pts]


def claw_ok(qy, qp, qe, s="L"):
    """Разрешённые позы клешни (правила 1 и 2)."""
    return -10 <= qy <= 20 and -20 <= qp <= 90 and -130 <= qe <= 60 and (qp < 45 or qp + qe <= 80)


def claw_pair_ok(a, b):
    """Правило 6: повороты двух клешней (градусы, + наружу)."""
    return min(a, b) >= 8 or max(a, b) >= 18


def claw_leg_ok(qy, turn):
    """Правило 4: turn — поворот передней ноги той же стороны, + вперёд."""
    return qy <= 0 or turn <= (10 if qy <= 10 else 0)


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
    legF = U(_flat(leg_assembly("LF", 0, 20, -110))); legF2 = U(_flat(leg_assembly("LF", -10, 20, -110)))
    eye0 = U(_flat(eye_assembly("L", 0)) + _flat(eye_assembly("R", 0)))
    tuckR = U(_flat(claw_assembly("R", 15.0, *CLAW_TUCK[1:])))
    body_wo = U([m for k, m in fx.items() if k != "yaw_servo_L"])
    QY = [0, 20] if fast else [-10, 0, 8, 15, 20]
    QP = [0, 30] if fast else [-20, -10, 0, 10, 20, 30, 45, 60, 75, 90]
    QE = [-120, -60] if fast else [-130, -120, -100, -80, -60, -40, -20, 0, 20, 40, 60]
    for qy in QY:
        for qp in QP:
            for qe in QE:
                if not claw_ok(qy, qp, qe): continue
                a = claw_assembly("L", qy, qp, qe, 10.0)
                ay = U([m for _, m in a["ay"]]); rest = U([m for k in ("up", "fore", "jaw") for _, m in a[k]])
                arm = U([ay, rest]); pose = (qy, qp, qe)
                rec("клешня L", "корпус", pose, inter(rest, body))
                rec("клешня L: стойка плеча", "корпус", pose, inter(ay, body_wo))
                rec("клешня L", "нога LF", pose, inter(arm, legF)); rec("клешня L", "нога LF (вперёд 10°)", pose, inter(arm, legF2))
                rec("клешня L", "клешня R (поджата)", pose, inter(arm, tuckR))
                rec("клешня L", "глаз L", pose, inter(arm, eye0))
                rec("клешня L: предплечье", "плечо и стойка", pose, inter(U([m for _, m in a["fore"]] + [a["jaw"][0][1]]), ay))
    # 4. глаза: наклон −30 … 0 с клешнями в позе ходьбы
    tuckL = U(_flat(claw_assembly("L", *CLAW_TUCK))); body_we = U([m for k, m in fx.items() if k != "eye_servo_L"])
    for qs in (-30, -20, -10, 0):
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
    "coxa_bracket": (coxa_bracket, 7, "PLA"), "coxa_bracket_R": (lambda: shoulder_bracket(-1), 1, "PLA"), "femur_link": (femur_link, 6, "PLA"), "tibia": (tibia, 6, "PLA"),
    "foot": (foot, 6, "TPU"), "upper_arm": (upper_arm, 2, "PLA"),
    "forearm": (forearm, 2, "PLA"), "fixed_jaw": (lambda: fixed_jaw(1), 2, "PLA"), "moving_jaw": (lambda: moving_jaw(1), 2, "PLA"),
    "eye_stalk": (lambda: eye_stalk(1), 2, "PLA"), "eye_face_cam": (lambda: eye_face(True), 1, "PLA"), "eye_face_blank": (lambda: eye_face(False), 1, "PLA"), "eye_cowl": (lambda: eye_cowl(1), 2, "PLA"), "eye_nose": (lambda: eye_nose(1), 2, "PLA"), "chassis": (chassis, 1, "PLA"), "deck": (deck, 1, "PLA"), "lid": (lid, 1, "PLA"),
    "dock_pad": (dock_pad, 1, "PLA"), "dock_tower": (dock_tower, 1, "PLA"), "dock_cover": (dock_cover, 1, "PLA"), "leg_stand": (leg_stand, 1, "PLA"),
}
PARTS_G = {"STS3032 × 28": 28 * 20.0, "2 × 18650": 2 * 47.0, "Pi Zero 2 W": 11.0, "RP2350-Zero": 3.0, "DC-DC 6 В + 5 В": 39.5,
           "BMS + заряд 2S": 14.0, "плата шин, выключатель, конденсаторы (прикидка)": 15.0, "IMU + INA226": 3.0, "камера Module 3 Wide": 4.0, "микрофоны + усилитель": 4.0, "динамик Ø20": 6.0,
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
        claws = [m.translate([0, 0, zj]) for sd in "LR" for parts in claw_assembly(sd, *CLAW_DOCK).values() for _, m in parts]
        out[name] = {"корпус × станция мм³": round(inter(robot, U([dock_pad(), dock_tower(), dock_cover()])), 1),
                     "ноги × станция мм³": round(inter(U(legs), pad), 1), "клешни × станция мм³": round(inter(U(claws), pad), 1),
                     "зазор брюхо — контакты мм": round(zj + G["body"][4] - POGO_TOP, 1)}
    if verbose: print("станция:", out)
    return out


# ---------------- калибровочная подставка ----------------
# Поза A для калибровки нулей приводов (код/голова/harvey_head/calibrate.py): ноги — поворот 0, бедро горизонтально,
# голень отвесно (стопа в гнезде плиты), корпус на опоре; клешни: плечо прямо и поднято на 45°, предплечье под прямым углом
# к нему — вниз-вперёд, губки сомкнуты до упора, кончик лежит в ложементе столбика (держит и по высоте, и вдоль);
# стебельки глаз вертикально. Углы — в mini_geometry.json (export_head).
CALIB_LEG, CALIB_CLAW, CALIB_EYE = (0.0, 0.0, -90.0), (0.0, 45.0, -90.0, 12.0), 0.0
JIG_NEST, JIG_FIT = 3.0, 0.3        # ложемент губок: глубина и зазор на сторону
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
    m = boxr(-90, 105, -108, 108, 0, JIG_PLATE) + boxr(100, 190, -40, 40, 0, JIG_PLATE)
    for fx, fy in calib_feet().values():
        m -= cyl(JIG_POCKET + 0.1, G["foot_r"] + 0.6, fx, fy, JIG_PLATE - JIG_POCKET / 2 + 0.05)
    m += boxr(-12, 12, -10, 10, JIG_PLATE - 0.01, zj + G["body"][4])               # опора под дно — между кронштейнами ног
    for sd in "LR":
        a = claw_assembly(sd, *CALIB_CLAW); jaws = U([dict(a["fore"])["fixed_jaw"], a["jaw"][0][1]]).translate([0, 0, zj])      # губки в системе стола
        low = jaws.bounding_box()[2]; t = (jaws ^ boxr(-999, 999, -999, 999, low - 1, low + JIG_NEST)).bounding_box(); cx, cy = (t[0] + t[3]) / 2, (t[1] + t[4]) / 2
        m += boxr(cx - 9, cx + 9, cy - 8, cy + 8, JIG_PLATE - 0.01, low + JIG_NEST)
        m += Manifold.batch_hull([boxr(cx - 9, cx + 9, cy - 8, cy + 8, low - 6, low - 5.9), boxr(cx - 14, cx + 14, cy - 12, cy + 12, JIG_PLATE - 0.01, JIG_PLATE)])      # шире к плите
        m -= U([jaws.translate([dx, dy, dz]) for dx in (-JIG_FIT, JIG_FIT) for dy in (-JIG_FIT, JIG_FIT) for dz in (0.0, 30.0)])      # ложемент открыт вверх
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
    claws = U([m for sd in "LR" for parts in claw_assembly(sd, *CLAW_DOCK).values() for _, m in parts])
    robot = U([m for k, m in fixed_parts().items() if not k.startswith("ir_")] + [claws])
    fin = boxr(FIN[0], FIN[1] + 0.1, -0.75, 0.75, 0, FIN[2]) + boxr(STEP[0], STEP[1], -STEP[2], STEP[2], 0, STEP[3])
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
    f = G["fore"]; grip = (GX, GY, GRIP_Z + HALF)
    ex, ey, ez = G["eye"]["L"]; _, ec = eye_servo_body(1); h = HALF + HT + HORN_T
    out = [(f"дно — привод поворота {n}", _leg_inv(n, chassis()), COLS_ZD, (0, 0, 0), "front", 6.0, -G["body"][4] - FLOOR_SEAT) for n in SOCKETS]
    return out + [("плечо — качалка подъёма", upper_arm(), COLS_YB, (0, 0, 0), "horn", 6.0, h),
                  ("плечо — привод локтя", upper_arm(), COLS_KNEE, (G["a1"], 0, 0), "rear", 8.0, HALF + G["plate"]),
                  ("предплечье — качалка локтя", forearm(), COLS_KNEE, (0, 0, 0), "horn", 6.0, h),
                  ("предплечье — привод захвата", forearm().translate([-f, 0, 0]), COLS_ZD, grip, "rear", 8.0, HALF + G["plate"]),
                  ("неподвижная губка — привод захвата", fixed_jaw(1), COLS_ZD, grip, "front", 8.0, HALF + G["plate"]),
                  ("подвижная губка — качалка", moving_jaw(1).translate([GX, GY, 0]), COLS_ZD, grip, "horn", 4.0, HALF + HT + 1.8),
                  ("стебелёк — качалка глаза", eye_stalk(1), ec, (-HALF - HT - 4.0, 0, 0), "horn", 4.0, HALF + HT + 1.8),
                  ("кожух — привод глаза", eye_cowl(1).translate([-ex, -ey, -ez]), ec, (-HALF - HT - 4.0, 0, 0), "eye", 8.0, HALF + G["plate"])]


def _leg_inv(n, m):
    x, y, yaw = SOCKETS[n]
    return m.translate([-x, -y, 0]).rotate([0, 0, -yaw])


def body_report():
    """Каждый узел корпуса и клешни: деталь × привод, 4 винта с отвёрткой × деталь, опора головок, занятая резьба."""
    out = []
    for name, part, cols, t, kind, length, seat in body_joints():
        side = 1 if kind in ("horn", "front") else -1
        xy = HORN_XY if kind == "horn" else RIB_XY if kind != "eye" else tuple(q for q in RIB_XY if q[1] < 0)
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
    ch = chassis(); legs = {**coxa_servos(), **{"плечо " + k: m for k, m in yaw_servos().items()}}; out = {}
    for n, sv in legs.items():
        out[f"привод {n} в ванну"] = max(inter(sv.translate([0, 0, k]), ch) for k in range(41))
    down = U([ch] + list(legs.values())); up = lid()
    out["крышка на ванну"] = max(inter(up.translate([0, 0, k]), down) for k in range(41))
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
            "ay": pm["coxa_bracket"] / 1000 + sv, "up": pm["upper_arm"] / 1000 + sv, "fore": pm["forearm"] / 1000,
            "hand": pm["fixed_jaw"] / 1000 + sv + 0.001, "jaw": pm["moving_jaw"] / 1000 + 0.0005, "eye": (pm["eye_stalk"] + pm["eye_face_cam"] + 5.0 + 4.0) / 1000,
            "total": mass_report()["всего_г"] / 1000}


# ---------------- выгрузка ----------------
def to_tm(m):
    mm = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)


def export_stl(out=None):
    out = out or os.path.join(HERE, "stl"); os.makedirs(out, exist_ok=True)
    for k, (fn, n, mat) in PRINTED.items():
        hand = k in ("fixed_jaw", "moving_jaw", "eye_stalk", "eye_cowl", "eye_nose", "coxa_bracket")            # эти детали левые и правые — зеркальные
        cnt = {"coxa_bracket": "_x7"}.get(k, "_L") if hand else f"_x{n}" if n > 1 else ""
        to_tm(fn()).export(os.path.join(out, f"{k}{cnt}_{mat}.stl"))
    for k, fn in (("fixed_jaw_R", lambda: fixed_jaw(-1)), ("moving_jaw_R", lambda: moving_jaw(-1)), ("eye_stalk_R", lambda: eye_stalk(1).mirror([0, 1, 0])), ("eye_cowl_R", lambda: eye_cowl(-1)), ("eye_nose_R", lambda: eye_nose(-1))):
        to_tm(fn()).export(os.path.join(out, f"{k}_PLA.stl"))
    return out


def export_head(path):
    """Размеры ног и поза «поджато» для походки головы (код/голова/harvey_head/gait.py) — мм и градусы."""
    data = {"cox": G["cox"], "fem": G["fem"], "tib": G["tib"], "foot_r": G["foot_r"], "mounts": G["mounts"],
            "stance_deg": 20.0, "tuck_deg": list(CLAW_TUCK[:3]), "dock_deg": list(CLAW_DOCK[:3]), "rest_deg": list(CLAW_REST[:3]), "rest_drop": REST_DROP,
            "limits_deg": {k: list(v) for k, v in JOINT_LIMITS.items()}, "edge_mm": edge_nominal(),
            "eye_cam": {"eye": CAM_EYE, "pivot_mm": list(G["eye"][CAM_EYE]), "offset_mm": [CAM_X, 0.0, G["stalk"]], "pupil_mm": 7.0, "pitch_deg": CAM_PITCH},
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
    put("torso", "grey", [fx["chassis"], fx["lid"]])
    put("torso", "orange", [m for k, m in fx.items() if k.startswith(("eye_cowl", "eye_nose"))])
    put("torso", "servo", [m for k, m in fx.items() if "servo" in k])
    put("torso", "pcb", [m for k, m in fx.items() if k not in ("chassis", "lid") and not k.startswith(("eye_cowl", "eye_nose")) and "servo" not in k and "18650" not in k])
    put("torso", "battery", [fx["батарея 2S 18650"]])
    put("leg_coxa", "orange", [coxa_bracket()]); put("leg_coxa", "servo", [femur_servo_coxa()])
    put("leg_femur", "orange", [femur_link()]); put("leg_femur", "servo", [knee_servo_femur()])
    put("leg_tibia", "orange", [tibia()]); put("leg_tibia", "tpu", [foot()])
    for s, sg in (("L", 1), ("R", -1)):
        mir = (lambda m: m) if sg > 0 else (lambda m: m.mirror([0, 1, 0]))
        put(f"{s}_ay", "grey", [mir(shoulder_bracket())]); put(f"{s}_ay", "servo", [mir(lift_servo_arm())])
        put(f"{s}_up", "orange", [mir(upper_arm())]); put(f"{s}_up", "servo", [mir(elbow_servo_up())])
        put(f"{s}_fore", "orange", [mir(forearm())])
        put(f"{s}_hand", "servo", [mir(grip_servo_hand())]); put(f"{s}_hand", "tpu", [mir(fixed_jaw(1))])
        put(f"{s}_jaw", "tpu", [mir(moving_jaw(1).translate([0, 0, 0]))])
        put(f"{s}_eye", "orange", [mir(eye_stalk(1))]); put(f"{s}_eye", "screen", [mir(display(1)), mir(eye_face(s == CAM_EYE))])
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
