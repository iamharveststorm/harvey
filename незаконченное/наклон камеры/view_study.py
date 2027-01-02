"""Харви «Компакт мини»: что видит камера и какими позами/переделками дать ей и губки клешней, и лицо человека у стола.

Читает ТОЛЬКО копию текущего CAD в src/ (снята с «Harvey C036 - рабочая копия/copy» 2027-01-02) — ничего не меняет.
Запуск (нужны manifold3d, trimesh, numpy):
    uv run --no-project --python 3.12 --with manifold3d==4.0.0 --with trimesh==5.2.6 --with numpy python view_study.py > view_study.log
Пишет results.json для plot_views.py (картинка).

Система корпуса: начало на уровне осей бедра в центре, x вперёд, y влево, z вверх, мм.
Поза корпуса: th — наклон «нос вверх», градусы (минус — нос вниз); H0 — высота начала координат над столом.
Точка корпуса (x, z) в мире:  X = x·cos th − z·sin th,  Z = H0 + x·sin th + z·cos th.
"""
import sys, os, math, json, itertools
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "src", "модели", "мини"), os.path.join(HERE, "src")]
import harvey_mini_parts as M
import gait as GAIT

G = M.G
LIM = M.JOINT_LIMITS
ZJ = M.stand_zj()                                   # 37,74: оси бедра над столом в стойке
FOOT_R = G["foot_r"]
L1, L2 = G["fem"], G["tib"] - G["foot_r"]
REACH0 = G["cox"] + G["fem"] * math.cos(math.radians(20))
HFOV, VFOV = 102.0, 67.0                            # Camera Module 3 Wide, как в eye_face() CAD и в look_up.py аудита
PUPIL = 7.0                                         # мм от передней грани платы до зрачка объектива (export_head: pupil_mm)
OUT = {}


def rad(a): return math.radians(a)
def V(m): return np.asarray(m.to_mesh().vert_properties)[:, :3]
def world(p, th, H0):
    c, s = math.cos(rad(th)), math.sin(rad(th)); p = np.atleast_2d(np.asarray(p, float))
    return np.column_stack([p[:, 0] * c - p[:, 2] * s, p[:, 1], H0 + p[:, 0] * s + p[:, 2] * c])


# ------------------------------------------------------------------ 1. ноги: обратная задача с пределами
def leg_ik(rho, h):
    """Бедро и колено (градусы) для стопы на rho от оси поворота и h от плоскости осей бедра; None — не достаёт."""
    rr = rho - G["cox"]; d = math.hypot(rr, h)
    if not abs(L2 - L1) + 1e-3 < d < L1 + L2 - 1e-3:
        return None
    qf = math.atan2(h, rr) + math.acos((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))
    qk = -(math.pi - math.acos((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2)))
    return math.degrees(qf), math.degrees(qk)


def jmargin(qf, qk):
    return min(qf - LIM["f"][0], LIM["f"][1] - qf, qk - LIM["k"][0], LIM["k"][1] - qk)


def leg_solve(n, th, H0, rho=None):
    """Стопа ноги n на столе при позе корпуса. rho=None — подобрать вынос (30…100 мм) с наибольшим запасом до пределов.
    Возвращает (запас °, rho, qf, qk) или None."""
    mx, my, yaw = G["mounts"][n]; ca = math.cos(rad(yaw)); s, c = math.sin(rad(th)), math.cos(rad(th)); best = None
    for r in ([rho] if rho is not None else np.arange(30.0, 100.5, 0.5)):
        h = (FOOT_R - H0 - (mx + r * ca) * s) / c
        q = leg_ik(r, h)
        if q is None: continue
        m = jmargin(*q)
        if best is None or m > best[0]: best = (m, float(r), q[0], q[1])
    return best


def pose(th, H0, fixed_feet=False, legs=tuple(G["mounts"])):
    """Все названные ноги на столе. fixed_feet — вынос как в стойке (так делает прошивка: foot_targets)."""
    out = {}
    for n in legs:
        r = leg_solve(n, th, H0, REACH0 if fixed_feet else None)
        if r is None: return None
        out[n] = r
    return out


