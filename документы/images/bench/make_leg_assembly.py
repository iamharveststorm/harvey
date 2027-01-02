"""Медленная сборка стенда ноги Харви мини из тех же CAD-деталей, что и для печати."""
import json
import math
import os
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

DEFAULT_ROOT = Path(__file__).resolve().parents[3]
ROOT = Path(os.environ.get("HARVEY_WORKSPACE", str(DEFAULT_ROOT)))
WORK = ROOT / ".tmp" / "leg_assembly"
FPS = 24
MM = 0.001
COX = 27.0
FEM = 30.0
ZJ = 48.0 - 30.0 * math.sin(math.radians(20.0))
HALF = 13.75
HORN_FACE = HALF + 3.8 + 0.2 + 4.0
END_FACE = HALF + 3.0

COLS_ZD = [(1, 0, 0), (0, -1, 0), (0, 0, -1)]
COLS_YB = [(1, 0, 0), (0, 0, -1), (0, 1, 0)]
COLS_KNEE = [(-1, 0, 0), (0, 0, -1), (0, -1, 0)]


def mm(x, y, z):
    return Vector((x * MM, y * MM, z * MM))


def translation(x, y, z):
    return Matrix.Translation(mm(x, y, z))


def rotation_y(degrees):
    return Matrix.Rotation(math.radians(degrees), 4, "Y")


def rotation_x(degrees):
    return Matrix.Rotation(math.radians(degrees), 4, "X")


def columns(cols):
    return Matrix(cols).transposed().to_4x4()


def link_frames(qf=0.0, qk=0.0):
    coxa = translation(0, 0, ZJ)
    femur = coxa @ translation(COX, 0, 0) @ rotation_y(-qf)
    tibia = femur @ translation(FEM, 0, 0) @ rotation_y(-qk)
    return coxa, femur, tibia


def root_frame(name, qf=0.0, qk=0.0):
    coxa, femur, tibia = link_frames(qf, qk)
    frames = {
        "stand": Matrix.Identity(4),
        "coxa_servo": coxa @ columns(COLS_ZD),
        "coxa_link": coxa,
        "femur_servo": coxa @ translation(COX, 0, 0) @ columns(COLS_YB),
        "femur_link": femur,
        "knee_servo": femur @ translation(FEM, 0, 0) @ columns(COLS_KNEE),
        "tibia": tibia,
        "foot": tibia,
    }
    return frames[name]


def group_frame(group, qf=0.0, qk=0.0):
    if group == "stand":
        return root_frame("coxa_servo", qf, qk)
    if group == "coxa_horn":
        return root_frame("coxa_link", qf, qk) @ columns(COLS_ZD)
    if group == "femur_end":
        return root_frame("coxa_link", qf, qk) @ translation(COX, 0, 0) @ columns(COLS_YB)
    if group == "femur_horn":
        return root_frame("femur_link", qf, qk) @ columns(COLS_YB)
    if group == "knee_end":
        return root_frame("femur_link", qf, qk) @ translation(FEM, 0, 0) @ columns(COLS_KNEE)
    if group == "tibia_horn":
        return root_frame("tibia", qf, qk) @ columns(COLS_KNEE)
    raise ValueError(group)


