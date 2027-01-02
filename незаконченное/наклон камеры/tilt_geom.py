"""Общая геометрия варианта Д (качается только плата камеры): числа и рычаги, без CAD. Система глаза: x вперёд, z вверх,
начало на оси наклона глаза вбок; l = 28 — высота оси объектива (по CAD). Используют tilt_head.py (CAD) и plot_tilt.py (картинка)."""
import math

L0 = 28.0                       # G["stalk"]
CAM_X = 5.9                     # передняя грань платы от оси диска (CAD)
P0, P1 = -15.0, 22.5            # ход наклона камеры, ° (вниз — как сейчас)
PIV = 7.0                       # ось качания — в 7 мм перед платой (входной зрачок)
AX = (CAM_X + PIV * math.cos(math.radians(P0)), L0 + PIV * math.sin(math.radians(P0)))      # ось качания в системе глаза
EYE_XD, DISP_T, EYE_DZ, DISP_D = CAM_X + 5.4, 4.5, 18.6, 24.0
EYE_XP = EYE_XD + 4.6           # задняя грань лицевой пластины
XB2 = -5.1                      # новая задняя стенка головы снаружи (была −1,8): за платой канал проводов экрана и щиток
DROP = 5.4                      # подбородок ниже на столько (плата уходит вниз на 4,9)
SERVO = dict(x0=-2.7, z0=L0 + 13.5, dx=6.2, dz=13.5, dy=20.1, horn=3.0)      # привод 1,7 г за экраном стоя: 6,2 в глубину, 13,5 по высоте, вал вдоль y (размеры — от продавца)
Y_ROD = 9.6                     # тяга и качалка в плоскости y = 9,3: между оправой объектива (±5,4) и ушком люльки (от 10,2)
BOARD_Z = (-9.46, 14.4)         # плата по высоте от оси объектива


def cam2eye(x, z, t):
    """Точка камеры (x от передней грани платы, z от оси объектива) → система глаза при наклоне t."""
    a = math.radians(t); u, w = x - PIV, z
    return AX[0] + u * math.cos(a) - w * math.sin(a), AX[1] + u * math.sin(a) + w * math.cos(a)


def _seg_dist(p, q, a, b):
    """Наименьшее расстояние между отрезками pq и ab (2D)."""
    def pt(p, a, b):
        vx, vz = b[0] - a[0], b[1] - a[1]; L2 = vx * vx + vz * vz
        s = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vz) / L2))
        return math.hypot(p[0] - a[0] - s * vx, p[1] - a[1] - s * vz)
    def cross(o, u, v): return (u[0] - o[0]) * (v[1] - o[1]) - (u[1] - o[1]) * (v[0] - o[0])
    if cross(p, q, a) * cross(p, q, b) < 0 and cross(a, b, p) * cross(a, b, q) < 0: return 0.0
    return min(pt(p, a, b), pt(q, a, b), pt(a, p, q), pt(b, p, q))


def elbow(axis, h, crank):
    """Колено качалки-крючка: на 60 % длины, повёрнуто от прямой на crank градусов."""
    a = math.radians(crank); vx, vz = (h[0] - axis[0]) * 0.6, (h[1] - axis[1]) * 0.6
    return axis[0] + vx * math.cos(a) - vz * math.sin(a), axis[1] + vx * math.sin(a) + vz * math.cos(a)


def _ok(h, q, axis, t, crank=0.0):
    """Качалка (axis–колено–h) и серьга (h–q) при наклоне t: не задевают плату и экран, остаются в полости (плоскость y = Y_ROD)."""
    bt, bb = cam2eye(-0.56, BOARD_Z[1], t), cam2eye(-0.56, BOARD_Z[0], t)          # середина толщины платы
    e = elbow(axis, h, crank); segs = ((axis, e), (e, h), (h, q))
    for a, b in segs:
        if _seg_dist(a, b, bt, bb) < 0.56 + 0.5 + 0.5: return False               # полплаты + полтяги + зазор
    zd = L0 + EYE_DZ - math.sqrt((DISP_D / 2) ** 2 - Y_ROD ** 2)                   # низ экрана в этой плоскости
    for s in range(11):
        for a, b in segs:
            x, z = a[0] + (b[0] - a[0]) * s / 10, a[1] + (b[1] - a[1]) * s / 10
            if x > EYE_XD - 1.0 and z > zd - 1.0: return False                    # экран
            if x < XB2 + 1.2 + 0.8 or x > EYE_XP - 0.8: return False              # задняя стенка, лицо
    return True