# ------------------------------------------------------------------ 2. сетки CAD: просвет под корпусом и центр масс
print("CAD: собираю детали…", flush=True)
FX = M.fixed_parts()
RIGID = [("корпус/" + k, V(m)) for k, m in FX.items()]
for n in G["mounts"]:
    for nm, m in M.leg_assembly(n, *M.STAND)["coxa"]: RIGID.append((f"{n}/{nm}", V(m)))      # основание ноги при qc = 0 неподвижно
for s_ in "LR":
    for nm, m in M.eye_assembly(s_, 0)["eye"]: RIGID.append((f"глаз {s_}/{nm}", V(m)))


def limb_verts(legq, claw):
    out = []
    for n, (qf, qk) in legq.items():
        a = M.leg_assembly(n, 0.0, qf, qk)
        for link in ("femur", "tibia"):
            for nm, m in a[link]: out.append((f"{n}/{nm}", V(m)))
    for s_ in "LR":
        for link, parts in M.claw_assembly(s_, *claw).items():
            for nm, m in parts: out.append((f"клешня {s_}/{nm}", V(m)))
    return out


def clearance(th, H0, legq, claw=M.CLAW_TUCK, skip=("foot",), n=4):
    """n самых низких деталей (кроме стоп): [(высота над столом, имя)]."""
    low = []
    for nm, v in RIGID + limb_verts(legq, claw):
        if any(k in nm for k in skip): continue
        low.append((float(world(v, th, H0)[:, 2].min()), nm))
    return sorted(low)[:n]


def cm(m):
    t = M.to_tm(m); return np.array(t.center_mass)


_pm = M.printed_mass(); _unit = {k: _pm[k] / M.PRINTED[k][1] for k in _pm}; _rep = M.mass_report(); SV = 20.0
_pts = []
for k, m in FX.items():
    if "servo" in k: _pts.append((SV, cm(m)))
for k in ("chassis", "lid", "deck"): _pts.append((_unit[k], cm(FX[k])))
for s_ in "LR":
    _pts.append((_unit["eye_cowl"], cm(FX[f"eye_cowl_{s_}"]))); _pts.append((_unit["eye_nose"], cm(FX[f"eye_nose_{s_}"])))
_EL = {"батарея 2S 18650": 94, "Pi Zero 2 W": 11, "RP2350-Zero": 3, "DC-DC 6 В Hobbywing 10 А, ПРЕДВ.": 36, "DC-DC 5 В Pololu S13V30F5, ПРЕДВ.": 3.5,
       "BMS HX-2S-D20, ПРЕДВ.": 7, "заряд IP2326, ПРЕДВ.": 7, "динамик Ø20": 6, "плата шин 30 × 32, ПРЕДВ.": 6, "выключатель нагрузки Pololu 2815": 2,
       "конденсатор 1": 2, "конденсатор 2": 2, "конденсатор 3": 1.5, "XT30": 1.5, "INA226, ПРЕДВ.": 1.5, "IMU BMI270, ПРЕДВ.": 1.5,
       "микрофон левый": 1, "микрофон правый": 1, "усилитель MAX98357A": 2}
_missing = [k for k in _EL if k not in FX]
for k, mass in _EL.items():
    if k in FX: _pts.append((mass, cm(FX[k])))
for i in range(M.N_EDGE): _pts.append((1.5, cm(FX[f"edge_{i}"])))


