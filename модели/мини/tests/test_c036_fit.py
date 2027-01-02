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


class WholeRobot(unittest.TestCase):
    def test_calibration_pose_is_clear(self):
        out = M.check_calib(verbose=False)
        self.assertEqual({k: v for k, v in out.items() if "×" in k and abs(v) > 0.5}, {})


if __name__ == "__main__":
    unittest.main()
