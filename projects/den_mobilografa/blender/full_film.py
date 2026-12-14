"""
«Один день мобилографа. Уральск» — ПОЛНЫЙ АНИМАТИК в Blender (26 кадров, 72 с, 9:16, 24 fps).

Строит все локации одной сценой (каждая локация — в своей точке мира), персонажей-манекенов,
машину (car_assembly.py, сдвинута на 0:12), дрон, телефон с экранами, голо-монтаж, огонь,
и 30 камер, переключаемых маркерами SH01…SH26 по раскадровке SCENARIO.md.

  python full_film.py -- --save full_film.blend
  python full_film.py -- --stills st/ --frames 40,100,200
  python full_film.py -- --anim frames/ --scale 33 --samples 10 [--range 1-400]
Экраны и титры — картинки из ui/ (make_ui.py).
"""
import bpy
import bmesh
import math
import os
import random
import sys
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import car_assembly as CA  # noqa: E402
from car_assembly import (box, cylinder, lathe, material, mesh_obj, link, new_coll, fcurves,  # noqa: E402
                          gn_group, sock, math_node, vmath, map_range, ORANGE)

UI = os.path.join(HERE, "ui")
FPS = 24
END = 1728
T_CAR = 288
CYAN = (0.2, 0.85, 1.0)
rng = random.Random(21)

# локации (смещения в мире)
ROOM = Vector((-3000, 0, 0))
CITY = Vector((3000, 0, 0))
BRIDGE = Vector((6000, 0, 0))
HANGAR = Vector((9000, 0, 0))
HILL = Vector((12000, 0, 0))
ROOF = Vector((15000, 0, 0))
TITLE = Vector((18000, 0, 0))

# кадры по раскадровке: № → (начало, конец)
SH = {1: (1, 72), 2: (73, 120), 3: (121, 168), 4: (169, 240), 5: (241, 288), 6: (289, 360), 7: (361, 408),
      8: (409, 480), 9: (481, 528), 10: (529, 576), 11: (577, 648), 12: (649, 696), 13: (697, 768),
      14: (769, 840), 15: (841, 888), 16: (889, 936), 17: (937, 1032), 18: (1033, 1080), 19: (1081, 1152),
      20: (1153, 1200), 21: (1201, 1296), 22: (1297, 1392), 23: (1393, 1488), 24: (1489, 1584),
      25: (1585, 1656), 26: (1657, 1728)}

TELEPORT = {}   # имя объекта → кадры «прыжков» (предыдущий ключ станет CONSTANT)
CAMS = []       # (кадр, камера, имя маркера)
IMPACTS = []    # (кадр, амплитуда) для тряски камер


# ============================================================================ утилиты


class interp:
    """with interp('LINEAR'): новые ключи получают эту интерполяцию."""

    def __init__(self, kind):
        self.kind = kind

    def __enter__(self):
        e = bpy.context.preferences.edit
        self.old = e.keyframe_new_interpolation_type
        e.keyframe_new_interpolation_type = self.kind

    def __exit__(self, *a):
        bpy.context.preferences.edit.keyframe_new_interpolation_type = self.old


def key(obj, f, loc=None, rot=None, scale=None, tp=False):
    """Ключ трансформа (rot в градусах). tp=True — телепорт: прыжок без интерполяции."""
    if loc is not None:
        obj.location = loc
        obj.keyframe_insert("location", frame=f)
    if rot is not None:
        obj.rotation_euler = [math.radians(a) for a in rot]
        obj.keyframe_insert("rotation_euler", frame=f)
    if scale is not None:
        obj.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
        obj.keyframe_insert("scale", frame=f)
    if tp:
        TELEPORT.setdefault(obj.name, set()).add(f)


def kval(owner, path, f, value, kind="CONSTANT"):
    with interp(kind):
        setattr(owner, path, value)
        owner.keyframe_insert(path, frame=f)


def descendants(o):
    return [o] + list(o.children_recursive)


def visible(obj, ranges):
    """Объект (с детьми) виден только в диапазонах кадров [(a, b), ...]."""
    with interp("CONSTANT"):
        for o in descendants(obj):
            if o is not obj and any(fc.data_path == "hide_render" for fc in fcurves(o)):
                continue  # у ребёнка своя видимость (экраны телефона)
            o.hide_render = o.hide_viewport = True
            o.keyframe_insert("hide_render", frame=1)
            o.keyframe_insert("hide_viewport", frame=1)
            for a, b in ranges:
                for v, f in ((False, a), (True, b + 1)):
                    o.hide_render = o.hide_viewport = v
                    o.keyframe_insert("hide_render", frame=f)
                    o.keyframe_insert("hide_viewport", frame=f)


def finalize_teleports():
    for name, frames in TELEPORT.items():
        o = bpy.data.objects[name]
        for fc in fcurves(o):
            kps = fc.keyframe_points
            for i in range(len(kps) - 1):
                if any(abs(kps[i + 1].co.x - f) < 0.01 for f in frames):
                    kps[i].interpolation = "CONSTANT"


def all_fcurves():
    for act in bpy.data.actions:
        if hasattr(act, "layers") and len(act.layers):
            for layer in act.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        yield from cb.fcurves
        elif hasattr(act, "fcurves"):
            yield from act.fcurves


def shift_all_keys(df):
    for fc in all_fcurves():
        for kp in fc.keyframe_points:
            kp.co.x += df
            kp.handle_left.x += df
            kp.handle_right.x += df
        fc.update()


def uvsphere(name, r, loc=(0, 0, 0), scale=(1, 1, 1), mat=None, coll=None, seg=24):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    if mat:
        me.materials.append(mat)
    link(o, coll)
    o.location, o.scale = loc, scale
    return o


def plane(name, w, h, mat=None, coll=None, axis="XY", loc=(0, 0, 0), rot=(0, 0, 0), origin_left=False):
    x0, x1 = (0, w) if origin_left else (-w / 2, w / 2)
    if axis == "XY":      # нормаль +Z
        v = [(x0, -h / 2, 0), (x1, -h / 2, 0), (x1, h / 2, 0), (x0, h / 2, 0)]
    elif axis == "XZ":    # нормаль -Y
        v = [(x0, 0, -h / 2), (x1, 0, -h / 2), (x1, 0, h / 2), (x0, 0, h / 2)]
    else:                 # YZ, нормаль +X
        v = [(0, x0, -h / 2), (0, x1, -h / 2), (0, x1, h / 2), (0, x0, h / 2)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], [(0, 1, 2, 3)])
    me.uv_layers.new()
    for i, uv in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        me.uv_layers[0].data[i].uv = uv
    o = bpy.data.objects.new(name, me)
    if mat:
        me.materials.append(mat)
    link(o, coll)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def new_mat(name):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    return m, nt, nt.nodes["Material Output"]