def com(legq, claw=M.CLAW_TUCK):
    """Центр масс в системе корпуса (мм) и масса (г) — тем же способом, что audit-fixes/calc/cad_physics.py."""
    P = list(_pts)
    for n, (qf, qk) in legq.items():
        a = M.leg_assembly(n, 0.0, qf, qk)
        P += [(_unit["coxa_bracket"], cm(a["coxa"][0][1])), (SV, cm(a["coxa"][1][1])), (_unit["femur_link"], cm(a["femur"][0][1])),
              (SV, cm(a["femur"][1][1])), (_unit["tibia"], cm(a["tibia"][0][1])), (_unit["foot"], cm(a["tibia"][1][1]))]
    for s_ in "LR":
        a = M.claw_assembly(s_, *claw)
        P += [(_unit["coxa_bracket"], cm(a["ay"][0][1])), (SV, cm(a["ay"][1][1])), (_unit["upper_arm"], cm(a["up"][0][1])), (SV, cm(a["up"][1][1])),
              (_unit["forearm"], cm(a["fore"][0][1])), (SV, cm(a["fore"][1][1])), (_unit["fixed_jaw"] + 1, cm(a["fore"][2][1])), (_unit["moving_jaw"] + 1, cm(a["jaw"][0][1]))]
        e = M.eye_assembly(s_, 0.0)["eye"]
        P.append((_unit["eye_stalk"] + _unit["eye_face_cam"] + 5 + (4 if s_ == M.CAM_EYE else 0), cm(M.U([m for _, m in e]))))
    ms = sum(p[0] for p in P); other = max(_rep["всего_г"] - ms, 0.0)
    return sum(p[0] * p[1] for p in P) / (ms + other), ms + other


def hull2(P):
    P = sorted(set(map(tuple, np.round(P, 6))))
    if len(P) < 3: return P
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def stab_margin(pts, p):
    """Наименьшее расстояние от проекции центра масс до сторон опорного многоугольника (минус — снаружи)."""
    H = hull2(pts); d = []
    for i in range(len(H)):
        a, b = np.array(H[i]), np.array(H[(i + 1) % len(H)]); e = b - a; nrm = np.array([-e[1], e[0]]) / np.linalg.norm(e)
        d.append(float(np.dot(np.array(p) - a, nrm)))
    return min(d)


def feet_world(th, H0, sol):
    out = []
    for n, (_, r, qf, qk) in sol.items():
        mx, my, yaw = G["mounts"][n]
        x, y = mx + r * math.cos(rad(yaw)), my + r * math.sin(rad(yaw))
        h = (FOOT_R - H0 - x * math.sin(rad(th))) / math.cos(rad(th))
        w = world([x, y, h], th, H0)[0]; out.append((w[0], w[1]))
    return out


def report_pose(name, th, H0, sol, extra_support=(), claw=M.CLAW_TUCK, lifted=None):
    legq = {n: (v[2], v[3]) for n, v in sol.items()}
    if lifted: legq.update(lifted)
    c, mass = com(legq, claw); cw = world(c, th, H0)[0]
    sup = feet_world(th, H0, sol) + list(extra_support)
    sm = stab_margin(sup, (cw[0], cw[1])); low = clearance(th, H0, legq, claw)
    jm = min(v[0] for v in sol.values())
    print(f"\nПОЗА «{name}»: нос вверх {th:+.1f}°, начало координат {H0:.1f} мм над столом")
    for n, (m, r, qf, qk) in sol.items(): print(f"    {n}: вынос {r:5.1f} мм, бедро {qf:+6.1f}°, колено {qk:+7.1f}°, запас до предела {m:4.1f}°")
    if lifted: print("    подняты (не опорные):", {n: tuple(round(a) for a in q) for n, q in lifted.items()})
    print(f"    наименьший запас суставов {jm:.1f}°; центр масс в мире x = {cw[0]:.1f}, высота {cw[2]:.1f} мм; масса {mass:.0f} г")
    print(f"    запас устойчивости (до края опоры) {sm:.1f} мм; опор {len(sup)}")
    print("    самые низкие детали (кроме стоп):", "; ".join(f"{nm} {z:.1f} мм" for z, nm in low))
    return {"th": th, "H0": H0, "joint_margin": jm, "stab": sm, "low": low[0][0], "low_part": low[0][1],
            "legs": {n: [round(float(x), 2) for x in v] for n, v in sol.items()}, "com_w": [float(x) for x in cw]}


# ------------------------------------------------------------------ 3. камера
EYE = np.array(G["eye"][M.CAM_EYE], float)          # ось привода глаза
def lens_body(cam_up=-M.CAM_PITCH, nod=0.0):
    """Зрачок объектива в системе корпуса. cam_up — наклон камеры в голове (+ вверх); nod — кивок всего глаза вокруг оси y
    через ось привода (+ вверх/назад; только для варианта Г)."""
    p = np.array([M.CAM_X + PUPIL * math.cos(rad(cam_up)), 0.0, G["stalk"] + PUPIL * math.sin(rad(cam_up))])
    c, s = math.cos(rad(nod)), math.sin(rad(nod))
    return EYE + np.array([p[0] * c - p[2] * s, 0.0, p[0] * s + p[2] * c])


