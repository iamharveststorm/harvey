"""Посадка STS3032-C036 в стенд и ногу: зазоры, вставка, доступ к винтам. Запуск из модели/мини:
    C:\\venvs\\harvey-cad\\Scripts\\python.exe -m unittest discover -s tests -v"""
import importlib.util
import pathlib
import unittest

HERE = pathlib.Path(__file__).absolute().parent
spec = importlib.util.spec_from_file_location("mini", HERE.parent / "harvey_mini_parts.py")
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)


class ServoShape(unittest.TestCase):
    """Размеры — чертёж даташита C036, с. 6, и срезы STEP."""

    def test_envelope(self):
        b = M.HP.servo_body().bounding_box()
        self.assertAlmostEqual(b[5] - b[2], 37.2, delta=0.1)
        self.assertAlmostEqual(b[4] - b[1], 19.0, delta=0.01)

    def test_between_ribs_body_is_12_wide(self):
        b = (M.HP.servo_body() ^ M.boxr(-30, 30, -30, 30, -18, -6)).bounding_box()
        self.assertAlmostEqual(b[4] - b[1], 12.0, delta=0.01)

    def test_seat_plane(self):
        self.assertAlmostEqual(M.HT, 3.2, delta=0.05)


class LegFit(unittest.TestCase):
    def test_every_joint(self):
        for row in M.fit_report():
            with self.subTest(row["узел"]):
                self.assertLess(row["пересечение мм³"], 0.01)
                self.assertLess(row["винт и отвёртка мм³"], 0.01)
                self.assertGreaterEqual(row["резьба мм"], 1.5)
                self.assertGreaterEqual(row["опора головки %"], 60)
                # за качалкой — неподвижный корпус, за ребром — только место штекера
                self.assertGreaterEqual(row["запас за резьбой мм"], 0.5 if "качалка" in row["узел"] else 0.25)

    def test_side_clearance(self):
        for name, gap in M.side_gaps().items():
            with self.subTest(name):
                self.assertGreaterEqual(gap, 0.2)

    def test_stand_insertion(self):
        self.assertLess(M.stand_insertion(), 0.01)

    def test_servo_slides_into_plates(self):
        """Привод входит в кронштейн и бедро по своей оси на 15 мм, опорный диск не цепляет полоски."""
        for part, cols, x, sign in ((M.coxa_bracket(), M.COLS_YB, M.G["cox"], 1), (M.femur_link(), M.COLS_KNEE, M.G["fem"], -1)):
            sv = M.servo_at(cols, (x, 0, 0))
            self.assertLess(max(M.inter(sv.translate([0, sign * 0.5 * k, 0]), part) for k in range(31)), 0.001)

    def test_plug_space(self):
        self.assertEqual({k: v for k, v in M.plug_space().items() if v > 0.01}, {})


class HornOnRealServo(unittest.TestCase):
    """Диск живого привода (фото Storm, 2027-01-01): 4 отверстия через 90° на ~Ø10, головка винта по центру ~Ø5,3."""

    def test_centre_screw_head_passes(self):
        for name, part, cols, t, kind, *_ in [(j[0], j[1], j[2], j[3], "horn" if j[4] > 0 else "") for j in M.joints()] + M.body_joints() + [
                ("стебелёк — привод глаза", M.eye_stalk(1), M.eye_servo_body(1)[1], (-M.HALF - M.HT - 4.0, 0, 0), "horn")]:
            if kind == "horn":
                with self.subTest(name):
                    head = M.place(M.cyl(M.HEAD_H, 2.7, 0, 0, M.HALF + M.HT + M.HP.HUB_H + M.HEAD_H / 2), cols, t)
                    near = M.place(M.cyl(8, 8.0, 0, 0, M.HALF + M.HT + 4), cols, t)
                    self.assertLess(M.inter(part, head ^ near), 0.01)
                    self.assertLess(M.inter(part, M.servo_at(cols, t)), 0.01)

    def test_only_four_holes_are_used(self):
        self.assertEqual(len(M.HORN_XY), 4)


class BodyAndClawFit(unittest.TestCase):
    def test_every_joint(self):
        for row in M.body_report():
            with self.subTest(row["узел"]):
                self.assertLess(row["пересечение мм³"], 0.01)
                self.assertLess(row["винт и отвёртка мм³"], 0.01)
                self.assertGreaterEqual(row["резьба мм"], 1.5)
                self.assertGreaterEqual(row["опора головки %"], 60)
                if row["запас до корпуса мм"] is not None:
                    self.assertGreaterEqual(row["запас до корпуса мм"], 0.5)

    def test_body_goes_together(self):
        self.assertEqual({k: v for k, v in M.body_assembly_path().items() if v > 0.01}, {})

    def test_no_brittle_slivers_in_body(self):
        for z in (0.0, 10.0, 16.0):
            self.assertGreater(min(c.area() for c in M.chassis().slice(z).decompose()), 9.0)

    def test_plugs_fit_in_body(self):
        self.assertEqual({k: v for k, v in M.body_plug_space().items() if v > 0.01}, {})

    def test_parts_are_whole(self):
        for name, (fn, _, _) in M.PRINTED.items():
            with self.subTest(name):
                self.assertEqual(len(fn().decompose()), 1)