def linkage(n=10):
    """Перебор: какой конец привода с валом, точка на люльке, радиус качалки, длина серьги, сборка, изгиб крючка.
    Условия: ничего не задето на всём ходе, размах качалки 25…100°. Лучший — с наибольшим худшим углом передачи."""
    best = None
    for end, hax in (("снизу", (SERVO["x0"] + 3.1, SERVO["z0"] + 3.5)), ("сверху", (SERVO["x0"] + 3.1, SERVO["z0"] + SERVO["dz"] - 3.5))):
        for qm in [(0.7, z) for z in (5.0, 9.0, 13.4)] + [(-2.8, z) for z in (3.0, 8.0, 12.0)] + [(-1.5, 15.2), (-1.5, 15.8), (-2.2, 16.2), (-0.6, 15.6), (-3.0, 15.6)]:      # на ушке спереди, на рамке за платой или на выступе над верхним краем платы
            for r in (5.0, 6.0, 7.0, 8.0, 9.0):
                for br in (1, -1):
                    for crank in (0.0, 30.0, -30.0):
                        for i in range(15, 120, 5):
                            L = i / 10.0; angs = []; good = True; worst = 90.0
                            for k in range(n + 1):
                                t = P0 + (P1 - P0) * k / n; q = cam2eye(*qm, t)
                                dx, dz = q[0] - hax[0], q[1] - hax[1]; d = math.hypot(dx, dz)
                                c = (r * r + d * d - L * L) / (2 * r * d)
                                if abs(c) > 0.999: good = False; break
                                a = math.atan2(dz, dx) + br * math.acos(c); h = (hax[0] + r * math.cos(a), hax[1] + r * math.sin(a))
                                if not _ok(h, q, hax, t, crank): good = False; break
                                v1 = (h[0] - hax[0], h[1] - hax[1]); v2 = (q[0] - h[0], q[1] - h[1]); v3 = (q[0] - AX[0], q[1] - AX[1])
                                for u, w, lu, lw in ((v1, v2, r, L), (v2, v3, L, math.hypot(*v3))):
                                    ang = math.degrees(math.acos(max(-1, min(1, (u[0] * w[0] + u[1] * w[1]) / (lu * lw)))))
                                    worst = min(worst, 90 - abs(90 - ang))
                                angs.append(math.degrees(a))
                            if not good: continue
                            un = [angs[0]]
                            for a in angs[1:]: un.append(a + 360 * round((un[-1] - a) / 360))
                            span = max(un) - min(un)
                            if span > 100 or span < 25: continue
                            if best is None or worst > best["worst"]:
                                best = dict(end=end, hax=hax, qm=qm, r=r, br=br, L=L, crank=crank, a0=un[0], a1=un[-1], span=span, worst=worst, arm=math.hypot(qm[0] - PIV, qm[1]))
    return best


def horn_tip(lk, t):
    q = cam2eye(*lk["qm"], t); hax, r, L = lk["hax"], lk["r"], lk["L"]
    dx, dz = q[0] - hax[0], q[1] - hax[1]; d = math.hypot(dx, dz)
    a = math.atan2(dz, dx) + lk["br"] * math.acos(max(-1, min(1, (r * r + d * d - L * L) / (2 * r * d))))
    return (hax[0] + r * math.cos(a), hax[1] + r * math.sin(a)), q


RIB_EXIT = (-2.5, -9.46)        # шлейф выходит из разъёма вниз (система камеры)
RIB_ANCHOR = (3.5, L0 - 27.0)   # где шлейф закреплён в шейке (ниже канал как сейчас)


def ribbon(t, n=40):
    """Кривая шлейфа (кубическая Безье) от разъёма камеры до закрепления в шейке; возвращает точки, длину, наименьший радиус."""
    p0 = cam2eye(*RIB_EXIT, t); d0 = cam2eye(RIB_EXIT[0], RIB_EXIT[1] - 1, t); d0 = (d0[0] - p0[0], d0[1] - p0[1])
    p3 = RIB_ANCHOR; k = 7.0
    p1 = (p0[0] + k * d0[0], p0[1] + k * d0[1]); p2 = (p3[0], p3[1] + k)
    pts = []
    for i in range(n + 1):
        s = i / n; b = ((1 - s) ** 3, 3 * s * (1 - s) ** 2, 3 * s * s * (1 - s), s ** 3)
        pts.append(tuple(b[0] * p0[j] + b[1] * p1[j] + b[2] * p2[j] + b[3] * p3[j] for j in (0, 1)))
    ln = sum(math.hypot(a[0] - b_[0], a[1] - b_[1]) for a, b_ in zip(pts, pts[1:]))
    rmin = 1e9
    for a, b_, c in zip(pts, pts[1:], pts[2:]):
        A = math.hypot(b_[0] - a[0], b_[1] - a[1]); B = math.hypot(c[0] - b_[0], c[1] - b_[1]); C = math.hypot(c[0] - a[0], c[1] - a[1])
        ar = abs((b_[0] - a[0]) * (c[1] - a[1]) - (b_[1] - a[1]) * (c[0] - a[0])) / 2
        if ar > 1e-9: rmin = min(rmin, A * B * C / (4 * ar))
    return pts, ln, rmin


if __name__ == "__main__":
    print(linkage())