def cam_state(th, H0, cam_up=-M.CAM_PITCH, nod=0.0, portrait=False):
    w = world(lens_body(cam_up, nod), th, H0)[0]; v = HFOV if portrait else VFOV
    ax = th + cam_up + nod
    return {"x": float(w[0]), "h": float(w[2]), "axis": ax, "lo": ax - v / 2, "hi": ax + v / 2, "hfov": VFOV if portrait else HFOV}


FACE_HALF, EDGE = 90.0, 3.0      # лицо: ±90 мм от середины (подбородок…лоб); запас от края кадра 3°
def face_range(cs, h):
    """Горизонтальная дистанция объектив → лицо (мм), на которой лицо ЦЕЛИКОМ в кадре по высоте: (от, до); None — никогда."""
    hi, lo = cs["hi"] - EDGE, cs["lo"] + EDGE; top, bot = h + FACE_HALF - cs["h"], h - FACE_HALF - cs["h"]
    dmin = 0.0 if hi >= 89 else (top / math.tan(rad(hi)) if hi > 0 else float("inf"))
    dmax = float("inf") if lo <= 0 else bot / math.tan(rad(lo))
    return None if dmin == float("inf") or dmin > dmax else (max(dmin, 0.0), dmax)


SEATED = (400, 450, 500)         # лицо сидящего над столешницей, мм (аудит: 350–500)
STANDING = (600, 750, 930)       # стоящий 1,6–1,8 м (середина лица на 0,12 м ниже макушки) у стола 0,75–0,90 м: 0,58–0,93 м над столешницей


def fmt_range(r):
    if r is None: return "не видно"
    a = f"{r[0] / 1000:.2f}"; return f"от {a} м" if r[1] == float("inf") else f"{a}–{r[1] / 1000:.2f} м"


# ------------------------------------------------------------------ 4. клешни у стола
def grasp_zone(th, H0):
    """Где кончики губок достают до стола (высота кончика 3…8 мм), клешня прямо (qy = 8°: обе свободны по правилу 6).
    Возвращает (X от, X до) в мире по ходу вперёд от начала координат."""
    xs = []
    ax, ay, az = G["arm_s"]["L"]
    for qp in range(-20, 91, 2):
        for qe in range(-130, 61, 2):
            if not M.claw_ok(8, qp, qe): continue
            a, b = rad(qp), rad(qp + qe)
            el = (ax + G["arm_cox"] + G["a1"] * math.cos(a), az + G["a1"] * math.sin(a))
            wr = (el[0] + G["fore"] * math.cos(b), el[1] + G["fore"] * math.sin(b))
            tip = (wr[0] + (M.GX + 26) * math.cos(b), wr[1] + (M.GX + 26) * math.sin(b))
            W = world([[el[0], 0, el[1]], [wr[0], 0, wr[1]], [tip[0], 0, tip[1]]], th, H0)
            wb = qp + qe + th                                       # наклон предплечья к столу
            if 3.0 <= W[2, 2] <= 8.0 and W[0, 2] >= 14.0 and W[1, 2] >= W[2, 2] and -75 <= wb <= 0:
                xs.append(W[2, 0])
    return (min(xs), max(xs)) if xs else None


def table_from(cs):
    """С какого X (в мире) камера видит точку на высоте 5 мм над столом (нижний край кадра, запас 2°)."""
    lo = cs["lo"] + 2.0
    return cs["x"] if lo <= -89 else (float("inf") if lo >= 0 else cs["x"] + (cs["h"] - 5.0) / math.tan(rad(-lo)))


def jaws_text(cs, zone):
    if zone is None: return "клешни до стола не достают"
    x0 = table_from(cs); a, b = zone
    if x0 <= a: return f"вся зона захвата {a:.0f}–{b:.0f} мм видна"
    if x0 >= b: return f"губки у стола НЕ видны (кадр с {x0:.0f} мм, зона {a:.0f}–{b:.0f})"
    return f"видна дальняя часть зоны: {x0:.0f}–{b:.0f} мм из {a:.0f}–{b:.0f} ({100 * (b - x0) / (b - a):.0f} %)"


