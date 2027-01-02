"""Проверка готовой Blender-сцены пошаговой сборки ноги."""
import importlib.util
import math
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("assembly_model", HERE / "make_leg_assembly.py")
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)


def assert_matrix(actual, expected, label, tolerance=1e-5):
    error = max(abs(actual[row][col] - expected[row][col]) for row in range(4) for col in range(4))
    assert error < tolerance, f"{label}: расхождение матрицы {error}"


def check_roots():
    names = ("stand", "coxa_servo", "coxa_link", "femur_servo", "femur_link", "knee_servo", "tibia", "foot")
    for name in names:
        root = bpy.data.objects[f"ASM_{name}"]
        assert_matrix(root.matrix_world, model.root_frame(name, 20, -110), name)
        assert not root.hide_render, f"{name}: скрыт в финале"
        assert all(not obj.hide_render for obj in root.children_recursive), f"{name}: скрыта часть узла"


def check_full_servos():
    assert model.DEFAULT_ROOT == HERE.parents[2], "Корень проекта привязан к старому расположению"
    expected_knee = [(-1, 0, 0), (0, 0, -1), (0, -1, 0)]
    assert model.COLS_KNEE == expected_knee, "Ориентация колена не совпадает с проверенным CAD"
    for name in ("coxa_servo", "femur_servo", "knee_servo"):
        children = {obj.name for obj in bpy.data.objects[f"ASM_{name}"].children_recursive}
        for suffix in ("mount_upper", "mount_lower", "plug_a", "plug_b"):
            assert f"SM_{name}_{suffix}" in children, f"{name}: нет {suffix} полного корпуса привода"


def check_coxa_insertion():
    scene = bpy.context.scene
    root = bpy.data.objects["ASM_coxa_servo"]
    final = model.root_frame("coxa_servo")
    scene.frame_set(157)
    assert_matrix(root.matrix_world, final, "привод поворота: конечное положение")
    scene.frame_set(115)
    expected = Matrix.Translation(model.mm(60, 0, 0)) @ final
    assert_matrix(root.matrix_world, expected, "привод поворота: горизонтальная вставка сбоку")


def check_cable():
    root = bpy.data.objects["ASM_coxa_cable"]
    assert_matrix(root.matrix_world, model.root_frame("coxa_servo"), "кабель привода поворота")
    assert not root.hide_render, "Кабель скрыт в финале"
    assert len([obj for obj in root.children_recursive if obj.name.startswith("SM_coxa_cable_wire_")]) == 3


def check_screws():
    groups = ("stand", "coxa_horn", "femur_end", "femur_horn", "knee_end", "tibia_horn")
    faces = ("working", "horn", "end", "horn", "end", "horn")
    spin = Matrix.Rotation(math.pi * 8, 4, "Z")
    number = 1
    for group, face in zip(groups, faces):
        for x, y in model.screw_positions(group, face):
            root = bpy.data.objects[f"SCR_M2_{number:02d}"]
            local, _ = model.screw_local(face, x, y, group)
            expected = model.group_frame(group, 20, -110) @ local @ spin
            assert_matrix(root.matrix_world, expected, root.name)
            assert not root.hide_render, f"{root.name}: скрыт в финале"
            number += 1
    assert number == 25, f"Винтов {number - 1}, ожидалось 24"


def check_foot():
    foot = bpy.data.objects["ASM_foot"]
    points = [obj.matrix_world @ Vector(corner) for obj in foot.children_recursive if obj.type == "MESH" for corner in obj.bound_box]
    lowest = min(point.z for point in points)
    assert abs(lowest) < 0.0006, f"Низ стопы {lowest * 1000:.3f} мм, должен быть на столе"


def main():
    scene = bpy.context.scene
    assert scene.frame_end == 2484, scene.frame_end
    assert scene.render.resolution_x == 1280 and scene.render.resolution_y == 720
    assert len([obj for obj in bpy.data.objects if obj.name.startswith("SCR_M2_") and obj.type == "EMPTY"]) == 24
    check_full_servos()
    check_coxa_insertion()
    scene.frame_set(2484)
    check_roots()
    check_screws()
    check_foot()
    check_cable()
    print("PASS: полные приводы, горизонтальная вставка, кабель JST, 8 узлов, 24 винта M2 и контакт стопы")


if __name__ == "__main__":
    main()