class RealBoards(unittest.TestCase):
    """Платы настоящих размеров: не задевают ничего и ставятся сверху, в порядке сборки."""

    def test_boards_touch_nothing(self):
        fx = M.fixed_parts(); boards = set(M.electronics())
        for a in boards:
            for b in fx:
                if a != b:
                    with self.subTest(f"{a} × {b}"):
                        self.assertLess(M.inter(fx[a], fx[b]), 0.01)

    def test_boards_go_in_from_above(self):
        ch = M.U([M.chassis()] + list(M.coxa_servos().values())); e = M.electronics()
        for name, m in {**e, "полка": M.deck()}.items():
            if name in M.UNDER_LID or name.startswith(("динамик", "USB", "шлейф", "штекер")): continue     # стоят в крышке, провода гнутся
            with self.subTest(name):
                dx, dy, h = M.BEFORE_SERVOS.get(name, (0, 0, 0)); wall = M.chassis() if h else ch
                way = [(0, 0, k) for k in range(0, int(h) + 1)] + [(dx * k / 4, dy * k / 4, h) for k in range(5)] + [(dx, dy, k) for k in range(int(h), 41, 2)]
                self.assertLess(max(M.inter(m.translate(list(t)), wall) for t in way), 0.01)

    def test_pi_screws_stay_off_cells(self):
        bat = M.electronics()["батарея 2S 18650"].bounding_box()[5]
        self.assertGreater(M.PI_Z + 1.4 - 5.0 - bat, 0.5)          # M2,5 × 5 через плату 1,4 мм


    def test_every_small_part_has_a_place(self):
        names = " ".join(M.electronics())
        for w in ("микрофон левый", "микрофон правый", "MAX98357A", "BMM150", "BMI270", "INA226", "кнопка 4", "выключатель нагрузки",
                  "движок питания", "предохранитель", "XT30", "конденсатор 1", "конденсатор 2", "конденсатор 3"):
            with self.subTest(w): self.assertIn(w, names)

    def test_lid_opens_to_microphones_and_thins_over_buttons(self):
        top = M.G["body"][5]; lid = M.lid()
        for n, (x, y, a, b, h) in M.UNDER_LID.items():
            probe = M.cyl(6, 0.4, x + a / 2, y + b / 2, top - 2)
            with self.subTest(n):
                if n.startswith("микрофон"): self.assertLess(M.inter(probe, lid), 0.01)
                if n.startswith("кнопка"): self.assertAlmostEqual(M.inter(probe, lid) / probe.slice(top - 2).area(), M.TOUCH_SKIN, delta=0.1)


class OutsideWiring(unittest.TestCase):
    """Датчики края настоящего размера с наклоном луча, приёмники и шлейф камеры."""

    def test_edge_boards_are_real_and_tilted(self):
        for i, m in enumerate(M.edge_sensors()):
            tall = 17.8 if i == 0 else 12.7; a = M.math.radians(M._tilt(i)); b = m.bounding_box()
            with self.subTest(i):
                self.assertAlmostEqual(m.volume(), 12.7 * 17.8 * 2.3, delta=1)
                self.assertAlmostEqual(b[5] - b[2], tall * M.math.cos(a) + 2.3 * M.math.sin(a), delta=0.1)

    def test_edge_beams_are_free(self):
        """Конус 18° каждого датчика не задевает корпус и руки, поджатые для ходьбы."""
        fx = M.U(list(M.fixed_parts().values()) + [m for s in "LR" for m in M._flat(M.claw_assembly(s, *M.CLAW_TUCK))])
        for i in range(6):
            with self.subTest(i): self.assertLess(M.inter(M.edge_beam(i), fx), 0.01)

    def test_middle_legs_clear_side_sensors(self):
        side = M.U(M.edge_sensors()[4:])
        for n in ("LM", "RM", "LB", "RB"):
            for qf, qk in M.LEG_POSES:
                for qc in M.LEG_QC:
                    with self.subTest((n, qc, qf, qk)):
                        self.assertLess(M.inter(M.U(M._flat(M.leg_assembly(n, qc, qf, qk))), side), 0.01)

    def test_ribbon_clears_everything_at_every_tilt(self):
        fx = M.fixed_parts()
        for q in range(0, -31, -5):
            rib = M.eye_ribbon(q)
            for k, m in fx.items():
                if k != "Pi Zero 2 W":
                    with self.subTest(f"{q}° × {k}"): self.assertLess(M.inter(rib, m), 0.01)
            self.assertLess(M.inter(rib, M.U([M.eye_stalk()] ).rotate([q, 0, 0]).translate(list(M.G["eye"][M.CAM_EYE]))), 0.01)

    def test_eyes_clear_covers(self):
        cover = M.U([M.eye_cowl(1), M.eye_nose(1), M.eye_cowl(-1), M.eye_nose(-1)])
        for q in (0, -10, -20, -30):
            e = M.U(M._flat(M.eye_assembly("L", q)))
            self.assertLess(M.inter(e, cover), 0.01); self.assertGreater(e.min_gap(cover, 2), 0.4)
            self.assertLess(M.inter(e, M.U(M._flat(M.eye_assembly("R", 0)))), 0.01)


class WholeRobot(unittest.TestCase):
    def test_calibration_pose_is_clear(self):
        out = M.check_calib(verbose=False)
        self.assertEqual({k: v for k, v in out.items() if "×" in k and abs(v) > 0.5}, {})


if __name__ == "__main__":
    unittest.main()