# ================================================================== РАСЧЁТ
print(f"\n=== 0. Сверка с CAD ===\nоси бедра над столом {ZJ:.2f} мм; пределы суставов {LIM}")
print("не найдены в корпусе (масса ушла в «прочее»):", _missing or "нет")
STAND_SOL = pose(0.0, ZJ, fixed_feet=True)
c0, m0 = com({n: (v[2], v[3]) for n, v in STAND_SOL.items()})
print(f"стойка: бедро {STAND_SOL['LF'][2]:.1f}°, колено {STAND_SOL['LF'][3]:.1f}° (CAD STAND = {M.STAND[1:]}); центр масс x={c0[0]:.1f} y={c0[1]:.1f} z={c0[2]:.1f}; масса {m0:.0f} г (аудит: 22,0; 0,0; 5,2; 943 г)")
lb = lens_body(); cs0 = cam_state(0.0, ZJ)
print(f"зрачок объектива в системе корпуса {np.round(lb, 1)}; над столом {cs0['h']:.1f} мм (аудит: 94); ось {cs0['axis']:+.1f}°, кадр по высоте {cs0['lo']:+.1f}…{cs0['hi']:+.1f}° (аудит: верх +18,5°)")
eye_top = max(v[:, 2].max() for nm, v in RIGID if nm.startswith("глаз")); print(f"верх глаза над столом {eye_top + ZJ:.1f} мм")

print("\n=== 1. Сколько наклона дают ноги ===")
print("а) как в прошивке: стопы на местах стойки (вынос не меняется), высота середины корпуса как в стойке")
for th in (-15, -12, -10, -8, -5, 0, 5, 8, 10, 11, 12, 15):
    s = pose(th, ZJ, fixed_feet=True)
    if s is None: print(f"   нос {th:+3d}°: не достаёт"); continue
    bad = [f"{n} запас {v[0]:.1f}°" for n, v in s.items() if v[0] < 0]
    print(f"   нос {th:+3d}°: наименьший запас суставов {min(v[0] for v in s.values()):+5.1f}°  {'ЗА ПРЕДЕЛОМ: ' + ', '.join(bad) if bad else 'в пределах'}")
print("б) стопы переставлены (вынос каждой ноги свой), высота корпуса подобрана; запас суставов ≥ 5°, просвет по сеткам ≥ 3 мм")
best6 = {}
for th in range(-30, 41, 1):
    cand = []
    for H0 in np.arange(16.0, 75.0, 0.5):
        s = pose(th, H0)
        if s is None: continue
        jm = min(v[0] for v in s.values())
        if jm >= 5.0: cand.append((jm, float(H0), s))
    if cand: best6[th] = cand
ths = sorted(best6); print(f"   по суставам достижимо: нос от {ths[0]:+d}° до {ths[-1]:+d}° (до проверки просвета и устойчивости)")
SIX = {}
for th in ths:
    ok = None
    for jm, H0, s in sorted(best6[th], key=lambda t: -t[0]):
        legq = {n: (v[2], v[3]) for n, v in s.items()}
        low = clearance(th, H0, legq, n=1)[0]
        if low[0] >= 3.0:
            c, _ = com(legq); cw = world(c, th, H0)[0]; sm = stab_margin(feet_world(th, H0, s), (cw[0], cw[1]))
            ok = (jm, H0, s, low, sm); break
    if ok: SIX[th] = ok
    if th % 5 == 0 or th in (ths[0], ths[-1]):
        print(f"   нос {th:+3d}°: " + (f"H0 {ok[1]:.1f}, запас суставов {ok[0]:.1f}°, просвет {ok[3][0]:.1f} мм ({ok[3][1]}), устойчивость {ok[4]:.1f} мм" if ok else "нет позы с просветом ≥ 3 мм"))
good = [t for t, v in SIX.items() if v[4] >= 15.0]
TH_UP6, TH_DN6 = max(good), min(good)
print(f"   ИТОГ на шести ногах (запас суставов ≥ 5°, просвет ≥ 3 мм, устойчивость ≥ 15 мм): нос от {TH_DN6:+d}° до {TH_UP6:+d}°")

