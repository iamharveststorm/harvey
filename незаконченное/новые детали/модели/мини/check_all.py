# -*- coding: utf-8 -*-
"""Полная проверка столкновений: КАЖДЫЙ экземпляр (6 ног, 2 клешни, 2 глаза) с каждым и с каждой неподвижной деталью.
harvey_mini_parts.check() смотрел только среднюю ногу и левую клешню, и передние ноги, стоявшие в приводах плеч, не видел.
  python check_all.py [файл проводов .pkl]     выход 1, если есть пересечение больше 0,5 мм³"""
import sys, os, math, pickle, itertools, functools, collections
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "код", "голова")]
import harvey_mini_parts as M
LEGS = list(M.G["mounts"]); TOL = 0.5; WIRES = sys.argv[1] if len(sys.argv) > 1 else ""
QC = [-20, -10, 0, 10, 20]; EYE = [-30, -25, -20, -15, -10, -5, 0]
CLAW = [(y, p, e) for y in (-10, -5, 0, 5, 8, 15, 20) for p in (-20, -10, 0, 10, 20, 30, 45, 50, 60, 75, 90)
        for e in (-130, -120, -100, -80, -60, -40, -20, 0, 20, 40, 60) if M.claw_ok(y, p, e)]
JAW = (-50, 10)
bb = lambda m: m.bounding_box()
far = lambda a, b: any(a[i] > b[i + 3] or b[i] > a[i + 3] for i in range(3))


@functools.lru_cache(None)
def fixed():
    f = dict(M.fixed_parts())
    if WIRES:
        for t, p, r in pickle.load(open(WIRES, "rb")):
            if len(p) > 1: f[f"провод {t} {len(f)}"] = M.U([M.rod(tuple(a), tuple(b), r) for a, b in zip(p, p[1:])])
    return f


@functools.lru_cache(4000)
def leg(n, c, f, k): return {q: M.U([m for _, m in v]) for q, v in M.leg_assembly(n, c, f, k).items()}
@functools.lru_cache(4000)
def claw(s, *p): return {q: M.U([m for _, m in v]) for q, v in M.claw_assembly(s, *p).items()}
@functools.lru_cache(40)
def eye(s, q): return {"eye": M.U([m for _, m in M.eye_assembly(s, q)["eye"]])}


def part(a): return {"leg": leg, "claw": claw, "eye": eye}[a[0]](*a[1:])
def own(a, q):
    """Неподвижный привод, на диске которого сидит это звено: их касание — посадка."""
    return {("leg", "coxa"): f"coxa_servo_{a[1]}", ("claw", "ay"): f"yaw_servo_{a[1]}", ("eye", "eye"): f"eye_servo_{a[1]}"}.get((a[0], q))


def vs_fixed(a):
    return [(f"{a[1]} {q}", k, a[2:], round(v, 1)) for q, m in part(a).items() for k, b in fixed().items()
            if k != own(a, q) and not far(bb(m), bb(b)) for v in [M.inter(m, b)] if v > TOL]
def vs_pair(ab):
    a, b = ab
    return [(f"{a[1]} {p}", f"{b[1]} {q}", (a[2:], b[2:]), round(v, 1)) for p, m in part(a).items() for q, k in part(b).items()
            if not far(bb(m), bb(k)) for v in [M.inter(m, k)] if v > TOL]
def itself(a):
    """Несоседние звенья одной цепи (соседние соединены приводом, их посадки проверяют tests/test_c036_fit.py)."""
    p = list(part(a).items())
    return [(f"{a[1]} {p[i][0]}", f"{a[1]} {p[j][0]}", a[2:], round(v, 1)) for i in range(len(p)) for j in range(i + 2, len(p))
            for v in [M.inter(p[i][1], p[j][1])] if v > TOL]


def gait_sets():
    """Настоящие углы шести ног в походке: 12 фаз, ход вперёд/назад/вбок/поворот/вместе, наклон и присед."""
    from harvey_head import gait as H
    g = H.load(); out = []
    for v in ((60, 0, 0), (-60, 0, 0), (0, 40, 0), (0, -40, 0), (0, 0, .8), (0, 0, -.8), (50, 0, .6), (50, 0, -.6), (0, 0, 0)):
        for dz, pitch in ((0, 0), (0, .12), (0, -.12)) + (() if any(v) else ((g.rest_drop / 2, 0), (g.rest_drop, 0))):      # правило 8
            for i in range(12 if any(v) else 1):
                ft = H.foot_targets(g, i / 12, v, .30, 12., dz, pitch, any(v))
                out.append(((v, dz, pitch, i), {n: tuple(round(math.degrees(q), 2) for q in H.leg_ik(g, n, (x, y), h)) for n, (x, y, h) in ft.items()}))
    return out
def gait_one(s):
    name, q = s; L = [("leg", n, *q[n]) for n in LEGS]; C = [("claw", s_, *M.CLAW_TUCK) for s_ in "LR"]; r = []; fl = {"LF": q["LF"][0], "RF": -q["RF"][0]}
    if min(fl.values()) >= -10: C += [("claw", s_, *q_) for s_ in "LR" for q_ in (M.CLAW_DOCK, M.CLAW_REST)]
    for a in L: r += vs_fixed(a) + itself(a)
    for a, b in list(itertools.combinations(L, 2)) + [(a, c) for a in L for c in C]: r += vs_pair((a, b))
    return r