def img_mat(name, file, strength=1.5, alpha=False):
    """Эмиссия картинкой. Возвращает (материал, сокет силы, сокет прозрачности-множителя)."""
    m, nt, out = new_mat(name)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(UI, file), check_existing=True)
    tex.extension = "CLIP"
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    fade = nt.nodes.new("ShaderNodeValue")
    fade.outputs[0].default_value = 1.0
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    if alpha:
        nt.links.new(tex.outputs["Alpha"], mul.inputs[0])
    else:
        mul.inputs[0].default_value = 1.0
    nt.links.new(fade.outputs[0], mul.inputs[1])
    nt.links.new(mul.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m, em.inputs["Strength"], fade.outputs[0]


def emit_mat(name, color, strength, alpha=1.0):
    m, nt, out = new_mat(name)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    if alpha < 1:
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = alpha
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m, em.inputs["Strength"]


def windows_mat(name, wall=(0.3, 0.29, 0.27), lit=0.0, lit_color=(1.0, 0.62, 0.3), share=0.45):
    """Бетон + сетка окон; доля share окон светится силой lit."""
    m = material(name, wall, rough=0.85)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])

    def M(op, a, bb=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, bb)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    u = M("DIVIDE", M("ADD", sep.outputs["X"], sep.outputs["Y"]), 3.2)
    v = M("DIVIDE", sep.outputs["Z"], 3.0)
    win = M("MULTIPLY", M("LESS_THAN", M("FRACT", u), 0.5),
            M("MULTIPLY", M("GREATER_THAN", M("FRACT", v), 0.3), M("LESS_THAN", M("FRACT", v), 0.8)))
    cell = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(M("FLOOR", u), cell.inputs["X"])
    nt.links.new(M("FLOOR", v), cell.inputs["Y"])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "3D"
    nt.links.new(cell.outputs[0], wn.inputs["Vector"])
    on = M("MULTIPLY", win, M("GREATER_THAN", wn.outputs["Value"], 1 - share))
    nt.links.new(M("MULTIPLY", on, lit), b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (*lit_color, 1)
    nt.links.new(M("SUBTRACT", 0.85, M("MULTIPLY", win, 0.75)), b.inputs["Roughness"])
    return m


def boxes_mesh(name, boxes, mat, coll):
    """Много коробок одним мешем: (cx, cy, z0, w, d, h)."""
    v, f = [], []
    for cx, cy, z0, w, d, h in boxes:
        i = len(v)
        for x in (cx - w / 2, cx + w / 2):
            for y in (cy - d / 2, cy + d / 2):
                for z in (z0, z0 + h):
                    v.append((x, y, z))
        f += [(i, i + 1, i + 3, i + 2), (i + 4, i + 6, i + 7, i + 5), (i, i + 4, i + 5, i + 1),
              (i + 2, i + 3, i + 7, i + 6), (i, i + 2, i + 6, i + 4), (i + 1, i + 5, i + 7, i + 3)]
    return mesh_obj(name, v, f, mat, coll)


def ground(name, center, size, mat, coll, z=0.0):
    s = size / 2
    c = center
    return mesh_obj(name, [(c.x - s, c.y - s, z), (c.x + s, c.y - s, z), (c.x + s, c.y + s, z), (c.x - s, c.y + s, z)],
                    [(0, 1, 2, 3)], mat, coll)


# ============================================================================ камеры


def camera(name, lens, f_start, marker=None, dof=None):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    cam.data.lens = lens
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 36
    cam.data.clip_start = 0.01
    cam.data.clip_end = 6000
    if dof:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = dof
    link(cam, C["CAMS"])
    CAMS.append((f_start, cam, marker or name.split("_")[1]))
    return cam


def look(cam, f, loc, tgt, roll=0.0, focus=None):
    loc, tgt = Vector(loc), Vector(tgt)
    e = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    e.rotate_axis("Z", math.radians(roll))
    prev = cam.get("_prev")
    if prev:
        e.make_compatible(Euler(prev))
    cam["_prev"] = list(e)
    cam.location = loc
    cam.rotation_euler = e
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    if cam.data.dof.use_dof:
        cam.data.dof.focus_distance = focus or (tgt - loc).length
        cam.data.dof.keyframe_insert("focus_distance", frame=f)


def child_of(obj, target, influence_keys=None, subtarget=None):
    c = obj.constraints.new("CHILD_OF")
    c.target = target
    c.inverse_matrix = Matrix.Identity(4)
    if influence_keys:
        with interp("CONSTANT"):
            for f, v in influence_keys:
                c.influence = v
                c.keyframe_insert("influence", frame=f)
    return c


# ============================================================================ персонажи


def build_human(prefix, jacket, pants, coll, skin=(0.5, 0.33, 0.24), hair=(0.02, 0.015, 0.012), glasses=True,
                sole=ORANGE):
    M = dict(jacket=material(prefix + "jacket", jacket, rough=0.6, coat=0.1),
             pants=material(prefix + "pants", pants, rough=0.8),
             skin=material(prefix + "skin", skin, rough=0.5),
             hair=material(prefix + "hair", hair, rough=0.7),
             shoe=material(prefix + "shoe", (0.02, 0.02, 0.022), rough=0.5),
             sole=material(prefix + "sole", sole, rough=0.4),
             glass=material(prefix + "glasses", (0.005, 0.005, 0.006), rough=0.05, metal=0.6))
    J = {}

    def emp(name, parent, loc):
        e = link(bpy.data.objects.new(prefix + name, None), coll)
        e.empty_display_size = 0.06
        e.parent = parent
        e.location = loc
        J[name] = e
        return e

    def part(o, parent):
        o.parent = parent
        return o

    root = emp("root", None, (0, 0, 0))
    root.empty_display_size = 0.4
    pelvis = emp("pelvis", root, (0, 0, 0.99))
    spine = emp("spine", pelvis, (0, 0, 0.04))
    part(box(prefix + "torso", (0.42, 0.25, 0.58), loc=(0, 0, 0.28), mat=M["jacket"], coll=coll, bevel=0.08), spine)
    part(box(prefix + "hipsM", (0.36, 0.22, 0.2), loc=(0, 0, -0.02), mat=M["pants"], coll=coll, bevel=0.07), pelvis)
    part(box(prefix + "sling", (0.07, 0.27, 0.62), loc=(0.05, -0.02, 0.3), rot=(0, math.radians(35), 0),
             mat=M["shoe"], coll=coll, bevel=0.02), spine)
    neck = emp("neck", spine, (0, 0, 0.58))
    part(cylinder(prefix + "neckM", 0.05, 0.1, 12, loc=(0, 0, 0.03), mat=M["skin"], coll=coll), neck)
    part(uvsphere(prefix + "head", 0.105, (0, 0.005, 0.15), (0.9, 1.0, 1.15), M["skin"], coll), neck)
    part(uvsphere(prefix + "hairM", 0.108, (0, -0.012, 0.185), (0.93, 1.02, 0.85), M["hair"], coll), neck)
    if glasses:
        g = part(box(prefix + "glassesM", (0.17, 0.02, 0.045), loc=(0, 0.1, 0.165), mat=M["glass"], coll=coll,
                     bevel=0.012), neck)
        J["glasses"] = g
    for s, sx in (("L", -1), ("R", 1)):
        sh = emp("sh" + s, spine, (0.26 * sx, 0, 0.5))
        part(cylinder(prefix + "uarm" + s, 0.06, 0.33, 16, loc=(0, 0, -0.15), mat=M["jacket"], coll=coll), sh)
        el = emp("el" + s, sh, (0, 0, -0.31))
        part(cylinder(prefix + "farm" + s, 0.05, 0.29, 16, loc=(0, 0, -0.14), mat=M["jacket"], coll=coll), el)
        hd = emp("hand" + s, el, (0, 0, -0.3))
        part(uvsphere(prefix + "handM" + s, 0.046, (0, 0.01, -0.03), (0.8, 0.6, 1.25), M["skin"], coll, 12), hd)
        hp = emp("hip" + s, pelvis, (0.11 * sx, 0, -0.02))
        part(cylinder(prefix + "thigh" + s, 0.08, 0.47, 16, loc=(0, 0, -0.23), mat=M["pants"], coll=coll), hp)
        kn = emp("kn" + s, hp, (0, 0, -0.46))
        part(cylinder(prefix + "shin" + s, 0.064, 0.45, 16, loc=(0, 0, -0.22), mat=M["pants"], coll=coll), kn)
        an = emp("an" + s, kn, (0, 0, -0.44))
        part(box(prefix + "shoe" + s, (0.11, 0.28, 0.075), loc=(0, 0.05, -0.02), mat=M["shoe"], coll=coll,
                 bevel=0.025), an)
        part(box(prefix + "sole" + s, (0.116, 0.29, 0.025), loc=(0, 0.05, -0.065), mat=M["sole"], coll=coll), an)
    return J


STAND = dict(z=0.99, spine=(0, 0, 0), neck=(0, 0, 0), shL=(0, 6, 0), shR=(0, -6, 0), elL=(8, 0, 0), elR=(8, 0, 0),
             hipL=(0, 0, 0), hipR=(0, 0, 0), knL=(0, 0, 0), knR=(0, 0, 0), anL=(0, 0, 0), anR=(0, 0, 0))
HOLD = dict(shR=(58, -4, 0), elR=(48, 0, 0))            # правая рука держит гимбал перед грудью
SIT = dict(z=0.55, spine=(-12, 0, 0), hipL=(85, 4, 0), hipR=(85, -4, 0), knL=(-78, 0, 0), knR=(-78, 0, 0),
           anL=(-5, 0, 0), anR=(-5, 0, 0), shL=(55, 8, 0), shR=(55, -8, 0), elL=(30, 0, 0), elR=(30, 0, 0))


def pose(J, f, d):
    for k, v in d.items():
        if k == "z":
            J["pelvis"].location.z = v
            J["pelvis"].keyframe_insert("location", index=2, frame=f)
            continue
        o = J[k]
        o.rotation_euler = [math.radians(a) for a in v]
        o.keyframe_insert("rotation_euler", frame=f)


def P(*dicts):
    out = {}
    for d in dicts:
        out.update(d)
    return out


def face(p0, p1):
    d = Vector(p1) - Vector(p0)
    return math.degrees(math.atan2(-d.x, d.y))


def locomotion(J, f0, f1, p0, p1, period=18, amp=26, run=False, hold=True, base_z=0.99, tp=False, extra=None):
    """Ходьба/бег по прямой p0→p1 с циклом конечностей. extra — поза, наложенная поверх."""
    rz = face(p0, p1)
    with interp("LINEAR"):
        key(J["root"], f0, loc=p0, rot=(0, 0, rz), tp=tp)
        key(J["root"], f1, loc=p1, rot=(0, 0, rz))
    for f in range(f0, f1 + 1, 2):
        ph = 2 * math.pi * (f - f0) / period
        s, c = math.sin(ph), math.cos(ph)
        k = 1.6 if run else 1.0
        d = dict(z=base_z - (0.06 if run else 0.025) * abs(c) - (0.05 if run else 0),
                 spine=(14 if run else 3, 0, 0),
                 hipL=(amp * k * s, 0, 0), hipR=(-amp * k * s, 0, 0),
                 knL=(-(8 + 38 * k * max(0, c)), 0, 0), knR=(-(8 + 38 * k * max(0, -c)), 0, 0),
                 shL=(-amp * 0.9 * k * s, 8, 0), elL=((70 if run else 15), 0, 0))
        if hold:
            d.update(HOLD if not run else dict(shR=(35, -6, 0), elR=(70, 0, 0)))
        else:
            d.update(shR=(amp * 0.9 * k * s, -8, 0), elR=((70 if run else 15), 0, 0))
        if extra:
            d.update(extra)
        pose(J, f, d)


# ============================================================================ реквизит


def build_phone(name, coll, screens, lying=False):
    """screens: [(картинка, кадр_вкл, кадр_выкл)]. Экран смотрит в -Y (на держащего)."""
    root = link(bpy.data.objects.new(name, None), coll)
    root.empty_display_size = 0.05
    body_m = material(name + "_body", (0.12, 0.09, 0.17), rough=0.25, metal=0.8)
    blk = material(name + "_black", (0.0, 0.0, 0.0), rough=0.05)
    parts = [box(name + "_body", (0.078, 0.0079, 0.161), mat=body_m, coll=coll, bevel=0.006),
             box(name + "_glass", (0.074, 0.001, 0.157), loc=(0, -0.0042, 0), mat=blk, coll=coll),
             box(name + "_bump", (0.035, 0.004, 0.036), loc=(-0.016, 0.0055, 0.056), mat=body_m, coll=coll,
                 bevel=0.004)]
    lens_m = material(name + "_lens", (0.0, 0.0, 0.0), rough=0.02, metal=0.5)
    for lx, lz in ((-0.025, 0.066), (-0.025, 0.047), (-0.008, 0.056)):
        parts.append(cylinder(name + "_lens", 0.0065, 0.004, 16, loc=(lx, 0.0078, lz), rot=(math.radians(90), 0, 0),
                              mat=lens_m, coll=coll))
    mats = {}
    for i, (img, a, b) in enumerate(screens):
        m, strength, _ = img_mat(f"{name}_scr{i}", img, 1.6)
        p = plane(f"{name}_scr{i}", 0.071, 0.153, m, coll, "XZ", loc=(0, -0.0049 - i * 0.00002, 0))
        p.parent = root
        visible(p, [(a, b)])
        mats[img] = (p, strength)
    for p in parts:
        p.parent = root
    if lying:
        root.rotation_euler = (math.radians(-90), 0, 0)
    return root, mats


def build_gimbal(name, coll, phone):
    root = link(bpy.data.objects.new(name, None), coll)
    root.empty_display_size = 0.08
    dark = material(name + "_m", (0.03, 0.03, 0.035), rough=0.35, metal=0.5)
    parts = [cylinder(name + "_handle", 0.019, 0.17, 20, loc=(0, 0, 0.02), mat=dark, coll=coll, bevel=0.004),
             box(name + "_motor", (0.05, 0.05, 0.05), loc=(0, 0, 0.13), mat=dark, coll=coll, bevel=0.01),
             box(name + "_arm", (0.015, 0.015, 0.09), loc=(0.04, 0, 0.17), mat=dark, coll=coll),
             box(name + "_clamp", (0.015, 0.014, 0.17), loc=(0.0, 0.016, 0.25), mat=dark, coll=coll, bevel=0.004)]
    for p in parts:
        p.parent = root
    phone.parent = root
    phone.location = (0, 0.0, 0.25)
    return root


def build_drone(coll):
    root = link(bpy.data.objects.new("DRONE", None), coll)
    root.empty_display_size = 0.2
    grey = material("M_drone", (0.06, 0.065, 0.07), rough=0.35, metal=0.3)
    blade = material("M_blade", (0.02, 0.02, 0.02), rough=0.4)
    box("DRONE_body", (0.09, 0.2, 0.07), mat=grey, coll=coll, bevel=0.02).parent = root
    box("DRONE_cam", (0.04, 0.03, 0.035), loc=(0, 0.11, -0.03), mat=material("M_dlens", (0, 0, 0), rough=0.05),
        coll=coll, bevel=0.008).parent = root
    arms = []
    for i, (sx, sy) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        piv = link(bpy.data.objects.new(f"DRONE_piv{i}", None), coll)
        piv.parent = root
        piv.location = (0.045 * sx, 0.07 * sy, 0.0)
        arm = box(f"DRONE_arm{i}", (0.16, 0.025, 0.02), loc=(0.08 * sx, 0, 0), mat=grey, coll=coll, bevel=0.006)
        arm.parent = piv
        tip = box(f"DRONE_tip{i}", (0.025, 0.025, 0.035), loc=(0.16 * sx, 0, 0.01),
                  mat=material(f"M_tip{i}", ORANGE, rough=0.4), coll=coll, bevel=0.006)
        tip.parent = piv
        prop = link(bpy.data.objects.new(f"DRONE_prop{i}", None), coll)
        prop.parent = piv
        prop.location = (0.16 * sx, 0, 0.035)
        for k in range(2):
            b = box(f"DRONE_blade{i}{k}", (0.13, 0.016, 0.003), rot=(0, 0, math.radians(90 * k)), mat=blade, coll=coll)
            b.parent = prop
        with interp("LINEAR"):
            key(prop, 1, rot=(0, 0, 0))
            key(prop, END, rot=(0, 0, 360 * 900 * (1 if i % 3 == 0 else -1)))
        arms.append((piv, sx, sy))
    return root, arms


def fold_drone(arms, f, folded):
    for piv, sx, sy in arms:
        key(piv, f, rot=(0, 0, (-80 * sx * sy) if folded else 0))


# ============================================================================ эффекты (Geometry Nodes)


def dust_system(name, bursts, coll, color=(0.42, 0.34, 0.25)):
    """Пыль: облака из полупрозрачных шаров, разлетаются с торможением. bursts=[(pos, кадр, кол-во)]."""
    m, nt, out = new_mat("M_" + name)
    pr = nt.nodes.new("ShaderNodeBsdfPrincipled")
    pr.inputs["Base Color"].default_value = (*color, 1)
    pr.inputs["Roughness"].default_value = 1.0
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.22
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(pr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p, f, n in bursts], [], [])
    a_s = me.attributes.new("start", "FLOAT", "POINT")
    a_c = me.attributes.new("count", "FLOAT", "POINT")
    for i, (p, f, n) in enumerate(bursts):
        a_s.data[i].value, a_c.data[i].value = f, n
    o = link(bpy.data.objects.new(name, me), coll)
    ng, gi, go = gn_group(name)
    L = ng.links
    life = 3.0
    m2p = ng.nodes.new("GeometryNodeMeshToPoints")
    L.new(gi.outputs["Geometry"], m2p.inputs["Mesh"])
    dup = ng.nodes.new("GeometryNodeDuplicateElements")
    dup.domain = "POINT"
    dup.inputs["Amount"].default_value = 40
    L.new(m2p.outputs["Points"], dup.inputs["Geometry"])
    st = ng.nodes.new("GeometryNodeInputNamedAttribute")
    st.data_type = "FLOAT"
    st.inputs["Name"].default_value = "start"
    cnt = ng.nodes.new("GeometryNodeInputNamedAttribute")
    cnt.data_type = "FLOAT"
    cnt.inputs["Name"].default_value = "count"
    tm = ng.nodes.new("GeometryNodeInputSceneTime")
    t = math_node(ng, "DIVIDE", math_node(ng, "SUBTRACT", tm.outputs["Frame"], st.outputs["Attribute"]), FPS)
    dead = math_node(ng, "ADD", math_node(ng, "LESS_THAN", t, 0.0), math_node(ng, "GREATER_THAN", t, life))
    dead = math_node(ng, "ADD", dead, math_node(ng, "GREATER_THAN", dup.outputs["Duplicate Index"],
                                                cnt.outputs["Attribute"]))
    dele = ng.nodes.new("GeometryNodeDeleteGeometry")
    dele.domain = "POINT"
    L.new(dup.outputs["Geometry"], dele.inputs["Geometry"])
    L.new(math_node(ng, "GREATER_THAN", dead, 0.5), dele.inputs["Selection"])
    rv = ng.nodes.new("FunctionNodeRandomValue")
    rv.data_type = "FLOAT_VECTOR"
    sock(rv.inputs, "Min", "VECTOR").default_value = (-1, -1, 0.05)
    sock(rv.inputs, "Max", "VECTOR").default_value = (1, 1, 0.6)
    L.new(dup.outputs["Duplicate Index"], sock(rv.inputs, "Seed"))
    sp_ = ng.nodes.new("FunctionNodeRandomValue")
    sp_.data_type = "FLOAT"
    sock(sp_.inputs, "Min", "VALUE").default_value = 1.5
    sock(sp_.inputs, "Max", "VALUE").default_value = 5.0
    L.new(dup.outputs["Duplicate Index"], sock(sp_.inputs, "ID"))
    v0 = vmath(ng, "SCALE", vmath(ng, "NORMALIZE", sock(rv.outputs, "Value", "VECTOR")),
               scale=sock(sp_.outputs, "Value", "VALUE"))
    drag = math_node(ng, "DIVIDE", math_node(ng, "SUBTRACT", 1.0, math_node(ng, "EXPONENT",
                                                                           math_node(ng, "MULTIPLY", t, -1.6))), 1.6)
    up = ng.nodes.new("ShaderNodeCombineXYZ")
    L.new(math_node(ng, "MULTIPLY", t, 0.25), up.inputs["Z"])
    setp = ng.nodes.new("GeometryNodeSetPosition")
    L.new(dele.outputs["Geometry"], setp.inputs["Geometry"])
    L.new(vmath(ng, "ADD", vmath(ng, "SCALE", v0, scale=drag), up.outputs[0]), setp.inputs["Offset"])
    ico = ng.nodes.new("GeometryNodeMeshIcoSphere")
    ico.inputs["Radius"].default_value = 0.3
    ico.inputs["Subdivisions"].default_value = 2
    inst = ng.nodes.new("GeometryNodeInstanceOnPoints")
    L.new(setp.outputs["Geometry"], inst.inputs["Points"])
    L.new(ico.outputs["Mesh"], inst.inputs["Instance"])
    grow = math_node(ng, "MULTIPLY", math_node(ng, "ADD", 0.4, math_node(ng, "MULTIPLY", t, 1.4)),
                     math_node(ng, "SUBTRACT", 1.0, math_node(ng, "POWER", math_node(ng, "DIVIDE", t, life), 3.0)))
    L.new(grow, inst.inputs["Scale"])
    smat = ng.nodes.new("GeometryNodeSetMaterial")
    smat.inputs["Material"].default_value = m
    L.new(inst.outputs["Instances"], smat.inputs["Geometry"])
    L.new(smat.outputs["Geometry"], go.inputs["Geometry"])
    o.modifiers.new("GN", "NODES").node_group = ng
    return o