POSES = {}
POSES["стойка"] = report_pose("стойка", 0.0, ZJ, STAND_SOL)
s10 = pose(10.0, ZJ, fixed_feet=True); POSES["нос+10"] = report_pose("нос вверх 10°, стопы на месте (есть в face-id)", 10.0, ZJ, s10)
sd = pose(-10.0, ZJ, fixed_feet=True); POSES["нос-10"] = report_pose("нос вниз 10°, стопы на месте, клешни (8, 30, −60) — над столом", -10.0, ZJ, sd, claw=(8.0, 30.0, -60.0, 10.0))
jm, H0, s, low, sm = SIX[TH_UP6]; POSES["нос макс 6 ног"] = report_pose(f"нос вверх {TH_UP6}° на шести ногах, стопы переставлены", float(TH_UP6), H0, s)

print("\n=== 2. Без перестановки стоп: стопы стоят где стояли, корпус наклоняется, поднимается и сдвигается ===")
def pose_world(th, H0, X0):
    """Стопы — в точках стойки на столе; корпус: наклон th, высота H0, сдвиг начала координат X0 вперёд. Поворот ноги тоже работает."""
    out = {}; c, s = math.cos(rad(th)), math.sin(rad(th))
    for n, (mx, my, yaw) in G["mounts"].items():
        fx_, fy_ = mx + REACH0 * math.cos(rad(yaw)), my + REACH0 * math.sin(rad(yaw))
        xw, zw = fx_ - X0, FOOT_R - H0
        xb, zb = xw * c + zw * s, -xw * s + zw * c
        dx, dy = xb - mx, fy_ - my; a = rad(yaw)
        lx, ly = math.cos(a) * dx + math.sin(a) * dy, -math.sin(a) * dx + math.cos(a) * dy
        qc = math.degrees(math.atan2(ly, lx)); q = leg_ik(math.hypot(lx, ly), zb)
        if q is None: return None
        out[n] = (min(jmargin(*q), qc - LIM["c"][0], LIM["c"][1] - qc), qc, q[0], q[1], (fx_, fy_))
    return out
def low_world(th, H0, sol):
    """Просвет по сеткам для позы с поворотом ног."""
    low = []
    for nm, v in RIGID:
        if "/coxa_bracket" in nm or "/femur_servo" in nm: continue
        low.append((float(world(v, th, H0)[:, 2].min()), nm))
    for n, (_, qc, qf, qk, _) in sol.items():
        for link, parts in M.leg_assembly(n, qc, qf, qk).items():
            for nm, m in parts:
                if nm != "foot": low.append((float(world(V(m), th, H0)[:, 2].min()), f"{n}/{nm}"))
    for s_ in "LR":
        for link, parts in M.claw_assembly(s_, *M.CLAW_TUCK).items():
            for nm, m in parts: low.append((float(world(V(m), th, H0)[:, 2].min()), f"клешня {s_}/{nm}"))
    return sorted(low)[:3]
NOSTEP = {}
for th in range(0, 31):
    cand = []
    for H0 in np.arange(25.0, 60.0, 1.0):
        for X0 in np.arange(-30.0, 30.5, 2.0):
            s = pose_world(th, H0, X0)
            if s is not None: cand.append((min(v[0] for v in s.values()), float(H0), float(X0), s))
    for jm, H0, X0, s in sorted(cand, key=lambda t: -t[0])[:12]:
        if jm < 5.0: break
        low = low_world(th, H0, s)
        if low[0][0] >= 3.0:
            legq = {n: (v[2], v[3]) for n, v in s.items()}; c, _ = com(legq); cw = world(c, th, H0)[0]
            sm = stab_margin([(v[4][0] - X0, v[4][1]) for v in s.values()], (cw[0], cw[1]))
            NOSTEP[th] = (jm, H0, X0, s, low, sm); break
    if th % 5 == 0 or th in (12, 13, 14, 16, 17, 18):
        v = NOSTEP.get(th)
        print(f"   нос +{th}°: " + (f"высота {v[1]:.0f}, сдвиг корпуса {v[2]:+.0f} мм, запас суставов {v[0]:.1f}°, просвет {v[4][0][0]:.1f} мм ({v[4][0][1]}), устойчивость {v[5]:.1f} мм" if v else "нет позы (запас суставов ≥ 5°, просвет ≥ 3 мм)"))