def dock_one(dz):
    z = M.G["tib"] - M.G["fem"] * math.sin(math.radians(20)) - dz; r = []
    st = {"плита": M.dock_pad(), "башенка": M.dock_tower(), "крышка станции": M.dock_cover()}
    mv = {k: m for k, m in fixed().items()}
    for a in [("leg", n, 0, *M.leg_pose_for_drop(dz)) for n in LEGS] + [("claw", s, *M.CLAW_DOCK) for s in "LR"] + [("eye", s, q) for s in "LR" for q in EYE]:
        mv.update({f"{a[1]} {q} {a[2:] if a[0]=='eye' else ''}": m for q, m in part(a).items()})
    for k, m in mv.items():
        for j, b in st.items():
            v = M.inter(m.translate([0, 0, z]), b)
            if v > TOL: r.append((k, j, f"ниже на {dz:.1f}", round(v, 1)))
    return r


def run(ex, name, fn, jobs, chunk=8):
    bad = [h for r in ex.map(fn, jobs, chunksize=chunk) for h in r]; seen = collections.OrderedDict()
    for a, b, p, v in bad: seen.setdefault((a, b), []).append((v, p))
    print(f"{'ПЛОХО' if bad else 'чисто'}  {name}: положений {len(jobs)}, пересечений {len(bad)}", flush=True)
    for (a, b), v in seen.items(): print(f"    {a} × {b}: {len(v)} раз, до {max(v)[0]} мм³ при {max(v)[1]}")
    return len(bad)


def main():
    N = 0
    allleg = [(c, f, k) for c in QC for f, k in M.LEG_POSES]
    near = [(c, f, k) for c in QC for f, k in ((20, -110), (60, -130), (40, -110), (0, -90))]
    with ProcessPoolExecutor(12) as ex:
        N += run(ex, "6 ног × корпус, крышка, приводы, платы, провода", vs_fixed, [("leg", n, *q) for n in LEGS for q in allleg])
        N += run(ex, "6 ног сами с собой", itself, [("leg", n, *q) for n in LEGS for q in allleg])
        sgn = lambda n, c: c                                     # поворот везде против часовой; навстречу ≤ 20° (правило 3)
        def ok(a, b, qa, qb):                                    # a стоит впереди b
            t = (qa - qb) if a[0] == "L" else (qb - qa); return t <= 20
        N += run(ex, "соседние ноги с обеих сторон", vs_pair, [(("leg", a, *p), ("leg", b, *q)) for a, b in (("LF", "LM"), ("LM", "LB"), ("RF", "RM"), ("RM", "RB"))
                 for p in near for q in near if ok(a, b, p[0], q[0])], 20)
        N += run(ex, "ноги через корпус", vs_pair, [(("leg", a, *p), ("leg", b, *q)) for a, b in (("LF", "RF"), ("LM", "RM"), ("LB", "RB"), ("LF", "LB"), ("RF", "RB")) for p in near for q in near[::3]], 20)
        C = [(s, *q, j) for s in "LR" for q in CLAW for j in JAW]
        N += run(ex, "2 клешни × корпус и всё в нём", vs_fixed, [("claw", *c) for c in C])
        N += run(ex, "клешни сами с собой", itself, [("claw", *c) for c in C])
        N += run(ex, "клешни × передние ноги (правило 4)", vs_pair, [(("claw", *c), ("leg", n, *q)) for c in C for n in ("LF", "RF") if n[0] == c[0]
                 for c_ in (-20, -10, 0, 10, 20) if M.claw_leg_ok(c[1], -c_) for q in [(c_ if n[0] == "L" else -c_, f, k) for f, k in ((20, -110), (30, -115), (40, -110), (40, -120), (0, -90))]], 40)
        N += run(ex, "клешни × ноги другой стороны и средние", vs_pair, [(("claw", *c), ("leg", n, q, 20, -110)) for c in C for n in ("LF", "RF", "LM", "RM") if n != c[0] + "F" for q in (-20, 0, 20)], 40)
        N += run(ex, "клешня × клешня (правило 6)", vs_pair, [(("claw", "L", *a, -50), ("claw", "R", *b, -50)) for a in CLAW for b in CLAW if M.claw_pair_ok(a[0], b[0]) and (b[1:] in ((-10, 20), (20, -60), (75, 0), (-20, -130)) or a[1:] == b[1:])], 400)
        N += run(ex, "клешни × глаза", vs_pair, [(("claw", *c), ("eye", s, e)) for c in C for s in "LR" for e in EYE[::2]], 40)
        N += run(ex, "глаза × корпус", vs_fixed, [("eye", s, e) for s in "LR" for e in EYE], 1)
        N += run(ex, "глаз × глаз", vs_pair, [(("eye", "L", a), ("eye", "R", b)) for a in EYE for b in EYE])
        N += run(ex, "глаза × ноги (правило 7)", vs_pair, [(("eye", s, e), ("leg", n, *q)) for s in "LR" for e in EYE for n in LEGS for q in allleg], 40)
        N += run(ex, "походка целиком: все ноги, корпус, поджатые клешни", gait_one, gait_sets(), 4)
        arms = [tuple(p + (q - p) * k / 6 for p, q in zip(M.CLAW_TUCK, e)) for e in (M.CLAW_DOCK, M.CLAW_REST) for k in range(7)]
        N += run(ex, "руки: ходьба → станция и ходьба → лёжа, обе сразу", vs_pair, [(("claw", "L", *q), ("claw", "R", *q)) for q in arms] + [(("claw", s, *q), ("leg", n, c, *p)) for s in "LR" for q in arms for n in LEGS if n[0] == s for c in (-8, 0, 8) for p in ((20, -110), (35, -125))] + [(("claw", s, *q), ("eye", t, e)) for s in "LR" for q in arms for t in "LR" for e in EYE])
        N += run(ex, "станция: стоя, на полпути, лёжа", dock_one, [0., M.REST_DROP / 2, M.REST_DROP], 1)
    print("ИТОГО пересечений:", N); return N


if __name__ == "__main__":
    sys.exit(bool(main()))
