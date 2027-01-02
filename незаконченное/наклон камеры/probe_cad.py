"""Замер нужных чисел из текущей копии CAD (src/модели/мини/harvey_mini_parts.py, только чтение)."""
import sys, os, math, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "src", "модели", "мини")]
t0 = time.time()
import harvey_mini_parts as M
G = M.G
def V(m): return np.asarray(m.to_mesh().vert_properties)[:, :3]
def bb(m): return [round(v, 1) for v in m.bounding_box()]
print("импорт", round(time.time() - t0, 1), "с")
print("G:", {k: G[k] for k in ("cox", "fem", "tib", "foot_r", "a1", "fore", "arm_cox", "stalk", "body")})
print("CAM_PITCH", M.CAM_PITCH, "CAM_X", M.CAM_X, "EYE_LIM", M.EYE_LIM, "CLAW_TUCK", M.CLAW_TUCK, "zj", M.stand_zj())
e = M.eye_assembly("L", 0)["eye"]
for nm, m in e: print(" глаз L:", nm, bb(m))
fx = M.fixed_parts()
for k in ("chassis", "lid", "eye_cowl_L", "eye_nose_L"): print(" ", k, bb(fx[k]))
for i in range(M.N_EDGE): print("  edge", i, bb(fx[f"edge_{i}"]))
allfx = M.U(list(fx.values())); print(" весь корпус", bb(allfx))
v = V(allfx)
for x0, x1 in ((-70, -60), (-60, -50), (-50, -40), (-40, -20), (-20, 20), (20, 50), (50, 70)):
    s = v[(v[:, 0] >= x0) & (v[:, 0] < x1)]; print(f"  корпус x {x0}…{x1}: низ z = {s[:, 2].min():.1f}")
for n in ("LB", "LM", "LF"):
    a = M.leg_assembly(n, *M.STAND)
    for link, parts in a.items():
        for nm, m in parts: print(f"  {n} {link}/{nm}: {bb(m)}")
a = M.claw_assembly("L", *M.CLAW_TUCK)
for link, parts in a.items():
    for nm, m in parts: print(f"  клешня L {link}/{nm}: {bb(m)}")
print("tips TUCK", [tuple(round(c, 1) for c in p) for p in M.claw_points("L", *M.CLAW_TUCK[:3])])
print("масса", M.mass_report()["всего_г"], "г; время", round(time.time() - t0, 1), "с")