TH_NS = max(NOSTEP); v = NOSTEP[TH_NS]
print(f"   ИТОГ без перестановки стоп: нос до +{TH_NS}° (высота {v[1]:.0f}, сдвиг {v[2]:+.0f} мм, запас суставов {v[0]:.1f}°, просвет {v[4][0][0]:.1f} мм)")
for n, (m, qc, qf, qk, _) in v[3].items(): print(f"    {n}: поворот {qc:+5.1f}°, бедро {qf:+6.1f}°, колено {qk:+7.1f}°, запас {m:4.1f}°")
POSES["нос макс без шага"] = {"th": float(TH_NS), "H0": v[1], "X0": v[2], "joint_margin": v[0], "stab": v[5], "low": v[4][0][0], "low_part": v[4][0][1]}

print("\n=== 2б. «Сесть на хвост»: что коснётся стола первым и какая нужна пятка ===")
for th in (15, 20, 25, 30):
    pts_ = sorted((float(world(v_, th, 0.0)[:, 2].min()), nm) for nm, v_ in RIGID)
    zmin = pts_[0][0]; need = (zmin - 2.0 + 70.0 * math.sin(rad(th))) / math.cos(rad(th))
    print(f"   {th}°: ниже всего " + "; ".join(f"{nm} ({z - zmin:+.1f} мм)" for z, nm in pts_[:3]) + f" → пятка под хвостом (x = −70) должна висеть до z = {need:.1f} мм (основания ног в стойке: −21,4; до стола лёжа на станции {ZJ - M.REST_DROP - 21.4:.1f} мм)")
TH_SIT = None; PSIT = None

print("\n=== 3. Ходьба и поворот с поднятым носом (копия gait.py рабочей копии, 100 фаз шага) ===")
geo = GAIT.load(os.path.join(HERE, "src", "mini_geometry.json"))
for nm, vel in (("поворот на месте 40 °/с", (0, 0, rad(40))), ("вперёд 60 мм/с", (60, 0, 0)), ("вбок 40 мм/с", (0, 40, 0))):
    row = []
    for p in (0, 3, 5, 8, 10):
        worst = 99.0
        for k in range(100):
            feet = GAIT.foot_targets(geo, k / 100, vel, 0.30, 12.0, 0.0, rad(-p), True)
            for n, (x, y, h) in feet.items():
                qc, qf, qk = (math.degrees(v) for v in GAIT.leg_ik(geo, n, (x, y), h))
                worst = min(worst, qc - LIM["c"][0], LIM["c"][1] - qc, jmargin(qf, qk))
        row.append(f"нос +{p}°: {worst:+.1f}°")
    print(f"   {nm}: наименьший запас суставов — " + "; ".join(row))

print("\n=== 4. Что видит камера: варианты ===")
print(f"лицо целиком = ±{FACE_HALF:.0f} мм от середины, запас от края кадра {EDGE}°; дистанция — по горизонтали от объектива до лица")
print(f"сидящий: лицо {SEATED} мм над столешницей; стоящий: {STANDING} мм (рост 1,6–1,8 м, стол 0,75–0,90 м)")
ZONE0 = grasp_zone(0.0, ZJ); print(f"зона захвата у стола в стойке (кончики губок, от начала координат вперёд): {ZONE0[0]:.0f}–{ZONE0[1]:.0f} мм")
P10, PD, P6 = POSES["нос+10"], POSES["нос-10"], POSES["нос макс 6 ног"]
def row(label, th, H0, **kw):
    cs = cam_state(th, H0, **kw); zone = grasp_zone(th, H0)
    r = {"label": label, "cam": cs, "seated": {h: face_range(cs, h) for h in SEATED}, "standing": {h: face_range(cs, h) for h in STANDING},
         "table_from": table_from(cs), "zone": zone, "th": th, "H0": H0}
    print(f"  [{label}] объектив {cs['h']:.0f} мм над столом, кадр по высоте {cs['lo']:+.1f}…{cs['hi']:+.1f}°, по ширине ±{cs['hfov'] / 2:.1f}°")
    print("      сидящий:  " + "; ".join(f"лицо {h} мм — {fmt_range(r['seated'][h])}" for h in SEATED))
    print("      стоящий:  " + "; ".join(f"лицо {h} мм — {fmt_range(r['standing'][h])}" for h in STANDING))
    print("      клешни:   " + jaws_text(cs, zone))
    return r