def embers_system(name, center, size, coll, freeze=(1086, 1140), height=7.0, rise=1.4):
    """Искры-угольки над огнём. В bullet-time (freeze) время для них останавливается."""
    area = plane(name, size[0], size[1], None, coll, "XY", loc=center)
    ng, gi, go = gn_group(name)
    L = ng.links
    dist = ng.nodes.new("GeometryNodeDistributePointsOnFaces")
    dist.inputs["Density"].default_value = 9
    L.new(gi.outputs["Geometry"], dist.inputs["Mesh"])
    tm = ng.nodes.new("GeometryNodeInputSceneTime")
    fr = tm.outputs["Frame"]
    teff = math_node(ng, "ADD", math_node(ng, "MINIMUM", fr, freeze[0]),
                     math_node(ng, "MAXIMUM", math_node(ng, "SUBTRACT", fr, freeze[1]), 0.0))
    t = math_node(ng, "DIVIDE", teff, FPS)
    rv = ng.nodes.new("FunctionNodeRandomValue")
    rv.data_type = "FLOAT"
    r = sock(rv.outputs, "Value", "VALUE")
    z = math_node(ng, "MULTIPLY", math_node(ng, "FRACT", math_node(ng, "ADD", math_node(ng, "MULTIPLY", t, rise / height),
                                                                     r)), height)
    x = math_node(ng, "MULTIPLY", math_node(ng, "SINE", math_node(ng, "ADD", math_node(ng, "MULTIPLY", t, 2.3),
                                                                  math_node(ng, "MULTIPLY", r, 40.0))), 0.45)
    comb = ng.nodes.new("ShaderNodeCombineXYZ")
    L.new(x, comb.inputs["X"])
    L.new(z, comb.inputs["Z"])
    setp = ng.nodes.new("GeometryNodeSetPosition")
    L.new(dist.outputs["Points"], setp.inputs["Geometry"])
    L.new(comb.outputs[0], setp.inputs["Offset"])
    ico = ng.nodes.new("GeometryNodeMeshIcoSphere")
    ico.inputs["Radius"].default_value = 0.018
    inst = ng.nodes.new("GeometryNodeInstanceOnPoints")
    L.new(setp.outputs["Geometry"], inst.inputs["Points"])
    L.new(ico.outputs["Mesh"], inst.inputs["Instance"])
    L.new(math_node(ng, "SUBTRACT", 1.2, math_node(ng, "DIVIDE", z, height)), inst.inputs["Scale"])
    smat = ng.nodes.new("GeometryNodeSetMaterial")
    smat.inputs["Material"].default_value = emit_mat("M_ember", (1, 0.45, 0.1), 40)[0]
    L.new(inst.outputs["Instances"], smat.inputs["Geometry"])
    L.new(smat.outputs["Geometry"], go.inputs["Geometry"])
    area.modifiers.new("GN", "NODES").node_group = ng
    return area