def collection(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def move_to_collection(obj, col):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    col.objects.link(obj)


def set_local(obj, parent, matrix):
    obj.parent = parent
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_basis = matrix


def material(name, color, roughness=0.45, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    return mat


def empty(name, col):
    obj = bpy.data.objects.new(name, None)
    col.objects.link(obj)
    obj.empty_display_size = 0.006
    return obj


def cube(name, parent, col, mat, size, center):
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    obj.name = name
    move_to_collection(obj, col)
    obj.scale = mm(*size)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    bevel = obj.modifiers.new("Небольшая фаска", "BEVEL")
    bevel.width = 0.00025
    bevel.segments = 3
    set_local(obj, parent, translation(*center))
    return obj


def cylinder(name, parent, col, mat, radius, depth, center, vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius * MM, depth=depth * MM)
    obj = bpy.context.object
    obj.name = name
    move_to_collection(obj, col)
    obj.data.materials.append(mat)
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    set_local(obj, parent, translation(*center))
    return obj


def import_stl(name, parent, col, mat):
    import struct
    raw = (WORK / f"{name}.stl").read_bytes()
    count = struct.unpack_from("<I", raw, 80)[0]
    vertices, faces = [], []
    for index in range(count):
        values = struct.unpack_from("<12fH", raw, 84 + index * 50)
        face = []
        for corner in range(3):
            offset = 3 + corner * 3
            face.append(len(vertices))
            vertices.append(tuple(value * MM for value in values[offset:offset + 3]))
        faces.append(face)
    mesh = bpy.data.meshes.new(f"SM_{name}_mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(f"SM_{name}", mesh)
    col.objects.link(obj)
    obj.data.materials.append(mat)
    set_local(obj, parent, Matrix.Identity(4))
    return obj


def make_servo(name, col, mats):
    root = empty(f"ASM_{name}", col)
    cube(f"SM_{name}_case", root, col, mats["case"], (23, 12, 27.5), (-5.8, 0, 0))
    cube(f"SM_{name}_rear", root, col, mats["rear"], (1.2, 12.2, 27.7), (-17.7, 0, 0))
    cube(f"SM_{name}_mount_upper", root, col, mats["case"], (23, 19, 9.0), (-5.8, 0, 9.25))
    cube(f"SM_{name}_mount_lower", root, col, mats["case"], (23, 19, 13.1), (-5.8, 0, -12.7))
    cube(f"SM_{name}_plug_housing", root, col, mats["rear"], (8.91, 10.1, 0.8), (-1.465, 0, -5.75))
    cube(f"SM_{name}_plug_a", root, col, mats["connector"], (5.76, 4.7, 3.3), (-1.92, -3.65, -7.8))
    cube(f"SM_{name}_plug_b", root, col, mats["connector"], (5.76, 4.7, 3.3), (-1.92, 3.65, -7.8))
    cylinder(f"SM_{name}_horn_work", root, col, mats["metal"], 6.5, 3.8, (0, 0, HALF + 1.9))
    cylinder(f"SM_{name}_horn_support", root, col, mats["metal"], 6.5, 3.8, (0, 0, -HALF - 1.9))
    cylinder(f"SM_{name}_shaft", root, col, mats["metal"], 3.2, 3.0, (0, 0, HALF + 3.3))
    return root


def make_cable(col, mats):
    root = empty("ASM_coxa_cable", col)
    cube("SM_coxa_cable_plug", root, col, mats["connector"], (5.76, 4.7, 3.1), (-1.92, -3.65, -10.95))
    for index, mat_name in enumerate(("wire_red", "wire_white", "socket")):
        x = -2.72 + index * 0.8
        data = bpy.data.curves.new(f"SM_coxa_cable_wire_{index}", "CURVE")
        data.dimensions = "3D"
        data.bevel_depth = 0.00035
        data.bevel_resolution = 2
        spline = data.splines.new("POLY")
        points = ((x, -3.65, -12.4), (x, -3.65, -20.5), (20.0, -3.65, -20.5), (32.0, -3.65, -15.0))
        spline.points.add(len(points) - 1)
        for point, coordinates in zip(spline.points, points):
            point.co = (*mm(*coordinates), 1.0)
        data.materials.append(mats[mat_name])
        obj = bpy.data.objects.new(f"SM_coxa_cable_wire_{index}", data)
        col.objects.link(obj)
        set_local(obj, root, Matrix.Identity(4))
    return root


def make_screw(index, col, mats):
    root = empty(f"SCR_M2_{index:02d}", col)
    cylinder(f"SCR_M2_{index:02d}_shaft", root, col, mats["metal"], 1.0, 6.0, (0, 0, -3.0), 32)
    cylinder(f"SCR_M2_{index:02d}_head", root, col, mats["metal"], 2.0, 1.5, (0, 0, 0.75), 48)
    cylinder(f"SCR_M2_{index:02d}_socket", root, col, mats["socket"], 0.85, 0.08, (0, 0, 1.53), 6)
    return root


def set_key(obj, frame, matrix):
    obj.location = matrix.to_translation()
    obj.rotation_euler = matrix.to_euler("XYZ")
    obj.keyframe_insert(data_path="location", frame=frame)
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def world_bounds(root):
    bpy.context.view_layer.update()
    points = []
    for obj in root.children_recursive:
        if obj.type in {"MESH", "CURVE"}:
            points.extend(obj.matrix_world @ Vector(corner) for corner in obj.bound_box)
    return points


def place_on_table(root, xy, matrix):
    root.matrix_world = matrix
    points = world_bounds(root)
    lowest = min(p.z for p in points)
    matrix = matrix.copy()
    matrix.translation = mm(xy[0], xy[1], -lowest / MM + 0.6)
    root.matrix_world = matrix
    return matrix


def animate_part(root, start, final, approach, staged):
    middle = Matrix.Translation(approach) @ final
    set_key(root, start, staged)
    set_key(root, start + 42, middle)
    set_key(root, start + 84, final)
    set_key(root, start + 96, final)


def screw_local(face, x, y, group):
    if face == "working":
        z = HORN_FACE if group != "stand" else HALF + 1.0
        return translation(x, y, z), Vector((0, 0, -1))
    return translation(x, y, -END_FACE) @ rotation_x(180), Vector((0, 0, 1))


def animate_screw(spec, start, staged):
    final = group_frame(spec["group"]) @ spec["local"]
    direction = (group_frame(spec["group"]).to_3x3() @ spec["direction"]).normalized()
    before = Matrix.Translation(-direction * 0.012) @ final
    spin = Matrix.Rotation(math.pi * 8, 4, "Z")
    set_key(spec["root"], start, staged)
    set_key(spec["root"], start + 18, before)
    set_key(spec["root"], start + 54, final @ spin)
    set_key(spec["root"], start + 60, final @ spin)
    spec["zero"] = final @ spin


def key_camera(camera, frame, position, target):
    camera.location = mm(*position)
    camera.rotation_euler = (mm(*target) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.keyframe_insert(data_path="location", frame=frame)
    camera.keyframe_insert(data_path="rotation_euler", frame=frame)


def add_light(name, col, position, energy, size, target=(20, 0, 20)):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    col.objects.link(obj)
    obj.location = mm(*position)
    obj.rotation_euler = (mm(*target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def screw_positions(group, face):
    if face == "horn":
        return [(5.0 * math.cos(math.radians(90 * k)), 5.0 * math.sin(math.radians(90 * k))) for k in range(4)]
    return [(x, y) for x in (-14.8, -5.8) for y in (-8.0, 8.0)]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 95
    scene.render.use_persistent_data = True
    scene.render.filepath = str(WORK / "frames720" / "frame_")
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -0.5
    scene.render.film_transparent = False
    if hasattr(scene, "eevee"):
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = 8

    cols = {name: collection(name) for name in ("COL_Stand", "COL_Servos", "COL_Printed", "COL_Screws", "COL_Stage", "COL_Cameras", "COL_Lights")}
    mats = {
        "printed": material("MAT_PETG_graphite", (0.035, 0.045, 0.055), 0.34),
        "stand": material("MAT_PLA_stand", (0.12, 0.15, 0.18), 0.45),
        "case": material("MAT_servo_case", (0.018, 0.020, 0.024), 0.32, 0.15),
        "rear": material("MAT_servo_rear", (0.045, 0.05, 0.055), 0.38, 0.25),
        "connector": material("MAT_JST_connector", (0.72, 0.69, 0.58), 0.5),
        "wire_red": material("MAT_wire_red", (0.45, 0.018, 0.012), 0.6),
        "wire_white": material("MAT_wire_white", (0.8, 0.8, 0.74), 0.6),
        "metal": material("MAT_metal", (0.62, 0.67, 0.72), 0.22, 0.9),
        "socket": material("MAT_socket", (0.008, 0.009, 0.01), 0.55),
        "foot": material("MAT_TPU", (0.012, 0.012, 0.014), 0.85),
        "table": material("MAT_table", (0.62, 0.49, 0.34), 0.65),
    }

    roots = {"stand": empty("ASM_stand", cols["COL_Stand"])}
    import_stl("leg_stand", roots["stand"], cols["COL_Stand"], mats["stand"])
    for name in ("coxa_servo", "femur_servo", "knee_servo"):
        roots[name] = make_servo(name, cols["COL_Servos"], mats)
    for name in ("coxa_bracket", "femur_link", "tibia", "foot"):
        key = "coxa_link" if name == "coxa_bracket" else name
        roots[key] = empty(f"ASM_{key}", cols["COL_Printed"])
        import_stl(name, roots[key], cols["COL_Printed"], mats["foot"] if name == "foot" else mats["printed"])

    stage_xy = {
        "coxa_servo": (35, -58), "coxa_link": (82, -58), "femur_servo": (128, -58),
        "femur_link": (35, 58), "knee_servo": (82, 58), "tibia": (128, 58), "foot": (163, 58),
    }
    staged = {}
    for name, root in roots.items():
        if name == "stand":
            root.matrix_world = root_frame(name)
            continue
        matrix = root_frame(name)
        matrix.translation = mm(*stage_xy[name], 0)
        staged[name] = place_on_table(root, stage_xy[name], matrix)
        set_key(root, 1, staged[name])
        set_key(root, 72, staged[name])

    cable = make_cable(cols["COL_Servos"], mats)
    cable_matrix = root_frame("coxa_servo")
    cable_matrix.translation = mm(55, -82, 0)
    staged_cable = place_on_table(cable, (55, -82), cable_matrix)
    set_key(cable, 1, staged_cable)
    set_key(cable, 72, staged_cable)

    screw_col = cols["COL_Screws"]
    specs = []
    group_plan = [
        ("stand", "working", "coxa_servo"),
        ("coxa_horn", "horn", "coxa_link"),
        ("femur_end", "end", "femur_servo"),
        ("femur_horn", "horn", "femur_link"),
        ("knee_end", "end", "knee_servo"),
        ("tibia_horn", "horn", "tibia"),
    ]
    for group, face, anchor in group_plan:
        for index, (x, y) in enumerate(screw_positions(group, face)):
            number = len(specs) + 1
            root = make_screw(number, screw_col, mats)
            local, direction = screw_local(face, x, y, group)
            matrix = group_frame(group) @ local
            matrix.translation = mm(stage_xy[anchor][0] - 7 + index * 4.5, stage_xy[anchor][1] + 18, 0)
            staged_screw = place_on_table(root, stage_xy[anchor], matrix)
            set_key(root, 1, staged_screw)
            set_key(root, 72, staged_screw)
            specs.append({"root": root, "group": group, "local": local, "direction": direction, "staged": staged_screw})

    camera_data = bpy.data.cameras.new("CAM_Assembly")
    camera = bpy.data.objects.new("CAM_Assembly", camera_data)
    cols["COL_Cameras"].objects.link(camera)
    scene.camera = camera
    camera.data.lens = 52
    camera.data.clip_start = 0.001
    camera.data.clip_end = 20

    bpy.ops.mesh.primitive_plane_add(size=2.0)
    table = bpy.context.object
    table.name = "SM_Table"
    move_to_collection(table, cols["COL_Stage"])
    table.data.materials.append(mats["table"])
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.8, 0.9, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.12
    scene.world = world
    add_light("LGT_Key", cols["COL_Lights"], (20, -100, 190), 2.2, 0.16)
    add_light("LGT_Fill", cols["COL_Lights"], (-100, 80, 100), 0.8, 0.14)
    add_light("LGT_Rim", cols["COL_Lights"], (140, 100, 160), 1.5, 0.12)

    def tree_visibility(root, at_frame, hidden):
        for obj in [root, *root.children_recursive]:
            obj.hide_render = hidden
            obj.keyframe_insert(data_path="hide_render", frame=at_frame)

    for root in roots.values():
        tree_visibility(root, 1, False)
    tree_visibility(cable, 1, False)
    for spec in specs:
        tree_visibility(spec["root"], 1, False)
    for name, root in roots.items():
        if name != "stand":
            tree_visibility(root, 73, True)
    tree_visibility(cable, 73, True)
    for spec in specs:
        tree_visibility(spec["root"], 73, True)

    labels = []
    previews = [1]
    key_camera(camera, 1, (280, -360, 290), (60, 0, 15))
    key_camera(camera, 72, (280, -360, 290), (60, 0, 15))
    labels.append({"start": 1, "end": 72, "title": "Сборка ноги Харви мини", "detail": "3 привода STS3032 — 5 печатных деталей — 24 винта M2"})
    frame = 73
    joints = [
        {"part": "coxa_servo", "group": "stand", "title": "Шаг 1 — привод поворота", "action": "Вдвинуть горизонтально со стороны ноги — пока без кабеля", "screw": "4 винта M2 снизу стойки в торец привода", "approach": mm(60, 0, 0), "part_cam": ((165, -210, 105), (20, 0, 38)), "screw_cam": ((75, -115, 28), (0, 0, 23)), "cable": True},
        {"part": "coxa_link", "group": "coxa_horn", "title": "Шаг 2 — кронштейн основания", "action": "Диск надеть на нижнюю качалку привода", "screw": "4 винта M2 — диск к качалке на Ø10 мм", "approach": mm(0, 0, -12), "part_cam": ((105, -140, 70), (8, 0, 25)), "screw_cam": ((90, -125, 48), (0, 0, 20))},
        {"part": "femur_servo", "group": "femur_end", "title": "Шаг 3 — привод бедра", "action": "Опорным торцем к вертикальной стенке кронштейна", "screw": "4 винта M2 через стенку в торец привода", "approach": mm(0, 35, 0), "part_cam": ((120, -150, 110), (27, 0, 38)), "screw_cam": ((105, -140, 90), (27, -8, 38))},
        {"part": "femur_link", "group": "femur_horn", "title": "Шаг 4 — бедро", "action": "Диск на рабочую качалку привода бедра", "screw": "4 винта M2 — диск к качалке на Ø10 мм", "approach": mm(0, 24, 0), "part_cam": ((125, 150, 110), (27, 8, 38)), "screw_cam": ((110, 135, 90), (27, 14, 38))},
        {"part": "knee_servo", "group": "knee_end", "title": "Шаг 5 — привод колена", "action": "Опорным торцем к пластине на конце бедра", "screw": "4 винта M2 через пластину в торец привода", "approach": mm(0, -35, 0), "part_cam": ((165, -150, 110), (57, 0, 38)), "screw_cam": ((155, 145, 90), (57, 12, 38))},
        {"part": "tibia", "group": "tibia_horn", "title": "Шаг 6 — голень", "action": "Диск на рабочую качалку привода колена", "screw": "4 винта M2 — диск к качалке на Ø10 мм", "approach": mm(0, -24, 0), "part_cam": ((165, -150, 95), (57, -12, 38)), "screw_cam": ((150, -135, 80), (57, -16, 38))},
    ]
    spec_index = 0
    for joint in joints:
        tree_visibility(roots[joint["part"]], frame, False)
        key_camera(camera, frame, *joint["part_cam"])
        animate_part(roots[joint["part"]], frame, root_frame(joint["part"]), joint["approach"], staged[joint["part"]])
        key_camera(camera, frame + 95, *joint["part_cam"])
        labels.append({"start": frame, "end": frame + 95, "title": joint["title"], "detail": joint["action"]})
        frame += 96
        previews.append(frame - 12)
        if joint.get("cable"):
            cable_final = root_frame("coxa_servo")
            direction = (cable_final.to_3x3() @ Vector((0, 0, 1))).normalized()
            cable_before = Matrix.Translation(-direction * 0.018) @ cable_final
            tree_visibility(cable, frame, False)
            key_camera(camera, frame, (70, 95, 90), (8, 4, 52))
            key_camera(camera, frame + 59, (70, 95, 90), (8, 4, 52))
            set_key(cable, frame, staged_cable)
            set_key(cable, frame + 24, cable_before)
            set_key(cable, frame + 60, cable_final)
            labels.append({"start": frame, "end": frame + 59, "title": "Шаг 1б — кабель привода", "detail": "JST 1,25 вставить до фиксации; провод уложить без натяга"})
            frame += 60
            previews.append(frame - 6)
        key_camera(camera, frame, *joint["screw_cam"])
        for screw_number in range(4):
            spec = specs[spec_index]
            tree_visibility(spec["root"], frame, False)
            animate_screw(spec, frame, spec["staged"])
            labels.append({"start": frame, "end": frame + 59, "title": joint["title"], "detail": f"{joint['screw']} — винт {screw_number + 1} из 4"})
            spec_index += 1
            frame += 60
        previews.append(frame - 6)

    tree_visibility(roots["foot"], frame, False)
    key_camera(camera, frame, (190, -130, 85), (93, 0, 38))
    animate_part(roots["foot"], frame, root_frame("foot"), mm(22, 0, 0), staged["foot"])
    labels.append({"start": frame, "end": frame + 95, "title": "Шаг 7 — стопа TPU", "detail": "Надеть на конец голени — винты не нужны"})
    frame += 96
    previews.append(frame - 12)

    stance_start = frame
    for name, root in roots.items():
        zero = root_frame(name)
        stance = root_frame(name, 20, -110)
        set_key(root, stance_start, zero)
        set_key(root, stance_start + 96, stance)
        set_key(root, stance_start + 120, stance)
    for spec in specs:
        final = group_frame(spec["group"], 20, -110) @ spec["local"] @ Matrix.Rotation(math.pi * 8, 4, "Z")
        set_key(spec["root"], stance_start, spec["zero"])
        set_key(spec["root"], stance_start + 96, final)
        set_key(spec["root"], stance_start + 120, final)
    key_camera(camera, stance_start, (215, -275, 180), (35, 0, 22))
    key_camera(camera, stance_start + 96, (215, -275, 180), (35, 0, 22))
    labels.append({"start": stance_start, "end": stance_start + 119, "title": "Вся конструкция собрана", "detail": "Плавно ставим ногу в рабочую позу"})
    frame += 120
    key_camera(camera, frame, (245, -260, 155), (35, 0, 22))
    key_camera(camera, frame + 119, (190, -300, 175), (35, 0, 22))
    labels.append({"start": frame, "end": frame + 119, "title": "Готово — нога на стенде", "detail": "До подачи питания проверить ход вручную — ничего не задевает"})
    frame += 120
    previews.extend([stance_start + 96, frame - 1])

    scene.frame_start = 1
    scene.frame_end = frame - 1
    scene.frame_set(1)
    scene.render.filepath = str(WORK / "frames720" / "frame_")
    (WORK / "frames720").mkdir(parents=True, exist_ok=True)
    (WORK / "preview").mkdir(parents=True, exist_ok=True)
    with open(WORK / "assembly_steps.json", "w", encoding="utf-8") as handle:
        json.dump({"fps": FPS, "frame_end": scene.frame_end, "labels": labels}, handle, ensure_ascii=False, indent=2)
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK / "assembly-leg-slow.blend"))
    print(f"SCENE_OK roots={len(roots)} screws={len(specs)} frames={scene.frame_end} seconds={scene.frame_end / FPS:.1f}")
    if os.environ.get("LEG_PREVIEW") == "1":
        scene.render.resolution_percentage = 50
        for number in sorted(set(previews)):
            scene.frame_set(number)
            scene.render.filepath = str(WORK / "preview" / f"preview_{number:04d}.jpg")
            bpy.ops.render.render(write_still=True)
        print("PREVIEWS_OK", len(set(previews)))


if __name__ == "__main__":
    main()