VAR = {}
UP = f"нос +{TH_UP6}° (предел ног)"
print("\n— СЕЙЧАС: камера −15°, кадр лёжа (102° × 67°)")
VAR["0"] = [row("стойка", 0, ZJ), row("нос +10° (face-id)", 10, ZJ)]
print("\n— ВАРИАНТ А: только позы ног (камера −15°, как есть)")
VAR["A"] = [row("стойка", 0, ZJ), row("нос +10° (face-id)", 10, ZJ), row(UP, TH_UP6, P6["H0"])]
print("\n— ВАРИАНТ Б: камеру в голове поставить прямо (0°), кадр лёжа")
VAR["B"] = [row("нос −10° (захват)", -10, ZJ, cam_up=0.0), row("стойка", 0, ZJ, cam_up=0.0), row("нос +10°", 10, ZJ, cam_up=0.0), row(UP, TH_UP6, P6["H0"], cam_up=0.0)]
for up in (0.0, 5.0, 10.0, 15.0):
    print(f"\n— ВАРИАНТ В: плату камеры повернуть на 90° (кадр стоя: 67° × 102°), наклон в голове {up:+.0f}°")
    VAR[f"C{up:.0f}"] = [row("нос −10° (захват)", -10, ZJ, cam_up=up, portrait=True), row("стойка", 0, ZJ, cam_up=up, portrait=True), row("нос +10°", 10, ZJ, cam_up=up, portrait=True),
                         row(UP, TH_UP6, P6["H0"], cam_up=up, portrait=True)]
print("\n— ВАРИАНТ Г: привод глаза кивает (ось поперёк), камера в голове прямо (0°), кадр лёжа")
VAR["D"] = [row(f"кивок {nod:+d}°", 0, ZJ, cam_up=0.0, nod=float(nod)) for nod in (-20, 0, 20, 35, 50)]

print("\n=== 5. По ширине: видны ли обе клешни (камера в левом глазу, y = +17) ===")
for qy in (8, 20):
    for qp, qe, nm in ((0, -33, "далеко у стола"), (30, -100, "близко у стола")):
        for s_ in "LR":
            tip = M.claw_points(s_, qy, qp, qe)[2]
            ang = math.degrees(math.atan2(abs(tip[1] - lb[1]), tip[0] - lb[0]))
            print(f"   клешня {s_}, поворот наружу {qy}°, {nm}: кончик ({tip[0]:.0f}; {tip[1]:.0f}; {tip[2]:.0f}) — {ang:.0f}° от оси: кадр лёжа ±51° {'да' if ang < 49 else 'НЕТ'}, кадр стоя ±33,5° {'да' if ang < 31.5 else 'НЕТ'}")

print("\n=== 6. Под каким углом снизу камера видит лицо (геометрия, от варианта не зависит) ===")
for h in SEATED + STANDING:
    print(f"   лицо {h} мм над столом: " + "; ".join(f"с {d / 1000:.1f} м — {math.degrees(math.atan2(h - 92, d)):.0f}°" for d in (300, 500, 700, 1000, 1500)))

def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, float) and (math.isinf(o) or math.isnan(o)): return None
    if isinstance(o, (np.floating, np.integer)): return float(o)
    return o
json.dump(clean({"zj": ZJ, "poses": POSES, "variants": VAR, "zone0": ZONE0, "th_up6": TH_UP6, "th_sit": TH_SIT, "th_ns": TH_NS,
                 "eye_top": eye_top + ZJ, "seated": SEATED, "standing": STANDING}),
          open(os.path.join(HERE, "results.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nготово: results.json")