def fire_material():
    m, nt, out = new_mat("M_fire")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.2, 2.2, 1.2)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Detail"].default_value = 6
    nz.inputs["Roughness"].default_value = 0.6
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])

    def M(op, a, b=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        n.use_clamp = op in ("MULTIPLY",)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    grad = M("POWER", M("SUBTRACT", 1.0, sep.outputs["Z"]), 1.3)
    edge = M("SINE", M("MULTIPLY", sep.outputs["X"], 3.1416))
    fire = M("MULTIPLY", M("MULTIPLY", M("SUBTRACT", nz.outputs["Fac"], 0.38), 4.0), M("MULTIPLY", grad, edge))
    fire = M("MULTIPLY", fire, 1.6)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.6, 0.05, 0.0, 1)
    ramp.color_ramp.elements[1].color = (1.0, 0.85, 0.4, 1)
    ramp.color_ramp.elements.new(0.5).color = (1.0, 0.35, 0.03, 1)
    nt.links.new(fire, ramp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(M("MULTIPLY", fire, 30.0) if False else M("ADD", M("MULTIPLY", fire, 1.0), 0.0), em.inputs["Strength"])
    em.inputs["Strength"].default_value = 1.0
    strength = nt.nodes.new("ShaderNodeMath")
    strength.operation = "MULTIPLY"
    nt.links.new(fire, strength.inputs[0])
    strength.inputs[1].default_value = 22.0
    nt.links.new(strength.outputs[0], em.inputs["Strength"])
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(M("MULTIPLY", fire, 2.5), mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m, nz.inputs["W"]


# ============================================================================ локации


def build_room(c):
    o = ROOM
    wall = material("M_room_wall", (0.33, 0.31, 0.3), rough=0.9)
    wood = material("M_desk", (0.16, 0.08, 0.04), rough=0.45)
    floor = material("M_floor", (0.12, 0.09, 0.07), rough=0.6)
    box("ROOM_floor", (5, 5, 0.1), loc=o + Vector((0, 0, -0.05)), mat=floor, coll=c)
    box("ROOM_ceiling", (5, 5, 0.1), loc=o + Vector((0, 0, 2.75)), mat=wall, coll=c)
    box("ROOM_wall_back", (5, 0.1, 2.8), loc=o + Vector((0, 2.3, 1.35)), mat=wall, coll=c)
    box("ROOM_wall_front", (5, 0.1, 2.8), loc=o + Vector((0, -2.3, 1.35)), mat=wall, coll=c)
    box("ROOM_wall_l", (0.1, 5, 2.8), loc=o + Vector((-2.3, 0, 1.35)), mat=wall, coll=c)
    box("ROOM_wall_r", (0.1, 5, 2.8), loc=o + Vector((2.3, 0, 1.35)), mat=wall, coll=c)
    box("ROOM_desk", (1.6, 0.8, 0.05), loc=o + Vector((0, 1.7, 0.75)), mat=wood, coll=c, bevel=0.01)
    for dx in (-0.75, 0.75):
        box(f"ROOM_leg{dx}", (0.05, 0.7, 0.75), loc=o + Vector((dx, 1.7, 0.375)), mat=wood, coll=c)
    # полоса утреннего солнца сквозь щель шторы
    beam = bpy.data.objects.new("ROOM_sunbeam", bpy.data.lights.new("ROOM_sunbeam", "AREA"))
    beam.data.shape = "RECTANGLE"
    beam.data.size, beam.data.size_y = 0.04, 1.6
    beam.data.energy = 900
    beam.data.color = (1.0, 0.7, 0.45)
    beam.data.spread = math.radians(8)
    beam.location = o + Vector((0.3, 2.0, 2.4))
    beam.rotation_euler = (math.radians(30), math.radians(-12), math.radians(20))
    link(beam, c)
    fill = bpy.data.objects.new("ROOM_fill", bpy.data.lights.new("ROOM_fill", "POINT"))
    fill.data.energy = 60
    fill.data.color = (0.5, 0.6, 1.0)
    fill.location = o + Vector((-1.5, -1, 2.2))
    link(fill, c)
    top = bpy.data.objects.new("ROOM_ceiling_light", bpy.data.lights.new("ROOM_ceiling_light", "AREA"))
    top.data.energy, top.data.size, top.data.color = 140, 1.2, (1.0, 0.8, 0.6)
    top.location = o + Vector((0.2, 0.9, 2.6))
    link(top, c)


def build_courtyard_home(c):
    """Подъезд многоэтажки у парковки (парковка и дома вокруг — из car_assembly)."""
    m = windows_mat("M_home", (0.42, 0.4, 0.37), lit=0.0)
    home = box("HOME_block", (32, 12, 15), loc=(-10, -17, 7.5), mat=m, coll=c)
    home.visible_shadow = False
    door_frame = material("M_doorframe", (0.05, 0.05, 0.05), rough=0.4, metal=0.6)
    box("HOME_canopy", (2.6, 1.4, 0.15), loc=(-6, -10.6, 2.6), mat=door_frame, coll=c)
    box("HOME_doorway", (1.4, 0.3, 2.3), loc=(-6, -11.05, 1.15), mat=material("M_dark", (0.005, 0.005, 0.005)), coll=c)
    door = box("HOME_door", (1.3, 0.06, 2.2), loc=(0.65, 0, 1.1), mat=material("M_door", (0.1, 0.12, 0.13), rough=0.4,
                                                                              metal=0.7), coll=c)
    hinge = link(bpy.data.objects.new("HOME_hinge", None), c)
    hinge.location = (-6.65, -10.88, 0)
    door.parent = hinge
    box("HOME_steps", (2.4, 1.0, 0.18), loc=(-6, -10.4, 0.09), mat=material("M_step", (0.35, 0.34, 0.32), rough=0.9),
        coll=c)
    return hinge


def build_city(c):
    """Уральск на рассвете: река Урал, кварталы, мост."""
    o = CITY
    g = material("M_city_ground", (0.07, 0.075, 0.06), rough=0.95)
    ground(("CITY_ground"), o, 5000, g, c)
    water = material("M_river", (0.01, 0.025, 0.035), rough=0.04, ior=1.33)
    river = lambda y: o.x + 160 * math.sin(y / 420.0)  # noqa: E731
    v, f = [], []
    for i, y in enumerate(range(-2500, 2501, 50)):
        xc = river(y)
        v += [(xc - 75, y, 0.08), (xc + 75, y, 0.08)]
        if i:
            f.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    mesh_obj("CITY_river", v, f, water, c)
    boxes = []
    for gx in range(-30, 31):
        for gy in range(-18, 40):
            x, y = o.x + gx * 38 + rng.uniform(-6, 6), gy * 38 + rng.uniform(-6, 6)
            if abs(x - river(y)) < 120 or rng.random() < 0.12:
                continue
            kind = rng.random()
            if kind < 0.45:
                boxes.append((x, y, 0, rng.uniform(8, 12), rng.uniform(8, 12), rng.uniform(4, 7)))
            elif kind < 0.85:
                boxes.append((x, y, 0, rng.uniform(25, 34), 12, 15))
            else:
                boxes.append((x, y, 0, 14, 14, rng.choice([27, 30, 36])))
    boxes_mesh("CITY_blocks", boxes, windows_mat("M_city_day", (0.36, 0.34, 0.31), lit=0.6, share=0.08), c)
    deck = material("M_bridge", (0.25, 0.25, 0.26), rough=0.8)
    box("CITY_bridge", (360, 16, 2.0), loc=(river(380), 380, 8), mat=deck, coll=c)
    for k in range(-3, 4):
        box(f"CITY_pier{k}", (5, 12, 8), loc=(river(380) + k * 45, 380, 3.5), mat=deck, coll=c)
    # утренний туман над рекой — полупрозрачные слои
    fog_m, _ = emit_mat("M_fog", (1.0, 0.82, 0.62), 0.25, alpha=0.18)
    for k in range(5):
        plane(f"CITY_fog{k}", 3000, 3000, fog_m, c, "XY", loc=(o.x, 0, 6 + k * 7)).visible_shadow = False


def build_bridge(c):
    o = BRIDGE
    ground("BRIDGE_ground", o, 4000, material("M_bank", (0.09, 0.08, 0.06), rough=0.95), c)
    water = material("M_river2", (0.01, 0.03, 0.04), rough=0.03, ior=1.33)
    mesh_obj("BRIDGE_river", [(o.x - 2000, -140, 0.1), (o.x + 2000, -140, 0.1), (o.x + 2000, 140, 0.1),
                              (o.x - 2000, 140, 0.1)], [(0, 1, 2, 3)], water, c)
    deck = material("M_deck", (0.05, 0.05, 0.055), rough=0.55)
    conc = material("M_concrete2", (0.35, 0.34, 0.32), rough=0.85)
    box("BRIDGE_deck", (14, 700, 0.8), loc=(o.x, 150, 9.6), mat=deck, coll=c)
    box("BRIDGE_under", (16, 700, 1.4), loc=(o.x, 150, 8.5), mat=conc, coll=c)
    line = material("M_lane", (0.8, 0.8, 0.75), rough=0.6)
    for k in range(0, 700, 12):
        box(f"BRIDGE_dash{k}", (0.15, 5, 0.02), loc=(o.x, -200 + k, 10.01), mat=line, coll=c)
    for sx in (-1, 1):
        box(f"BRIDGE_rail{sx}", (0.25, 700, 1.1), loc=(o.x + 7.1 * sx, 150, 10.55), mat=conc, coll=c)
        for k in range(0, 700, 28):
            cylinder(f"BRIDGE_lamp{sx}{k}", 0.07, 9, 10, loc=(o.x + 7.1 * sx, -200 + k, 14.5),
                     mat=material("M_pole", (0.1, 0.1, 0.1), rough=0.4, metal=0.8), coll=c)
    for k in range(-5, 6):
        box(f"BRIDGE_pier{k}", (6, 4, 9), loc=(o.x, k * 40, 4.5), mat=conc, coll=c)
    boxes = []
    for i in range(500):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(260, 1400)
        boxes.append((o.x + d * math.cos(a), 150 + d * math.sin(a), 0, rng.uniform(12, 34), 12,
                      rng.choice([6, 15, 15, 27])))
    boxes_mesh("BRIDGE_city", boxes, windows_mat("M_city_day2", (0.38, 0.35, 0.32), lit=0.6, share=0.08), c)
    fog_m, _ = emit_mat("M_fog2", (1.0, 0.8, 0.6), 0.25, alpha=0.12)
    for k in range(3):
        plane(f"BRIDGE_fog{k}", 3000, 3000, fog_m, c, "XY", loc=(o.x, 0, 1 + k * 3)).visible_shadow = False


def build_hangar(c):
    o = HANGAR
    sand = material("M_sand", (0.42, 0.34, 0.24), rough=0.95)
    ground("HANGAR_ground", o, 3000, sand, c)
    metal = material("M_rust", (0.22, 0.12, 0.07), rough=0.75, metal=0.5)
    steel = material("M_truss", (0.12, 0.12, 0.13), rough=0.5, metal=0.8)
    y0, y1, hw, h = -25, -55, 15, 12

    def wall(name, x, y, w, d, z0, z1):
        box(name, (w, d, z1 - z0), loc=(o.x + x, y, (z0 + z1) / 2), mat=metal, coll=c)

    # фасад: ворота x∈[-5,5] z<8, окно x∈[7,11] z∈[5.5,8.5]
    wall("HG_front_l", -10, y0, 10, 0.4, 0, h)
    wall("HG_front_mid", 0, y0, 10, 0.4, 8, h)
    wall("HG_front_r1", 6, y0, 2, 0.4, 0, h)
    wall("HG_front_r2", 9, y0, 4, 0.4, 0, 5.5)
    wall("HG_front_r3", 9, y0, 4, 0.4, 8.5, h)
    wall("HG_front_r4", 13, y0, 4, 0.4, 0, h)
    wall("HG_back_l", -10, y1, 10, 0.4, 0, h)
    wall("HG_back_r", 10, y1, 10, 0.4, 0, h)
    wall("HG_back_mid", 0, y1, 10, 0.4, 8, h)
    wall("HG_side_l", -hw, (y0 + y1) / 2, 0.4, 30, 0, h)
    wall("HG_side_r", hw, (y0 + y1) / 2, 0.4, 30, 0, h)
    for k in range(6):  # крыша полосами со щелями — лучи света внутрь
        box(f"HG_roof{k}", (30.8, 4.2, 0.3), loc=(o.x, y0 - 2.5 - k * 5, h + 0.15), mat=metal, coll=c)
    for k in range(7):
        box(f"HG_truss{k}", (30, 0.25, 0.6), loc=(o.x, y0 - 1 - k * 4.6, h - 1.2), mat=steel, coll=c)
        for sx in (-1, 1):
            box(f"HG_col{k}{sx}", (0.3, 0.3, h), loc=(o.x + 14.4 * sx, y0 - 1 - k * 4.6, h / 2), mat=steel, coll=c)
    crate = material("M_crate", (0.3, 0.2, 0.1), rough=0.8)
    for i, (x, y, s) in enumerate(((-0.7, -4.0, 1.1), (0.6, -4.2, 1.1), (0.0, -4.1, 1.1), (-0.1, -4.0, 2.1))):
        box(f"HG_crate{i}", (1.1, 1.1, 1.0), loc=(o.x + x, y, 0.5 if s < 2 else 1.5), mat=crate, coll=c, bevel=0.03)
    barrel = material("M_barrel", (0.08, 0.12, 0.1), rough=0.6, metal=0.4)
    for i in range(11):
        cylinder(f"HG_barrel{i}", 0.3, 0.9, 16, loc=(o.x - 8 + i * 1.6, -20.5, 0.45), mat=barrel, coll=c)
    for i in range(8):
        box(f"HG_pallet{i}", (1.2, 1.0, 0.6), loc=(o.x + rng.uniform(-13, 13), rng.uniform(-50, -30), 0.3),
            mat=crate, coll=c)
    # огонь: карточки пламени над бочками
    fm, w_sock = fire_material()
    flames = []
    for i in range(10):
        fl = plane(f"HG_flame{i}", 2.2, 5.5, fm, c, "XZ", loc=(o.x - 7.2 + i * 1.6, -20.3 + rng.uniform(-0.3, 0.3), 3.2))
        flames.append(fl)
    lights = []
    for i in range(4):
        L_ = bpy.data.objects.new(f"HG_firelight{i}", bpy.data.lights.new(f"HG_firelight{i}", "POINT"))
        L_.data.color = (1.0, 0.45, 0.12)
        L_.data.shadow_soft_size = 1.5
        L_.location = (o.x - 6 + i * 4, -19, 2.5)
        link(L_, c)
        lights.append(L_)
    embers_system("HG_embers", (o.x, -20.5, 0.5), (16, 2), c)
    return flames, w_sock, lights


def build_hill(c):
    o = HILL
    grass = material("M_steppe", (0.16, 0.12, 0.06), rough=0.95)
    n = 90
    v, f = [], []
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = (i - n / 2) * 8, (j - n / 2) * 8
            r = math.hypot(x, y)
            z = 0.0 if r < 16 else -min(60.0, ((r - 16) * 0.22) ** 1.25) + 0.6 * math.sin(x * 0.05) * math.cos(y * 0.07)
            v.append((o.x + x, o.y + y, z))
    for i in range(n):
        for j in range(n):
            a = i * (n + 1) + j
            f.append((a, a + n + 1, a + n + 2, a + 1))
    t = mesh_obj("HILL_terrain", v, f, grass, c, smooth=True)
    ground("HILL_ground", o, 5000, grass, c, z=-62)
    boxes = []
    for k in range(1600):
        a = rng.uniform(-1.6, 1.6) + math.pi * 0.5
        d = rng.uniform(380, 1800)
        boxes.append((o.x + d * math.cos(a), o.y + d * math.sin(a), -62, rng.uniform(10, 30), 12,
                      rng.choice([6, 15, 15, 27])))
    boxes_mesh("HILL_city", boxes, windows_mat("M_city_dusk", (0.2, 0.19, 0.18), lit=6.0, share=0.5), c)
    return t


def build_roof(c):
    o = ROOF
    roofm = material("M_roof", (0.12, 0.12, 0.12), rough=0.8)
    box("ROOF_slab", (30, 30, 1.0), loc=o + Vector((0, 0, -0.5)), mat=roofm, coll=c)
    box("ROOF_building", (30, 30, 79), loc=o + Vector((0, 0, -40.5)),
        mat=windows_mat("M_tower", (0.2, 0.2, 0.21), lit=4.0, share=0.35), coll=c)
    for name, sz, p in (("n", (30, 0.3, 1.1), (0, 15, 0.55)), ("s", (30, 0.3, 1.1), (0, -15, 0.55)),
                        ("e", (0.3, 30, 1.1), (15, 0, 0.55)), ("w", (0.3, 30, 1.1), (-15, 0, 0.55))):
        box("ROOF_parapet_" + name, sz, loc=o + Vector(p), mat=roofm, coll=c)
    for nm, p_, e_, col_ in (("key", (3, 14, 4), 900, (0.5, 0.65, 1.0)), ("rim", (-3, 13, 2.5), 500, (1.0, 0.55, 0.25)),
                             ("car", (2, 0, 5), 1500, (0.5, 0.6, 1.0))):
        L_ = bpy.data.objects.new("ROOF_" + nm, bpy.data.lights.new("ROOF_" + nm, "AREA"))
        L_.data.energy, L_.data.size, L_.data.color = e_, 3.0, col_
        L_.location = o + Vector(p_)
        L_.rotation_euler = (Vector(p_) * -1 + Vector((0, 8, 1))).to_track_quat("-Z", "Y").to_euler()
        link(L_, c)
    box("ROOF_vent", (2, 2, 1.6), loc=o + Vector((-9, -8, 0.8)), mat=roofm, coll=c)
    ground("ROOF_ground", o, 5000, material("M_night_ground", (0.03, 0.03, 0.035), rough=0.8), c, z=-80)
    boxes = []
    for gx in range(-28, 29):
        for gy in range(-10, 46):
            x, y = o.x + gx * 40 + rng.uniform(-5, 5), gy * 40 + rng.uniform(-5, 5)
            if abs(x - o.x) < 30 and abs(y) < 30:
                continue
            boxes.append((x, y, -80, rng.uniform(12, 32), rng.uniform(12, 20), rng.choice([10, 20, 30, 30, 50, 70])))
    boxes_mesh("ROOF_city", boxes, windows_mat("M_city_night", (0.08, 0.08, 0.09), lit=7.0, share=0.42), c)
    lamp_m, _ = emit_mat("M_street", (1.0, 0.6, 0.25), 25)
    for gx in range(-28, 29, 2):
        for gy in range(-10, 46, 2):
            uvsphere(f"ROOF_lamp{gx}_{gy}", 0.6, (o.x + gx * 40 + 20, gy * 40 + 20, -72), mat=lamp_m, coll=c, seg=8)


# ============================================================================ СБОРКА ФИЛЬМА

C = {}


def build():
    # --- 1) машина: сцена car_assembly, сдвинутая на 0:12
    CA.T0 = T_CAR
    scene = CA.build()
    shift_all_keys(T_CAR)
    scene.timeline_markers.clear()
    scene.frame_start, scene.frame_end = 1, END
    for n in ("SETS", "CHARS", "PROPS", "FX2"):
        C[n] = new_coll(n)
    C["CAMS"] = bpy.data.collections["CAMS"]
    car_parts = [o for o in bpy.data.collections["CAR_parts"].objects if o.parent is None]
    car = link(bpy.data.objects.new("CAR_ROOT", None), C["PROPS"])
    car.empty_display_size = 2.5
    for o in car_parts + [bpy.data.objects[n] for n in ("LIGHT_head-0.6", "LIGHT_head0.6")]:
        o.parent = car
    panels = {o.name[4:]: o for o in car_parts if o.name.startswith("CAR_") and o.type == "MESH"}
    door = panels["door_L"]
    door_final = door.location.copy()

    # маршрут на экране машины (виден с кадра 10 до выхода из машины)
    rm, _, _ = img_mat("M_car_route", "ui_route.png", 2.0)
    route = plane("CAR_route_screen", 0.16, 0.34, rm, C["PROPS"], "XZ", loc=(0.05, 0.27, 0.97), rot=(-15, 0, 90))
    route.rotation_euler = (math.radians(75), 0, math.radians(180))
    route.parent = car
    visible(route, [(550, 840)])

    # --- 2) окружение по локациям
    build_room(C["SETS"])
    home_hinge = build_courtyard_home(C["SETS"])
    build_city(C["SETS"])
    build_bridge(C["SETS"])
    flames, fire_w, fire_lights = build_hangar(C["SETS"])
    build_hill(C["SETS"])
    build_roof(C["SETS"])
    tb = material("M_black", (0, 0, 0), rough=1)
    for nm, sz, p in (("b", (8, 0.2, 8), (0, 3, 0)), ("f", (8, 0.2, 8), (0, -5, 0)), ("l", (0.2, 8, 8), (-4, -1, 0)),
                      ("r", (0.2, 8, 8), (4, -1, 0)), ("u", (8, 8, 0.2), (0, -1, 4)), ("d", (8, 8, 0.2), (0, -1, -4))):
        box("TITLE_" + nm, sz, loc=TITLE + Vector(p), mat=tb, coll=C["SETS"])

    # --- 3) герой, каскадёры, реквизит
    H = build_human("HERO_", (0.012, 0.012, 0.014), (0.05, 0.05, 0.055), C["CHARS"])
    S1 = build_human("STUNT1_", (0.17, 0.18, 0.12), (0.12, 0.12, 0.1), C["CHARS"], skin=(0.45, 0.3, 0.22),
                     glasses=False, sole=(0.05, 0.05, 0.05))
    S2 = build_human("STUNT2_", (0.15, 0.13, 0.1), (0.1, 0.1, 0.1), C["CHARS"], skin=(0.55, 0.38, 0.28),
                     glasses=False, sole=(0.05, 0.05, 0.05))
    phone, ph = build_phone("PHONE", C["PROPS"], [("ui_assemble.png", 241, 528), ("ui_cinematic.png", 841, 1176),
                                                 ("ui_kadr.png", 1177, 1200), ("ui_likes.png", 1489, END)])
    gimbal = build_gimbal("GIMBAL", C["PROPS"], phone)
    cl = gimbal.constraints.new("COPY_LOCATION")
    cl.target = H["handR"]
    cr = gimbal.constraints.new("COPY_ROTATION")
    cr.target = H["root"]
    visible(gimbal, [(1, 516), (803, END)])
    drone, darms = build_drone(C["PROPS"])
    desk_phone, dph = build_phone("PHONE_desk", C["PROPS"], [("ui_notify.png", 82, 140)], lying=True)
    hood_phone, hph = build_phone("PHONE_hood", C["PROPS"], [("ui_export.png", 1201, 1488)], lying=True)
    hood_phone.parent = car
    hood_phone.location = (0.0, 1.45, 0.885)
    hood_phone.rotation_euler = (math.radians(-90), 0, math.radians(180))
    visible(hood_phone, [(1201, 1488)])
    holder_phone, _ = build_phone("PHONE_holder", C["PROPS"], [("ui_route.png", 548, 840)])
    holder_phone.parent = car
    visible(holder_phone, [(529, 840)])

    # ======================================================================== СВЕТ ПО КАДРАМ
    sun = bpy.data.objects["LIGHT_sun"]
    sky = scene.world.node_tree.nodes.get("Sky Texture")
    bg = scene.world.node_tree.nodes["Background"].inputs["Strength"]
    moon = bpy.data.objects.new("LIGHT_moon", bpy.data.lights.new("moon", "SUN"))
    moon.data.color = (0.45, 0.6, 1.0)
    moon.data.angle = math.radians(1)
    moon.rotation_euler = Vector((0.3, -0.6, -0.6)).to_track_quat("-Z", "Y").to_euler()
    link(moon, C["SETS"])
    LIGHT = [  # кадр, направление солнца, сила, цвет, сила неба, луна
        (1, (0.05, -0.99, -0.06), 3.5, (1.0, 0.66, 0.42), 0.4, 0.0),
        (73, (0.05, -0.99, -0.06), 3.5, (1.0, 0.66, 0.42), 0.35, 0.0),
        (169, (0.25, 0.96, -0.12), 4.0, (1.0, 0.75, 0.55), 0.35, 0.0),
        (289, (-0.95, 0.12, -0.09), 4.5, (1.0, 0.8, 0.62), 0.35, 0.0),
        (481, (0.25, 0.96, -0.12), 4.0, (1.0, 0.75, 0.55), 0.35, 0.0),
        (577, (0.08, -0.99, -0.07), 3.8, (1.0, 0.7, 0.48), 0.4, 0.0),
        (769, (0.35, 0.88, -0.32), 4.5, (1.0, 0.86, 0.7), 0.45, 0.0),
        (1201, (-0.92, 0.38, -0.035), 3.2, (1.0, 0.45, 0.2), 0.3, 0.0),
        (1489, (0.0, 0.99, -0.12), 0.0, (1.0, 0.6, 0.4), 0.25, 0.8),
        (1657, (0.0, 0.99, -0.12), 0.0, (1.0, 0.6, 0.4), 0.0, 0.0),
    ]
    with interp("CONSTANT"):
        for f, d, e, col, bgs, mo in LIGHT:
            d = Vector(d).normalized()
            sun.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
            sun.keyframe_insert("rotation_euler", frame=f)
            sun.data.energy = e
            sun.data.color = col
            sun.data.keyframe_insert("energy", frame=f)
            sun.data.keyframe_insert("color", frame=f)
            moon.data.energy = mo
            moon.data.keyframe_insert("energy", frame=f)
            bg.default_value = bgs
            bg.keyframe_insert("default_value", frame=f)
            if sky is not None:
                try:
                    sky.sun_elevation = math.asin(-d.z) if e > 0 else math.radians(-6)
                    sky.sun_rotation = -math.atan2(-d.x, -d.y) + math.pi / 2
                    sky.keyframe_insert("sun_elevation", frame=f)
                    sky.keyframe_insert("sun_rotation", frame=f)
                except Exception:
                    pass

    # ======================================================================== АКТ 1
    # SH01 — город на рассвете, титр
    c1 = camera("CAM_SH01", 24, 1)
    look(c1, 1, CITY + Vector((-140, -820, 150)), CITY + Vector((60, 300, 0)))
    look(c1, 72, CITY + Vector((-90, -560, 112)), CITY + Vector((80, 380, -30)))
    tm, _, tfade = img_mat("M_title1", "title_uralsk.png", 3.0, alpha=True)
    title = plane("TITLE_uralsk", 0.75, 0.75 * 300 / 1080, tm, C["CAMS"], "XY", loc=(0, 0.42, -1.0))
    title.parent = c1
    with interp("LINEAR"):
        for f, v in ((14, 0.0), (26, 1.0), (66, 1.0), (72, 0.0)):
            tfade.default_value = v
            tfade.keyframe_insert("default_value", frame=f)

    # SH02 — телефон вибрирует на столе
    desk_p = ROOM + Vector((0.05, 1.62, 0.78))
    key(desk_phone, 1, loc=desk_p, rot=(-90, 0, 12))
    with interp("CONSTANT"):
        for f in range(82, 119, 2):
            j = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * 0.0018
            key(desk_phone, f, loc=desk_p + j, rot=(-90, 0, 12 + rng.uniform(-0.6, 0.6)))
        key(desk_phone, 120, loc=desk_p)
    c2 = camera("CAM_SH02", 100, 73, dof=1.6)
    look(c2, 73, desk_p + Vector((0.42, -0.36, 0.34)), desk_p, focus=0.65)
    look(c2, 120, desk_p + Vector((0.3, -0.26, 0.25)), desk_p, focus=0.47)

    # SH03a — рука хватает телефон
    arm = link(bpy.data.objects.new("PROP_arm", None), C["PROPS"])
    sleeve = material("M_sleeve", (0.012, 0.012, 0.014), rough=0.6)
    skin = bpy.data.materials["HERO_skin"]
    fa = cylinder("PROP_forearm", 0.05, 0.4, 16, loc=(0, -0.22, 0.05), rot=(90, 0, 0), mat=sleeve, coll=C["PROPS"])
    fa.rotation_euler = (math.radians(80), 0, 0)
    fa.parent = arm
    uvsphere("PROP_hand", 0.05, (0, 0.0, 0.03), (1.0, 1.3, 0.55), skin, C["PROPS"]).parent = arm
    key(arm, 1, loc=ROOM + Vector((0, 0, -5)))
    key(arm, 120, loc=desk_p + Vector((0.1, -0.6, 0.45)), tp=True)
    key(arm, 126, loc=desk_p + Vector((0, 0, 0.02)))
    key(arm, 132, loc=desk_p + Vector((-0.05, -0.25, 0.55)))
    key(arm, 133, loc=ROOM + Vector((0, 0, -5)), tp=True)
    key(desk_phone, 126, loc=desk_p)
    key(desk_phone, 132, loc=desk_p + Vector((-0.05, -0.25, 0.53)))
    c3a = camera("CAM_SH03a", 50, 121, "SH03", dof=2.0)
    look(c3a, 121, desk_p + Vector((0.45, -0.55, 0.22)), desk_p + Vector((0, 0, 0.05)))
    look(c3a, 132, desk_p + Vector((0.42, -0.5, 0.3)), desk_p + Vector((0, -0.1, 0.2)))
    # SH03b — телефон защёлкивается в гимбал
    gp = ROOM + Vector((-0.5, 1.55, 0.78))
    gph, _ = build_phone("PHONE_snap", C["PROPS"], [("ui_notify.png", 1, 200)])
    g2 = build_gimbal("GIMBAL_snap", C["PROPS"], gph)
    g2.location = gp
    g2.rotation_euler = (0, 0, math.radians(-30))
    key(gph, 1, loc=(0, 0.0, 0.25))
    key(gph, 133, loc=(0, 0.0, 0.45), tp=True)
    key(gph, 138, loc=(0, 0.0, 0.25))
    set_bounce(gph, 133)
    c3b = camera("CAM_SH03b", 85, 133, "SH03b", dof=2.8)
    look(c3b, 133, gp + Vector((0.32, -0.42, 0.28)), gp + Vector((0, 0, 0.27)))
    look(c3b, 144, gp + Vector((0.3, -0.38, 0.27)), gp + Vector((0, 0, 0.26)))
    # SH03c — молния рюкзака
    bp = ROOM + Vector((0.6, 1.62, 0.92))
    box("PROP_backpack", (0.32, 0.16, 0.42), loc=bp, rot=(math.radians(-70), 0, math.radians(10)),
        mat=material("M_pack", (0.02, 0.02, 0.022), rough=0.85), coll=C["PROPS"], bevel=0.05)
    zip_track = box("PROP_zip", (0.3, 0.012, 0.012), loc=bp + Vector((0, -0.05, 0.13)), mat=material("M_zip", (0.05, 0.05, 0.05), rough=0.3, metal=0.8), coll=C["PROPS"])
    zip_track.rotation_euler = (0, 0, math.radians(10))
    pull = box("PROP_pull", (0.025, 0.012, 0.04), loc=(0, 0, 0), mat=bpy.data.materials["M_caliper_orange"],
               coll=C["PROPS"], bevel=0.004)
    za, zb = bp + Vector((-0.14, -0.08, 0.13)), bp + Vector((0.14, -0.03, 0.13))
    with interp("CUBIC"):
        key(pull, 145, loc=za)
        key(pull, 152, loc=zb)
    c3c = camera("CAM_SH03c", 85, 145, "SH03c", dof=2.8)
    look(c3c, 145, bp + Vector((-0.1, -0.55, 0.3)), (za + zb) / 2)
    look(c3c, 156, bp + Vector((0.0, -0.5, 0.28)), zb)
    # SH03d — кроссовок встаёт на пол
    shoe = link(bpy.data.objects.new("PROP_shoe", None), C["PROPS"])
    box("PROP_shoeM", (0.11, 0.28, 0.08), loc=(0, 0.05, 0.04), mat=bpy.data.materials["HERO_shoe"], coll=C["PROPS"],
        bevel=0.025).parent = shoe
    box("PROP_sole", (0.116, 0.29, 0.025), loc=(0, 0.05, 0.0125), mat=bpy.data.materials["HERO_sole"],
        coll=C["PROPS"]).parent = shoe
    cylinder("PROP_shin", 0.064, 0.5, 16, loc=(0, 0, 0.3), mat=bpy.data.materials["HERO_pants"],
             coll=C["PROPS"]).parent = shoe
    sp0 = ROOM + Vector((-0.4, 0.0, 0.0))
    with interp("QUAD"):
        key(shoe, 1, loc=sp0 + Vector((0, 0, -5)), rot=(25, 0, 0))
        key(shoe, 157, loc=sp0 + Vector((0, -0.3, 0.45)), rot=(25, 0, 0), tp=True)
        key(shoe, 162, loc=sp0, rot=(0, 0, 0))
    set_easing(shoe, 157, "EASE_IN")
    IMPACTS.append((162, 0.02))
    c3d = camera("CAM_SH03d", 50, 157, "SH03d", dof=2.0)
    look(c3d, 157, sp0 + Vector((0.55, 0.5, 0.06)), sp0 + Vector((0, 0, 0.12)))
    look(c3d, 168, sp0 + Vector((0.5, 0.45, 0.06)), sp0 + Vector((0, 0, 0.1)))

    # SH04 — выход из подъезда, slow-mo, надевает очки
    door_p = Vector((-6.0, -11.2, 0))
    key(H["root"], 1, loc=door_p + Vector((0, -1.5, 0)), rot=(0, 0, 0))
    pose(H, 1, P(STAND, HOLD))
    key(H["glasses"], 1, scale=0.001)
    key(home_hinge, 169, rot=(0, 0, 0))
    key(home_hinge, 177, rot=(0, 0, -95))
    key(home_hinge, 236, rot=(0, 0, -95))
    walk_end = Vector((-4.3, -6.2, 0))
    locomotion(H, 169, 240, door_p + Vector((0, -0.4, 0)), walk_end, period=28, amp=22, tp=True)
    for f, d in ((200, dict(shL=(150, 25, 0), elL=(120, 0, 0))), (214, dict(shL=(150, 25, 0), elL=(120, 0, 0))),
                 (226, dict(shL=(-10, 8, 0), elL=(15, 0, 0)))):
        pose(H, f, d)
    key(H["glasses"], 212, scale=0.001)
    key(H["glasses"], 214, scale=1.0)
    c4 = camera("CAM_SH04", 18, 169, dof=4)
    look(c4, 169, door_p + Vector((0.6, 2.4, 0.25)), door_p + Vector((0, 0, 1.4)))
    look(c4, 240, walk_end + Vector((0.6, 1.6, 0.25)), walk_end + Vector((0, 0, 1.5)))

    # SH05 — через плечо: ASSEMBLE на экране
    p5a, p5b = walk_end, Vector((-3.4, -4.4, 0))
    locomotion(H, 241, 288, p5a, p5b, period=20, amp=22, extra=dict(shR=(48, -12, 0), elR=(82, 0, 0)))
    c5 = camera("CAM_SH05", 35, 241, dof=4.0)
    child_of(c5, H["root"])
    look(c5, 241, (0.5, -0.95, 1.9), (0.05, 0.45, 1.35))
    look(c5, 288, (0.42, -0.8, 1.85), (0.05, 0.45, 1.35))
    with interp("LINEAR"):
        st = ph["ui_assemble.png"][1]
        for f, v in ((241, 1.2), (266, 1.2), (268, 3.0), (276, 1.2)):
            st.default_value = v
            st.keyframe_insert("default_value", frame=f)

    # SH06–08 — сборка (car_assembly). Герой наблюдает сбоку.
    stand_p = Vector((-3.0, -3.6, 0))
    key(H["root"], 289, loc=stand_p, rot=(0, 0, face(stand_p, (0, 0, 0))), tp=True)
    pose(H, 289, P(STAND, dict(shR=(62, -6, 0), elR=(55, 0, 0))))
    CAMS.append((289, bpy.data.objects["CAM_SH06_top"], "SH06"))
    CAMS.append((361, bpy.data.objects["CAM_SH07_wheel"], "SH07"))
    CAMS.append((409, bpy.data.objects["CAM_SH08_34"], "SH08"))

    # SH09 — орбита 180°, дверь вверх, садится
    seat_l = Vector((-0.42, -0.42, 0))
    out_p = Vector((-1.55, -0.35, 0))
    locomotion(H, 481, 505, Vector((-2.6, -2.8, 0)), out_p, period=16, amp=26, tp=True)
    hinge = Vector((-0.45, door_final.y, 1.25))
    rel = door_final - hinge
    th = math.radians(-68)
    rot_rel = Vector((rel.x * math.cos(th) + rel.z * math.sin(th), rel.y, -rel.x * math.sin(th) + rel.z * math.cos(th)))
    if (hinge + rot_rel).z < door_final.z:
        th = -th
        rot_rel = Vector((rel.x * math.cos(th) + rel.z * math.sin(th), rel.y,
                          -rel.x * math.sin(th) + rel.z * math.cos(th)))
    door_open = hinge + rot_rel

    def door_keys(f_open0, f_open1, f_close0, f_close1):
        for f, opened in ((f_open0, False), (f_open1, True), (f_close0, True), (f_close1, False)):
            key(door, f, loc=door_open if opened else door_final, rot=(0, math.degrees(th) if opened else 0, 0))

    door_keys(494, 503, 518, 526)
    with interp("BEZIER"):
        key(H["root"], 506, loc=out_p, rot=(0, 0, 0))
        key(H["root"], 515, loc=seat_l, rot=(0, 0, 0))
    pose(H, 506, P(STAND, HOLD))
    pose(H, 515, SIT)
    hero_in_car = child_of(H["root"], car, [(1, 0), (516, 1), (803, 0)])
    c9 = camera("CAM_SH09", 24, 481, dof=5.6)
    for i, f in enumerate(range(481, 529, 4)):
        a = math.radians(-160 + 180 * (f - 481) / 47)
        ctr = Vector((-1.1, -0.6, 1.0))
        look(c9, f, ctr + Vector((5.2 * math.cos(a), 5.2 * math.sin(a), 0.6)), ctr)

    # SH10 — салон: приборка оживает, телефон в держатель
    c10 = camera("CAM_SH10", 35, 529, dof=2.8)
    child_of(c10, car)
    look(c10, 529, (0.05, -1.05, 1.2), (-0.3, 0.45, 0.9))
    look(c10, 576, (0.0, -0.95, 1.16), (-0.2, 0.45, 0.92))
    hold_l = Vector((0.22, 0.24, 0.98))
    key(holder_phone, 529, loc=(-0.15, -0.2, 0.95), rot=(-10, 0, 0))
    key(holder_phone, 545, loc=hold_l, rot=(-75, 0, 180))
    pose(H, 529, SIT)
    pose(H, 534, P(SIT, dict(shR=(80, -30, 0), elR=(20, 0, 0))))
    pose(H, 546, P(SIT, dict(shR=(80, -30, 0), elR=(20, 0, 0))))
    pose(H, 556, SIT)
    scr = bpy.data.objects["CAR_screen"].active_material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    with interp("LINEAR"):
        for f, v in ((529, 0.0), (538, 0.0), (544, 14.0), (552, 4.0)):
            scr.default_value = v
            scr.keyframe_insert("default_value", frame=f)
    IMPACTS.append((560, 0.01))

    # ======================================================================== АКТ 3 — дорога
    def car_bridge(f):
        return BRIDGE + Vector((1.9, -40 + (f - 577) * 230 / 213, 10.0))

    with interp("LINEAR"):
        key(car, 1, loc=(0, 0, 0), rot=(0, 0, 0))
        key(car, 577, loc=car_bridge(577), rot=(0, 0, 0), tp=True)
        key(car, 768, loc=car_bridge(768), rot=(0, 0, 0))
    wheels = [bpy.data.objects["WHEEL_" + k] for k in ("FL", "FR", "RL", "RR")]
    for w in wheels:
        with interp("LINEAR"):
            w.rotation_euler.x = 0
            w.keyframe_insert("rotation_euler", index=0, frame=577)
            w.rotation_euler.x = -2 * math.pi * 92
            w.keyframe_insert("rotation_euler", index=0, frame=790)
    for f in range(577, 769, 6):
        pose(H, f, P(SIT, dict(shR=(55, -8, 0), elR=(30, 0, 0))))

    c11 = camera("CAM_SH11", 24, 577)
    for f, off, tg in ((577, (-3, -14, 6), (0, 0, 0.6)), (600, (-2.5, -4, 4.5), (0, 3, 0.5)),
                       (624, (2.2, 9, 2.6), (0, 0, 0.6)), (648, (0.5, 13, 1.4), (0, 0, 0.7))):
        look(c11, f, car_bridge(f) + Vector(off), car_bridge(f) + Vector(tg))
    c12 = camera("CAM_SH12", 14, 649)
    child_of(c12, car)
    look(c12, 649, (-1.35, 2.25, 0.22), (-0.86, 1.2, 0.3))
    look(c12, 696, (-1.3, 2.15, 0.2), (-0.86, 1.2, 0.32))
    c13 = camera("CAM_SH13", 50, 697, dof=2.8)
    child_of(c13, car)
    look(c13, 697, (-0.38, 0.5, 1.02), (-0.42, -0.42, 1.2))
    look(c13, 768, (-0.36, 0.42, 1.03), (-0.42, -0.42, 1.2))
    pose(H, 720, P(SIT, dict(neck=(0, 0, 8))))
    pose(H, 744, P(SIT, dict(neck=(-5, 0, 0))))
    key(H["glasses"], 740, loc=(0, 0.1, 0.165))
    key(H["glasses"], 748, loc=(0, 0.11, 0.135))

    # ======================================================================== АКТ 4 — экшен
    hc = HANGAR
    drift = [(769, (-30, 3.0), -78), (778, (-12, 4.2), -100), (786, (-3.5, 5.0), -128), (794, (-1.0, 5.1), -112),
             (800, (-0.8, 5.1), -110)]
    for f, (x, y), r in drift:
        key(car, f, loc=hc + Vector((x, y, 0)), rot=(0, 0, r), tp=(f == 769))
    IMPACTS.append((794, 0.03))
    dust_b = [(hc + Vector((x, y, 0.2)), f, 18) for f, (x, y), r in drift[1:4]]
    dust_b += [(hc + Vector((-2.0, 4.5, 0.2)), 792, 30), (hc + Vector((0.5, 5.5, 0.2)), 794, 30)]
    dust_system("FX_dust", dust_b, C["FX2"])
    door_keys(797, 804, 830, 838)
    car_m = Matrix.LocRotScale(hc + Vector((-0.8, 5.1, 0)), Euler((0, 0, math.radians(-110))), None)
    exit_p = car_m @ Vector((-1.6, -0.3, 0))
    stand_h = hc + Vector((-2.4, 7.2, 0))
    pose(H, 802, SIT)
    key(H["root"], 803, loc=exit_p, rot=(0, 0, face(exit_p, stand_h)), tp=True)
    pose(H, 803, P(STAND, HOLD))
    locomotion(H, 806, 836, exit_p, stand_h, period=18, amp=26)
    # каскадёры ждут у ящиков
    key(S1["root"], 1, loc=hc + Vector((3.5, -6.0, 0)), rot=(0, 0, 160))
    key(S2["root"], 1, loc=hc + Vector((4.6, -6.6, 0)), rot=(0, 0, 200))
    pose(S1, 1, STAND)
    pose(S2, 1, P(STAND, dict(shL=(10, 25, 0), shR=(10, -25, 0), elL=(110, 0, 0), elR=(110, 0, 0))))
    c14 = camera("CAM_SH14", 24, 769, dof=5.6)
    look(c14, 769, hc + Vector((0.4, 9.2, 0.45)), hc + Vector((-3.5, 4.5, 0.9)))
    look(c14, 840, hc + Vector((0.3, 9.4, 0.5)), hc + Vector((-2.0, 6.0, 1.2)))

    # SH15 — гимбал, кинорежим
    key(H["root"], 841, loc=stand_h, rot=(0, 0, 180), tp=True)
    pose(H, 841, P(STAND, dict(shR=(80, -15, 0), elR=(50, 0, 0)), dict(z=0.99)))
    c15 = camera("CAM_SH15", 85, 841, dof=2.2)
    child_of(c15, gimbal)
    look(c15, 841, (0.12, -0.45, 0.36), (0, 0, 0.25))
    look(c15, 888, (0.08, -0.35, 0.3), (0, 0, 0.25))
    key(phone, 1, loc=(0, 0, 0.25))
    key(phone, 841, loc=(0, 0, 0.42), tp=True)
    key(phone, 847, loc=(0, 0, 0.25))
    set_bounce(phone, 841)

    # SH16 — запуск дрона с ладони (ключи дрона — в post(), когда рука уже анимирована)
    pose(H, 889, P(STAND, dict(shR=(-5, -6, 0), elR=(10, 0, 0), shL=(70, 10, 0), elL=(20, 0, 0))))
    pose(H, 897, P(STAND, dict(shR=(-5, -6, 0), elR=(10, 0, 0), shL=(70, 10, 0), elL=(30, 0, 0))))
    pose(H, 902, P(STAND, dict(shR=(-5, -6, 0), elR=(10, 0, 0), shL=(165, 10, 0), elL=(0, 0, 0))))
    pose(H, 920, P(STAND, dict(shR=(-5, -6, 0), elR=(10, 0, 0), shL=(10, 10, 0), elL=(10, 0, 0))))
    c16 = camera("CAM_SH16", 35, 889, dof=4)

    # SH17 — экшен: огонь, прыжок, герой бежит рядом
    lane = hc
    locomotion(S1, 937, 984, lane + Vector((0, -18, 0)), lane + Vector((0, -5.2, 0)), period=12, amp=32, run=True,
               hold=False, tp=True)
    jump = [(984, (0, -5.2, 0.0)), (990, (0, -4.3, 1.4)), (996, (0, -3.2, 1.65)), (1004, (0, -2.0, 0.0))]
    for f, p in jump:
        key(S1["root"], f, loc=lane + Vector(p), rot=(0, 0, 0))
    air = P(STAND, dict(z=0.99, spine=(25, 0, 0), hipL=(80, 0, 0), hipR=(40, 0, 0), knL=(-100, 0, 0),
                        knR=(-60, 0, 0), shL=(40, 60, 0), shR=(40, -60, 0), elL=(30, 0, 0), elR=(30, 0, 0)))
    pose(S1, 988, air)
    pose(S1, 1000, air)
    locomotion(S1, 1004, 1032, lane + Vector((0, -2.0, 0)), lane + Vector((0, 4.0, 0)), period=12, amp=32, run=True,
               hold=False)
    locomotion(H, 937, 1032, lane + Vector((1.7, -15, 0)), lane + Vector((1.7, 2.5, 0)), period=12, amp=28, run=True,
               tp=True, extra=dict(shR=(20, -8, 0), elR=(60, 0, 0)))
    for st_ in (S2,):
        key(st_["root"], 937, loc=hc + Vector((-6, -10, 0)), rot=(0, 0, 40), tp=True)
    with interp("LINEAR"):
        for i, fl in enumerate(flames):
            d = 958 + i % 3
            key(fl, 1, scale=(1, 1, 0.001))
            key(fl, d, scale=(1, 1, 0.001))
            key(fl, d + 6, scale=(1, 1, 1.15))
            key(fl, d + 14, scale=(1, 1, 1.0))
        for f, w in ((937, 0.0), (1086, 6.2), (1140, 6.2), (1300, 12.0)):
            fire_w.default_value = w
            fire_w.keyframe_insert("default_value", frame=f)
    with interp("CONSTANT"):
        for L_ in fire_lights:
            L_.data.energy = 0
            L_.data.keyframe_insert("energy", frame=1)
            for f in range(958, 1210, 3):
                if 1086 <= f <= 1140:
                    continue
                L_.data.energy = rng.uniform(1500, 3800)
                L_.data.keyframe_insert("energy", frame=f)
    IMPACTS.append((958, 0.035))
    c17 = camera("CAM_SH17", 24, 937, dof=5.6)
    look(c17, 937, lane + Vector((0.8, -6, 1.3)), lane + Vector((0.6, -18, 1.4)))
    look(c17, 990, lane + Vector((0.8, 0, 1.2)), lane + Vector((0.4, -5, 1.6)))
    look(c17, 1032, lane + Vector((0.8, 7, 1.3)), lane + Vector((0.6, 2, 1.3)))

    # SH18 — FPV-пролёт дрона сквозь ангар
    c18 = camera("CAM_SH18", 14, 1033)
    path = [(1033, (2, 3, 6), (5, -10, 5)), (1042, (6, -12, 7.0), (9, -25, 7)), (1050, (9, -24, 7.0), (6, -35, 5)),
            (1058, (4, -34, 4.5), (0, -45, 3)), (1066, (0.5, -44, 3.2), (0, -56, 3)), (1074, (0, -55, 3.2), (0, -70, 2)),
            (1080, (0, -62, 3.0), (0, -80, 2))]
    for f, p, t in path:
        look(c18, f, hc + Vector(p), hc + Vector(t), roll=rng.uniform(-14, 14))
    for L_ in range(5):  # пятна света через щели крыши
        s = bpy.data.objects.new(f"HG_shaft{L_}", bpy.data.lights.new(f"HG_shaft{L_}", "SPOT"))
        s.data.energy = 3000
        s.data.spot_size = math.radians(14)
        s.data.color = (1.0, 0.85, 0.65)
        s.location = hc + Vector((rng.uniform(-8, 8), -27.5 - L_ * 5, 13))
        s.rotation_euler = (math.radians(8), 0, 0)
        link(s, C["SETS"])

    # SH19 — bullet-time
    knee_p = hc + Vector((1.3, -1.9, 0))
    key(H["root"], 1081, loc=knee_p, rot=(0, 0, 160), tp=True)
    kneel = P(STAND, dict(z=0.55, spine=(-15, 0, 0), neck=(-20, 0, 0), hipL=(85, 0, 0), knL=(-85, 0, 0),
                          hipR=(-5, 0, 0), knR=(-100, 0, 0), anR=(40, 0, 0), shR=(100, -10, 0), elR=(20, 0, 0)))
    pose(H, 1081, kneel)
    pose(H, 1152, kneel)
    key(S1["root"], 1081, loc=lane + Vector((0, -3.6, 1.6)), rot=(0, 0, 0), tp=True)
    key(S1["root"], 1086, loc=lane + Vector((0, -3.4, 1.65)))
    key(S1["root"], 1140, loc=lane + Vector((0, -3.4, 1.65)))
    key(S1["root"], 1152, loc=lane + Vector((0, -2.0, 0.0)))
    pose(S1, 1081, air)
    pose(S1, 1146, air)
    pose(S1, 1152, P(STAND, dict(z=0.7, hipL=(60, 0, 0), hipR=(60, 0, 0), knL=(-90, 0, 0), knR=(-90, 0, 0))))
    c19 = camera("CAM_SH19", 35, 1081, dof=4)
    ctr19 = (knee_p + lane + Vector((0, -3.4, 1.65))) / 2 + Vector((0, 0, 0.2))
    for f in range(1081, 1153, 4):
        k = min(1.0, (f - 1081) / 59)
        a = math.radians(-60 + 270 * (k * k * (3 - 2 * k)))
        look(c19, f, ctr19 + Vector((3.6 * math.cos(a), 3.6 * math.sin(a), -0.3)), ctr19)
    IMPACTS.append((1141, 0.03))

    # SH20 — экран: КАДР ЕСТЬ
    key(H["root"], 1153, loc=stand_h, rot=(0, 0, 180), tp=True)
    pose(H, 1153, P(STAND, dict(shR=(80, -15, 0), elR=(50, 0, 0))))
    c20 = camera("CAM_SH20", 85, 1153, dof=2.5)
    child_of(c20, gimbal)
    look(c20, 1153, (0.1, -0.45, 0.33), (0, 0, 0.25))
    look(c20, 1200, (0.07, -0.36, 0.3), (0, 0, 0.25))

    # ======================================================================== АКТ 5 — ИИ-монтаж
    key(car, 1201, loc=HILL, rot=(0, 0, 0), tp=True)
    hero_hill = HILL + Vector((-1.45, 1.7, 0))
    key(H["root"], 1201, loc=hero_hill, rot=(0, 0, -90), tp=True)
    pose(H, 1201, P(STAND, dict(shR=(-5, -6, 0), elR=(10, 0, 0))))
    pose(H, 1296, P(STAND, dict(shR=(-5, -6, 0), elR=(10, 0, 0), neck=(-12, 0, 0))))
    phone_hill = HILL + Vector((0.0, 1.45, 0.885))
    holo = link(bpy.data.objects.new("HOLO_root", None), C["FX2"])
    holo.location = phone_hill
    holo_m, holo_s = emit_mat("M_holo_frame", CYAN, 6.0)
    fill_m, _ = emit_mat("M_holo_fill", CYAN, 0.8, alpha=0.12)
    HZ = 0.72
    plane("HOLO_fill", 1.3, 0.75, fill_m, C["FX2"], "YZ", loc=(0, 0, HZ)).parent = holo
    for nm, sz, p in (("t", (0.004, 1.32, 0.006), (0, 0, HZ + 0.375)), ("b", (0.004, 1.32, 0.006), (0, 0, HZ - 0.375)),
                      ("l", (0.004, 0.006, 0.75), (0, -0.66, HZ)), ("r", (0.004, 0.006, 0.75), (0, 0.66, HZ))):
        box("HOLO_edge_" + nm, sz, loc=p, mat=holo_m, coll=C["FX2"]).parent = holo
    tracks = []
    for k in range(3):
        z = HZ - 0.28 + k * 0.08
        box(f"HOLO_track{k}", (0.004, 1.15, 0.05), loc=(0, 0, z), mat=fill_m, coll=C["FX2"]).parent = holo
        tracks.append(z)
    bars = []
    for k in range(28):
        b = box(f"HOLO_wave{k}", (0.004, 0.025, 0.06), loc=(0, -0.55 + k * 0.04, HZ - 0.33), mat=holo_m, coll=C["FX2"])
        b.parent = holo
        bars.append(b)
    head_m, _ = emit_mat("M_holo_head", ORANGE, 10)
    playhead = box("HOLO_playhead", (0.006, 0.008, 0.36), loc=(0, -0.56, HZ - 0.2), mat=head_m, coll=C["FX2"])
    playhead.parent = holo
    with interp("LINEAR"):
        key(playhead, 1300, loc=(0, -0.56, HZ - 0.2))
        key(playhead, 1392, loc=(0, 0.56, HZ - 0.2))
    with interp("CONSTANT"):
        for f in range(1300, 1393, 3):
            for b in bars:
                key(b, f, scale=(1, 1, rng.uniform(0.2, 1.6)))
    cards = []
    for i in range(6):
        cm, cstr, _ = img_mat(f"M_clip{i}", f"clip_{i + 1:02d}.png", 0.9)
        cd = plane(f"HOLO_clip{i}", 0.16, 0.28, cm, C["FX2"], "YZ")
        cd.parent = holo
        scatter = Vector((rng.uniform(-0.25, 0.35), rng.uniform(-0.65, 0.65), HZ + rng.uniform(0.15, 0.55)))
        slot = Vector((0.01, -0.5 + i * 0.2, tracks[i % 2 + 1] + 0.02))
        f_go = 1306 + i * 9
        key(cd, 1236, loc=scatter, rot=(rng.uniform(-20, 20), 0, rng.uniform(-30, 30)), scale=1.0)
        key(cd, f_go, loc=scatter + Vector((0, 0, 0.02)), rot=(rng.uniform(-20, 20), 0, rng.uniform(-30, 30)))
        with interp("BACK"):
            key(cd, f_go + 8, loc=slot, rot=(0, 0, 0), scale=(1, 0.55, 0.2))
        with interp("LINEAR"):
            for f, v in ((f_go + 6, 0.9), (f_go + 9, 3.5), (f_go + 16, 1.6)):
                cstr.default_value = v
                cstr.keyframe_insert("default_value", frame=f)
        cards.append(cd)
    key(holo, 1, scale=0.001)
    key(holo, 1212, scale=0.001)
    with interp("BACK"):
        key(holo, 1238, scale=1.0)
    key(holo, 1394, scale=1.0)
    with interp("QUAD"):
        key(holo, 1408, scale=0.001)
    holo_light = bpy.data.objects.new("HOLO_light", bpy.data.lights.new("HOLO_light", "POINT"))
    holo_light.data.color = CYAN
    holo_light.parent = holo
    holo_light.location = (0, 0, HZ)
    link(holo_light, C["FX2"])
    with interp("LINEAR"):
        for f, v in ((1, 0), (1212, 0), (1238, 60), (1394, 60), (1408, 0)):
            holo_light.data.energy = v
            holo_light.data.keyframe_insert("energy", frame=f)
    c21 = camera("CAM_SH21", 35, 1201, dof=4)
    look(c21, 1201, phone_hill + Vector((0.9, -0.1, 0.12)), phone_hill + Vector((0, 0, 0.05)))
    look(c21, 1250, phone_hill + Vector((1.3, -0.05, 0.55)), phone_hill + Vector((0, 0, 0.6)))
    look(c21, 1296, phone_hill + Vector((1.7, 0.15, 0.95)), hero_hill + Vector((0, 0, 1.62)))
    c22 = camera("CAM_SH22", 50, 1297, dof=2.8)
    look(c22, 1297, phone_hill + Vector((0.55, -0.35, HZ + 0.1)), phone_hill + Vector((0, 0.05, HZ - 0.15)))
    look(c22, 1392, phone_hill + Vector((0.75, 0.25, HZ + 0.15)), phone_hill + Vector((0, 0.1, HZ - 0.2)))
    pose(H, 1300, P(STAND, dict(shR=(70, -20, 0), elR=(20, 0, 0), neck=(-10, 0, 0))))
    pose(H, 1330, P(STAND, dict(shR=(-5, -6, 0), elR=(10, 0, 0), neck=(-10, 0, 0))))
    # SH23 — сворачивание в телефон, прогресс экспорта, вспышка
    bar_m, _ = emit_mat("M_progress", CYAN, 4.0)
    sw, shh = 0.071, 0.153
    bar = plane("PHONE_hood_bar", sw * 470 / 590, shh * 30 / 1278, bar_m, C["PROPS"], "XZ", origin_left=True,
                loc=(-sw / 2 + sw * 60 / 590, -0.0051, shh / 2 - shh * 660 / 1278))
    bar.parent = hood_phone
    key(bar, 1, scale=(0.001, 1, 1))
    key(bar, 1418, scale=(0.001, 1, 1))
    with interp("SINE"):
        key(bar, 1452, scale=(1, 1, 1))
    visible(bar, [(1201, 1488)])
    hs = hph["ui_export.png"][1]
    with interp("LINEAR"):
        for f, v in ((1201, 1.6), (1454, 1.6), (1458, 25.0), (1466, 1.6)):
            hs.default_value = v
            hs.keyframe_insert("default_value", frame=f)
    c23 = camera("CAM_SH23", 85, 1393, dof=3.5)
    look(c23, 1393, phone_hill + Vector((0.25, -0.35, 0.75)), phone_hill + Vector((0, 0, 0.12)))
    look(c23, 1488, phone_hill + Vector((0.12, -0.18, 0.5)), phone_hill)

    # ======================================================================== АКТ 6 — финал
    hero_roof = ROOF + Vector((0, 10, 0))
    key(H["root"], 1489, loc=hero_roof, rot=(0, 0, 0), tp=True)
    pose(H, 1489, P(STAND, dict(shR=(70, -10, 0), elR=(55, 0, 0))))
    pose(H, 1584, P(STAND, dict(shR=(72, -10, 0), elR=(57, 0, 0))))
    key(car, 1489, loc=ROOF + Vector((-0.5, -1.5, 0)), rot=(0, 0, 90), tp=True)
    heart_m, _, _ = img_mat("M_heart", "heart.png", 3.0, alpha=True)
    for i in range(10):
        hrt = plane(f"FX_heart{i}", 0.12, 0.12, heart_m, C["FX2"], "XZ")
        f0 = 1500 + i * 8
        p0 = hero_roof + Vector((0.25, 0.55, 1.55))
        key(hrt, 1, loc=p0, scale=0.001)
        key(hrt, f0, loc=p0, scale=0.001)
        with interp("LINEAR"):
            key(hrt, f0 + 6, scale=1.0)
            key(hrt, f0 + 40, loc=p0 + Vector((rng.uniform(-0.6, 0.6), rng.uniform(0.2, 0.8), rng.uniform(1.2, 2.0))),
                scale=0.6)
            key(hrt, f0 + 46, scale=0.001)
    c24 = camera("CAM_SH24", 24, 1489, dof=4)
    for f in range(1489, 1585, 8):
        a = math.radians(-100 + 70 * (f - 1489) / 95)
        look(c24, f, hero_roof + Vector((2.6 * math.cos(a), 2.6 * math.sin(a), 1.5)), hero_roof + Vector((0, 3, 1.2)))

    # SH25 — машина распадается, дрон садится на ладонь
    pose(H, 1585, P(STAND, dict(shR=(72, -10, 0), elR=(57, 0, 0), shL=(65, 15, 0), elL=(25, 0, 0))))
    for i, o in enumerate(sorted(car_parts, key=lambda o: o.location.z)):
        if o.type not in ("MESH", "EMPTY"):
            continue
        f0 = 1590 + int(i * 0.6) % 30
        d = (o.location - Vector((0, 0, 0.3))).normalized() if o.location.length > 0.1 else Vector((0, 0, 1))
        key(o, f0, loc=o.location.copy(), rot=[math.degrees(a) for a in o.rotation_euler])
        with interp("QUAD"):
            key(o, f0 + 22, loc=o.location + d * rng.uniform(1.5, 3) + Vector((0, 0, rng.uniform(1.5, 3.5))),
                rot=[math.degrees(a) + rng.uniform(-90, 90) for a in o.rotation_euler])
        set_easing(o, f0, "EASE_IN")
        with interp("CONSTANT"):
            for ob in descendants(o):
                ob.hide_render = ob.hide_viewport = True
                ob.keyframe_insert("hide_render", frame=f0 + 22)
                ob.keyframe_insert("hide_viewport", frame=f0 + 22)
    CA.T0 = 0
    holo2 = CA.holo_contour(bpy.data.objects["BODY_full_ref"], bpy.data.materials["M_holo"], C["FX2"],
                            f_in=(1586, 1596), f_out=(1615, 1645))
    holo2.parent = car
    visible(holo2, [(1585, 1656)])
    c25 = camera("CAM_SH25", 35, 1585, dof=2.0)
    look(c25, 1585, hero_roof + Vector((1.6, 2.2, 1.5)), hero_roof + Vector((0, 0, 1.45)), focus=2.6)
    look(c25, 1656, hero_roof + Vector((1.5, 2.0, 1.5)), hero_roof + Vector((0, 0, 1.45)), focus=2.5)

    # SH26 — финальный титр
    fm2, fstr, ffade = img_mat("M_title_final", "title_final.png", 2.5, alpha=True)
    tf = plane("TITLE_final", 1.5, 1.25, fm2, C["SETS"], "XZ", loc=TITLE + Vector((0, 1.5, 0)))
    key(tf, 1, scale=0.001)
    key(tf, 1659, scale=1.12)
    with interp("EXPO"):
        key(tf, 1668, scale=1.0)
    with interp("LINEAR"):
        for f, v in ((1, 0.0), (1658, 0.0), (1660, 1.0)):
            ffade.default_value = v
            ffade.keyframe_insert("default_value", frame=f)
    IMPACTS.append((1660, 0.02))
    c26 = camera("CAM_SH26", 35, 1657)
    look(c26, 1657, TITLE + Vector((0, -1.5, 0)), TITLE + Vector((0, 1.5, 0)))

    # ======================================================================== финализация
    def post():
        # дрон: ладонь → вверх (SH16), спуск на ладонь (SH25); остальное время спрятан
        dr = drone
        key(dr, 1, loc=(0, 0, -50), rot=(0, 0, 0))
        fold_drone(darms, 1, True)
        for f in range(889, 902):
            scene.frame_set(f)
            hp = H["handL"].matrix_world.translation + Vector((0, 0, 0.06))
            key(dr, f, loc=hp, rot=(0, 0, 180), tp=(f == 889))
        scene.frame_set(902)
        top = dr.location.copy()
        with interp("BEZIER"):
            key(dr, 912, loc=top + Vector((0, 0.3, 1.2)), rot=(8, 0, 185))
            key(dr, 936, loc=top + Vector((0.4, -1.5, 5.5)), rot=(15, 0, 200))
        fold_drone(darms, 902, True)
        fold_drone(darms, 909, False)
        key(dr, 937, loc=(0, 0, -50), tp=True)
        scene.frame_set(1645)
        palm = H["handL"].matrix_world.translation + Vector((0, 0, 0.06))
        key(dr, 1585, loc=palm + Vector((0.5, 1.0, 2.6)), rot=(10, 0, 160), tp=True)
        key(dr, 1645, loc=palm, rot=(0, 0, 180))
        fold_drone(darms, 1645, False)
        fold_drone(darms, 1652, True)
        for f in range(889, 937, 6):
            scene.frame_set(f)
            look(c16, f, top + Vector((1.4, 2.6, -0.4)), dr.matrix_world.translation if f > 900 else top)

    # тряска
    CA.IMPACTS[:] = [(f, a) for f, a in IMPACTS]
    for (f0, cam, _), nxt in zip(sorted(CAMS, key=lambda x: x[0]), sorted(CAMS, key=lambda x: x[0])[1:] + [(END + 1,)]):
        if cam.name.startswith("CAM_SH0") and cam.name[6:8] in ("06", "07", "08"):
            continue
        CA.shake(cam, f0, nxt[0])

    finalize_teleports()
    post()
    finalize_teleports()
    for f0, cam, name in CAMS:
        m = scene.timeline_markers.new(name, frame=f0)
        m.camera = cam
    scene.camera = bpy.data.objects["CAM_SH01"]
    scene.frame_set(1)
    return scene


def set_bounce(obj, f):
    for fc in fcurves(obj):
        for kp in fc.keyframe_points:
            if abs(kp.co.x - f) < 0.01:
                kp.interpolation = "BOUNCE"
                kp.easing = "EASE_OUT"


def set_easing(obj, f, easing):
    for fc in fcurves(obj):
        for kp in fc.keyframe_points:
            if abs(kp.co.x - f) < 0.01:
                kp.easing = easing


# ============================================================================ запуск


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--save")
    ap.add_argument("--stills")
    ap.add_argument("--frames", default="40,100,200,270,520,600,720,800,980,1100,1250,1350,1460,1530,1620,1700")
    ap.add_argument("--anim")
    ap.add_argument("--range", default=None)
    ap.add_argument("--engine", default="CYCLES")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--scale", type=int, default=33)
    a = ap.parse_args(argv)
    scene = build()
    CA.setup_render(scene, a.engine, a.samples, a.scale)
    scene.render.use_persistent_data = True
    scene.cycles.max_bounces = 4
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save), compress=True, relative_remap=True)
    if a.stills:
        os.makedirs(a.stills, exist_ok=True)
        for f in [int(x) for x in a.frames.split(",")]:
            scene.frame_set(f)
            scene.camera = CA.camera_at(scene, f)
            scene.render.filepath = os.path.join(os.path.abspath(a.stills), f"f{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    if a.anim:
        os.makedirs(a.anim, exist_ok=True)
        lo, hi = (1, END) if not a.range else map(int, a.range.split("-"))
        scene.frame_start, scene.frame_end = lo, hi
        scene.render.filepath = os.path.join(os.path.abspath(a.anim), "#####")
        scene.render.use_overwrite = False
        scene.render.use_placeholder = True
        scene.render.image_settings.file_format = "PNG"
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if bpy.app.background or argv:
        main(argv)
    else:
        build()
