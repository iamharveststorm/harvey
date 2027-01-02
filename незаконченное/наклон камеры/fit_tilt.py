"""Вариант Д: внутри головы качается только плата камеры (маленький привод), наклон глаза вбок остаётся.
Ось качания — через входной зрачок объектива (окно в лице почти не растёт) или через середину оправы объектива.
Проверяется по копии CAD: сколько платы выходит из полости головы на ходе, задевает ли экран, какое нужно окно, куда встаёт привод 1,7 г.
    uv run --offline --no-project --python 3.12 --with manifold3d==4.0.0 --with trimesh==5.2.6 --with numpy python fit_tilt.py > fit_tilt.log
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "src", "модели", "мини")]
import harvey_mini_parts as M
boxr, cyl, G, U = M.boxr, M.cyl, M.G, M.U
l = G["stalk"]; P0 = -15.0                               # нынешний наклон камеры в голове


def module():
    """Камера в своей системе: ось объектива x, передняя грань платы x = 0 (как в eye_camera)."""
    return (boxr(-1.12, 0, -12.5, 12.5, -9.46, 14.4) + boxr(0, 4.23, -5.4, 5.4, -5.4, 5.4) + cyl(8.3, 3.5, 4.15, 0, 0, "x")
            + boxr(0, 2.0, -4.45, 4.45, 0, 12.7) + boxr(-3.87, -1.12, -9.8, 9.8, -9.46, -3.75))


def placed(t, piv):
    """Камера при наклоне t (° вверх) вокруг оси y через точку piv (x от передней грани платы) на оси объектива.
    Точка оси закреплена там, где она стоит сейчас (наклон −15°)."""
    a = math.radians(P0); px, pz = M.CAM_X + piv * math.cos(a), l + piv * math.sin(a)      # где эта точка сейчас, система глаза
    return module().translate([-piv, 0, 0]).rotate([0, -t, 0]).translate([px, 0, pz]), (px, pz)


cavity = M._head(1.5, M.EYE_XB + 1.2, 40)
disp = M.display(1)
cb = cavity.bounding_box()
print(f"полость головы: x от {M.EYE_XB + 1.2:.1f} до лицевой пластины {M.EYE_XP:.1f}, y ±{cb[4]:.1f}, низ z = l{cb[2] - l:+.1f}; экран x {M.EYE_XD:.1f}…{M.EYE_XD + G['disp_t']:.1f}, низ z = l{disp.bounding_box()[2] - l:+.1f}")
chk = placed(P0, 7.0)[0]
print(f"проверка: при наклоне −15° модель совпадает с eye_camera() из CAD — разница {(chk - M.eye_camera()).volume() + (M.eye_camera() - chk).volume():.2f} мм³")

for piv, nm in ((7.0, "ось через входной зрачок (7 мм перед платой)"), (3.5, "ось через середину оправы (3,5 мм перед платой)"), (0.0, "ось в плоскости платы")):
    print(f"\n— {nm}")
    for t1 in (22.5, 28.5):
        ts = [P0 + (t1 - P0) * i / 12 for i in range(13)]
        ms = [placed(t, piv)[0] for t in ts]; (px, pz) = placed(P0, piv)[1]
        sw = U(ms); b = sw.bounding_box()
        out = (sw - cavity).volume(); dv = (sw ^ disp).volume()
        # объектив: передний торец оправы на ходе
        fronts = [placed(t, piv)[0].bounding_box()[3] for t in ts]
        lens_z = [(pz + (8.3 - piv) * math.sin(math.radians(t))) - l for t in ts]
        print(f"   ход −15…{t1:+.1f}° ({t1 - P0:.1f}°): габарит x {b[0]:.1f}…{b[3]:.1f}, z l{b[2] - l:+.1f}…l{b[5] - l:+.1f}; вне полости {out:.0f} мм³; в экране {dv:.1f} мм³")
        print(f"      назад за заднюю стенку полости: {max(0.0, M.EYE_XB + 1.2 - b[0]):.1f} мм; вниз за дно полости: {max(0.0, cb[2] - b[2]):.1f} мм; вперёд за лицевую пластину ({M.EYE_XP:.1f}): {max(0.0, max(fronts) - M.EYE_XP):.1f} мм")
        print(f"      центр торца объектива ходит по высоте на {max(lens_z) - min(lens_z):.1f} мм (от l{min(lens_z):+.1f} до l{max(lens_z):+.1f})")
        # окно в лицевой пластине (наружная грань x = EYE_XP + 1,5): лучи кадра ±33,5° по высоте от зрачка, зрачок Ø3
        xf = M.EYE_XP + 1.5; lo, hi = 1e9, -1e9
        for t in ts:
            a = math.radians(t); ex, ez = px + (7.0 - piv) * math.cos(a), pz + (7.0 - piv) * math.sin(a)
            lo = min(lo, ez + (xf - ex) * math.tan(math.radians(t - 33.5)) - 1.5); hi = max(hi, ez + (xf - ex) * math.tan(math.radians(t + 33.5)) + 1.5)
        a = math.radians(t1); ex, ez = px + (7.0 - piv) * math.cos(a), pz + (7.0 - piv) * math.sin(a)
        blk = math.degrees(math.atan2(l + M.EYE_DZ - G["disp_d"] / 2 - ez, M.EYE_XD + G["disp_t"] - ex))
        print(f"      окно в лице: по высоте от l{lo - l:+.1f} до l{hi - l:+.1f} ({hi - lo:.1f} мм; сейчас раструб Ø14 от l−9,9 до l+4,1); низ окна экрана l{M.EYE_DZ - (G['disp_d'] / 2 - 2):+.1f}")
        print(f"      верх кадра {t1 + 33.5:+.1f}°; нижний передний угол экрана закрывает лучи круче {blk:.0f}° → {'экран не мешает' if blk > t1 + 33.5 + 2 else 'ЭКРАН РЕЖЕТ КАДР'}")

# ---------- место для привода 1,7 г (13,5 × 6,2 × 20,1 по данным продавца, вал вдоль 20,1) за экраном ----------
print("\n— привод 1,7 г за экраном (вал поперёк, вдоль y; корпус 13,5 по высоте, 6,2 по глубине, 20,1 + качалка 3 по ширине)")
sw = U([placed(P0 + (22.5 - P0) * i / 12, 7.0)[0] for i in range(13)])
for z0 in (11.0, 13.0, 15.0, 17.0):
    for x0 in (M.EYE_XB + 1.2, M.EYE_XB + 1.2 + 2.0):
        sv = boxr(x0, x0 + 6.2, -11.55, 11.55, l + z0, l + z0 + 13.5)
        print(f"   низ привода l+{z0:.0f}, задняя грань x = {x0:.1f}: вне полости {(sv - cavity).volume():6.1f} мм³, в экране {(sv ^ disp).volume():5.1f}, в плате на ходе {(sv ^ sw).volume():6.1f} мм³")
