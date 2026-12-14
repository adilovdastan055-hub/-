"""
«Один день мобилографа. Уральск» — АКТ 2: сборка машины из воздуха (кадры 6, 7, 8).

Процедурная сцена Blender: машина (оригинальный дизайн) из ~40 деталей, голографический
контур из оранжевых точек, полёт деталей, болты с искрами, загорание фар.
Формат 9:16 (1080×1920), 24 fps, 192 кадра = 8 с. Три камеры переключаются маркерами:
    SH06  f1–72    вид сверху: контур, падает рама, двигатель, салон, три колеса
    SH07  f73–120  макро колеса: суппорт, колесо, 5 болтов вкручиваются с искрами
    SH08  f121–192 3/4 спереди: панели кузова захлопываются, стёкла, фары

Запуск:
  в Blender GUI:  Scripting → Open → Run Script (сцена строится, дальше правишь руками)
  из консоли:     blender -b -P car_assembly.py -- --save car_assembly.blend
  как модуль:     python car_assembly.py -- --stills out/ --frames 30,90,186 --engine CYCLES
                  python car_assembly.py -- --anim out/frames/ --scale 50 --samples 24
"""
import bpy
import bmesh
import math
import os
import random
import sys
from mathutils import Vector, Euler

FPS = 24
FRAMES = 192
T0 = 0  # сдвиг сцены по таймлайну (full_film.py ставит 288 = 0:12)
ORANGE = (1.0, 0.35, 0.04)
random.seed(14)

# ----------------------------------------------------------------------------- утилиты


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def new_coll(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def material(name, color=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, emit=None, strength=0.0,
             transmission=0.0, coat=0.0, ior=1.45):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["IOR"].default_value = ior
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.35
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def mesh_obj(name, verts, faces, mat=None, coll=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    if mat:
        me.materials.append(mat)
    return link(o, coll)


def box(name, size, loc=(0, 0, 0), mat=None, coll=None, bevel=0.0, rot=(0, 0, 0)):
    sx, sy, sz = (s / 2 for s in size)
    v = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh_obj(name, v, f, mat, coll)
    o.location = loc
    o.rotation_euler = rot
    if bevel:
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 3
    return o


def cylinder(name, r, depth, n=48, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, coll=None,
             smooth=True, bevel=0.0):
    v, f = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        v += [(r * math.cos(a), r * math.sin(a), -depth / 2), (r * math.cos(a), r * math.sin(a), depth / 2)]
    for i in range(n):
        j = (i + 1) % n
        f.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    f.append(tuple(2 * i for i in reversed(range(n))))
    f.append(tuple(2 * i + 1 for i in range(n)))
    o = mesh_obj(name, v, f, mat, coll)
    if smooth:
        me = o.data
        me.polygons.foreach_set("use_smooth", [True] * n + [False, False])
    o.location = loc
    o.rotation_euler = rot
    if bevel:
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 3
        m.limit_method = "ANGLE"
    return o


def torus(name, R, r, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, coll=None, n=48, m=16):
    v, f = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        for j in range(m):
            b = 2 * math.pi * j / m
            v.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    for i in range(n):
        for j in range(m):
            f.append((i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m))
    o = mesh_obj(name, v, f, mat, coll, smooth=True)
    o.location = loc
    o.rotation_euler = rot
    return o


def lathe(name, prof, n=72, mat=None, coll=None, closed=True):
    """Тело вращения вокруг оси X. prof = [(x, радиус), ...]."""
    v, f = [], []
    m = len(prof)
    for i in range(n):
        a = 2 * math.pi * i / n
        v += [(x, r * math.cos(a), r * math.sin(a)) for x, r in prof]
    for i in range(n):
        i2 = (i + 1) % n
        for j in range(m if closed else m - 1):
            j2 = (j + 1) % m
            f.append((i * m + j, i * m + j2, i2 * m + j2, i2 * m + j))
    return mesh_obj(name, v, f, mat, coll, smooth=True)


def parent_to(child, parent):
    """Привязать, сохранив мировое положение (родитель без поворота)."""
    child.parent = parent
    child.location = child.location - parent.location


# ----------------------------------------------------------------------------- анимация


def fcurves(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves") and not hasattr(act, "layers"):
        return list(act.fcurves)
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            cb = strip.channelbag(ad.action_slot)
            if cb:
                out += list(cb.fcurves)
    return out


def set_interp(idblock, frame, interp, easing="AUTO", path_prefix=None):
    for fc in fcurves(idblock):
        if path_prefix and not fc.data_path.startswith(path_prefix):
            continue
        for kp in fc.keyframe_points:
            if abs(kp.co.x - frame) < 0.01:
                kp.interpolation = interp
                kp.easing = easing


def key_vis(obj, frame_visible):
    """Объект невидим до frame_visible."""
    for o in [obj] + list(obj.children_recursive):
        o.hide_render = True
        o.hide_viewport = True
        o.keyframe_insert("hide_render", frame=1)
        o.keyframe_insert("hide_viewport", frame=1)
        o.hide_render = False
        o.hide_viewport = False
        o.keyframe_insert("hide_render", frame=frame_visible)
        o.keyframe_insert("hide_viewport", frame=frame_visible)
        for fc in fcurves(o):
            if fc.data_path.startswith("hide"):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def fly_in(obj, f_end, dur, offset, rot=(0, 0, 0), interp="QUART", easing="EASE_IN"):
    """Деталь прилетает из offset (+поворот rot) и встаёт на место к кадру f_end."""
    loc, r = obj.location.copy(), obj.rotation_euler.copy()
    f0 = f_end - dur
    obj.location = loc + Vector(offset)
    obj.rotation_euler = Euler((r.x + rot[0], r.y + rot[1], r.z + rot[2]))
    obj.keyframe_insert("location", frame=f0)
    obj.keyframe_insert("rotation_euler", frame=f0)
    obj.location, obj.rotation_euler = loc, r
    obj.keyframe_insert("location", frame=f_end)
    obj.keyframe_insert("rotation_euler", frame=f_end)
    set_interp(obj, f0, interp, easing)
    key_vis(obj, f0)
    return f0


IMPACTS = []   # (frame, амплитуда) — для тряски камер
BURSTS = []    # (позиция, кадр, кол-во) — для искр


def impact(frame, amp, pos=None, sparks=0):
    IMPACTS.append((frame, amp))
    if pos is not None and sparks:
        BURSTS.append((Vector(pos), frame, sparks))


def shake(cam, f_from, f_to):
    """Затухающая тряска на delta_rotation_euler камеры в её диапазоне кадров."""
    cam.delta_rotation_euler = (0, 0, 0)
    cam.keyframe_insert("delta_rotation_euler", frame=f_from)
    for f, amp in IMPACTS:
        if not (f_from <= f < f_to - 1):
            continue
        for k in range(7):
            d = amp * (0.62 ** k) * (1 if k % 2 == 0 else -1)
            cam.delta_rotation_euler = (d * random.uniform(0.6, 1), d * random.uniform(-0.5, 0.5), d * 0.3)
            cam.keyframe_insert("delta_rotation_euler", frame=f + k)
        cam.delta_rotation_euler = (0, 0, 0)
        cam.keyframe_insert("delta_rotation_euler", frame=f + 7)


# ----------------------------------------------------------------------------- геометрия ноды


def gn_group(name):
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = ng.nodes.new("NodeGroupInput")
    go = ng.nodes.new("NodeGroupOutput")
    return ng, gi, go


def sock(sockets, name, kind=None):
    """Сокет по имени среди доступных (в нодах бывает несколько одноимённых)."""
    for s in sockets:
        if s.name != name:
            continue
        if not getattr(s, "enabled", True) or getattr(s, "is_unavailable", False):
            continue
        if kind and s.type != kind:
            continue
        return s
    raise KeyError(name)


def math_node(ng, op, a=None, b=None):
    n = ng.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            ng.links.new(v, n.inputs[i])
    return n.outputs[0]


def vmath(ng, op, a=None, b=None, scale=None):
    n = ng.nodes.new("ShaderNodeVectorMath")
    n.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (tuple, list)):
            n.inputs[i].default_value = v
        else:
            ng.links.new(v, n.inputs[i])
    if scale is not None:
        s = sock(n.inputs, "Scale")
        if isinstance(scale, (int, float)):
            s.default_value = scale
        else:
            ng.links.new(scale, s)
    return sock(n.outputs, "Vector")


def map_range(ng, value, a, b):
    n = ng.nodes.new("ShaderNodeMapRange")
    n.clamp = True
    ng.links.new(value, n.inputs["Value"])
    n.inputs["From Min"].default_value = a
    n.inputs["From Max"].default_value = b
    return n.outputs["Result"]


def holo_contour(body_obj, mat, coll, f_in=(1, 34), f_out=(150, 172)):
    f_in, f_out = (f_in[0] + T0, f_in[1] + T0), (f_out[0] + T0, f_out[1] + T0)
    """Оранжевые точки-«чертёж» по поверхности кузова: проявляются f_in, гаснут f_out."""
    ng, gi, go = gn_group("HoloContour")
    L = ng.links
    tm = ng.nodes.new("GeometryNodeInputSceneTime")
    reveal = math_node(ng, "MULTIPLY", map_range(ng, tm.outputs["Frame"], *f_in),
                       math_node(ng, "SUBTRACT", 1.0, map_range(ng, tm.outputs["Frame"], *f_out)))
    dist = ng.nodes.new("GeometryNodeDistributePointsOnFaces")
    dist.inputs["Density"].default_value = 320
    L.new(gi.outputs["Geometry"], dist.inputs["Mesh"])
    rnd = ng.nodes.new("FunctionNodeRandomValue")
    rnd.data_type = "FLOAT"
    sel = math_node(ng, "LESS_THAN", sock(rnd.outputs, "Value", "VALUE"), reveal)
    ico = ng.nodes.new("GeometryNodeMeshIcoSphere")
    ico.inputs["Radius"].default_value = 0.0065
    ico.inputs["Subdivisions"].default_value = 1
    inst = ng.nodes.new("GeometryNodeInstanceOnPoints")
    L.new(dist.outputs["Points"], inst.inputs["Points"])
    L.new(sel, inst.inputs["Selection"])
    L.new(ico.outputs["Mesh"], inst.inputs["Instance"])
    rs = ng.nodes.new("FunctionNodeRandomValue")
    rs.data_type = "FLOAT"
    sock(rs.inputs, "Min", "VALUE").default_value = 0.5
    sock(rs.inputs, "Max", "VALUE").default_value = 1.6
    L.new(sock(rs.outputs, "Value", "VALUE"), inst.inputs["Scale"])
    sm = ng.nodes.new("GeometryNodeSetMaterial")
    sm.inputs["Material"].default_value = mat
    L.new(inst.outputs["Instances"], sm.inputs["Geometry"])
    L.new(sm.outputs["Geometry"], go.inputs["Geometry"])
    o = bpy.data.objects.new("HOLO_contour", body_obj.data.copy())
    link(o, coll)
    mod = o.modifiers.new("GN", "NODES")
    mod.node_group = ng
    return o


def sparks_system(mat, coll):
    """Искры без симуляции: баллистика считается от кадра вспышки (атрибут start)."""
    verts = [tuple(p) for p, f, n in BURSTS]
    me = bpy.data.meshes.new("SPARK_bursts")
    me.from_pydata(verts, [], [])
    a_start = me.attributes.new("start", "FLOAT", "POINT")
    a_cnt = me.attributes.new("count", "FLOAT", "POINT")
    for i, (p, f, n) in enumerate(BURSTS):
        a_start.data[i].value = f + T0
        a_cnt.data[i].value = n
    o = link(bpy.data.objects.new("FX_sparks", me), coll)

    ng, gi, go = gn_group("Sparks")
    L = ng.links
    life = 0.55
    m2p = ng.nodes.new("GeometryNodeMeshToPoints")
    L.new(gi.outputs["Geometry"], m2p.inputs["Mesh"])
    dup = ng.nodes.new("GeometryNodeDuplicateElements")
    dup.domain = "POINT"
    dup.inputs["Amount"].default_value = 60
    L.new(m2p.outputs["Points"], dup.inputs["Geometry"])
    # оставить только первые count копий каждой вспышки
    cnt = ng.nodes.new("GeometryNodeInputNamedAttribute")
    cnt.data_type = "FLOAT"
    cnt.inputs["Name"].default_value = "count"
    st = ng.nodes.new("GeometryNodeInputNamedAttribute")
    st.data_type = "FLOAT"
    st.inputs["Name"].default_value = "start"
    time = ng.nodes.new("GeometryNodeInputSceneTime")
    t = math_node(ng, "DIVIDE", math_node(ng, "SUBTRACT", time.outputs["Frame"], st.outputs["Attribute"]), FPS)
    dead = math_node(ng, "ADD", math_node(ng, "LESS_THAN", t, 0.0), math_node(ng, "GREATER_THAN", t, life))
    dead = math_node(ng, "ADD", dead, math_node(ng, "GREATER_THAN", dup.outputs["Duplicate Index"], cnt.outputs["Attribute"]))
    dele = ng.nodes.new("GeometryNodeDeleteGeometry")
    dele.domain = "POINT"
    L.new(dup.outputs["Geometry"], dele.inputs["Geometry"])
    L.new(math_node(ng, "GREATER_THAN", dead, 0.5), dele.inputs["Selection"])

    idx = ng.nodes.new("GeometryNodeInputIndex")
    rv = ng.nodes.new("FunctionNodeRandomValue")
    rv.data_type = "FLOAT_VECTOR"
    sock(rv.inputs, "Min", "VECTOR").default_value = (-1, -1, 0.15)
    sock(rv.inputs, "Max", "VECTOR").default_value = (1, 1, 1.4)
    L.new(dup.outputs["Duplicate Index"], sock(rv.inputs, "Seed"))
    rspd = ng.nodes.new("FunctionNodeRandomValue")
    rspd.data_type = "FLOAT"
    sock(rspd.inputs, "Min", "VALUE").default_value = 1.2
    sock(rspd.inputs, "Max", "VALUE").default_value = 4.5
    sock(rspd.inputs, "Seed").default_value = 7
    L.new(dup.outputs["Duplicate Index"], sock(rspd.inputs, "ID"))
    vel0 = vmath(ng, "SCALE", vmath(ng, "NORMALIZE", sock(rv.outputs, "Value", "VECTOR")),
                 scale=sock(rspd.outputs, "Value", "VALUE"))
    grav = ng.nodes.new("ShaderNodeCombineXYZ")
    L.new(math_node(ng, "MULTIPLY", math_node(ng, "MULTIPLY", t, t), -4.9), grav.inputs["Z"])
    off = vmath(ng, "ADD", vmath(ng, "SCALE", vel0, scale=t), grav.outputs[0])
    sp = ng.nodes.new("GeometryNodeSetPosition")
    L.new(dele.outputs["Geometry"], sp.inputs["Geometry"])
    L.new(off, sp.inputs["Offset"])
    gv = ng.nodes.new("ShaderNodeCombineXYZ")
    L.new(math_node(ng, "MULTIPLY", t, -9.8), gv.inputs["Z"])
    vel = vmath(ng, "ADD", vel0, gv.outputs[0])
    try:
        al = ng.nodes.new("FunctionNodeAlignRotationToVector")
        rot_out = al.outputs["Rotation"]
    except RuntimeError:
        al = ng.nodes.new("FunctionNodeAlignEulerToVector")
        rot_out = al.outputs["Rotation"]
    al.axis = "Z"
    L.new(vel, al.inputs["Vector"])
    cyl = ng.nodes.new("GeometryNodeMeshCylinder")
    cyl.inputs["Vertices"].default_value = 5
    cyl.inputs["Radius"].default_value = 0.0035
    cyl.inputs["Depth"].default_value = 0.09
    inst = ng.nodes.new("GeometryNodeInstanceOnPoints")
    L.new(sp.outputs["Geometry"], inst.inputs["Points"])
    L.new(cyl.outputs["Mesh"], inst.inputs["Instance"])
    L.new(rot_out, inst.inputs["Rotation"])
    L.new(math_node(ng, "SUBTRACT", 1.0, math_node(ng, "DIVIDE", t, life)), inst.inputs["Scale"])
    sm = ng.nodes.new("GeometryNodeSetMaterial")
    sm.inputs["Material"].default_value = mat
    L.new(inst.outputs["Instances"], sm.inputs["Geometry"])
    L.new(sm.outputs["Geometry"], go.inputs["Geometry"])
    o.modifiers.new("GN", "NODES").node_group = ng
    return o


# ----------------------------------------------------------------------------- кузов

# y, полуширина, порог, линия окон (belt), верх, полуширина остекления
STATIONS = [
    (2.38, 0.78, 0.38, 0.60, 0.63, 0.66),
    (2.22, 0.92, 0.33, 0.70, 0.74, 0.80),
    (1.85, 0.97, 0.32, 0.78, 0.82, 0.86),
    (1.20, 0.985, 0.32, 0.84, 0.88, 0.88),
    (0.70, 0.99, 0.32, 0.88, 0.93, 0.86),
    (0.25, 0.99, 0.32, 0.90, 1.16, 0.74),
    (-0.20, 0.99, 0.32, 0.91, 1.33, 0.68),
    (-0.95, 0.995, 0.32, 0.92, 1.32, 0.66),
    (-1.45, 0.995, 0.32, 0.93, 1.17, 0.70),
    (-1.90, 0.985, 0.32, 0.94, 1.00, 0.82),
    (-2.22, 0.93, 0.34, 0.93, 0.97, 0.82),
    (-2.38, 0.82, 0.38, 0.88, 0.91, 0.74),
]
WHEEL_Y, WHEEL_X, WHEEL_R = 1.40, 0.86, 0.38


def belt_at(y):
    st = sorted(STATIONS, key=lambda s: s[0])
    if y <= st[0][0]:
        return st[0][3]
    for a, b in zip(st, st[1:]):
        if a[0] <= y <= b[0]:
            k = (y - a[0]) / (b[0] - a[0])
            return a[3] + (b[3] - a[3]) * k
    return st[-1][3]


def build_body_mesh():
    verts, faces = [], []
    rings = []
    for y, w, sill, belt, top, gw in STATIONS:
        right = [(w * 0.93, sill), (w, sill + 0.13), (w, belt - 0.12), (w * 0.975, belt),
                 (gw, belt + 0.45 * (top - belt)), (gw * 0.93, top - 0.03), (gw * 0.55, top)]
        prof = right + [(0, top)] + [(-x, z) for x, z in reversed(right)]
        start = len(verts)
        verts += [(x, y, z) for x, z in prof]
        rings.append(list(range(start, start + len(prof))))
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for j in range(n - 1):
            faces.append((a[j], a[j + 1], b[j + 1], b[j]))
    faces.append(tuple(rings[0]))
    faces.append(tuple(reversed(rings[-1])))
    me = bpy.data.meshes.new("BODY_cage")
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # нормали наружу: верх крыши должен смотреть вверх
    top_face = max(bm.faces, key=lambda f: f.calc_center_median().z)
    if top_face.normal.z < 0:
        for f in bm.faces:
            f.normal_flip()
    bm.to_mesh(me)
    bm.free()
    cage = bpy.data.objects.new("BODY_cage", me)
    link(cage)
    sub = cage.modifiers.new("Sub", "SUBSURF")
    sub.levels = sub.render_levels = 4
    dg = bpy.context.evaluated_depsgraph_get()
    full = bpy.data.meshes.new_from_object(cage.evaluated_get(dg))
    bpy.data.objects.remove(cage)
    bpy.data.meshes.remove(me)
    # вырезы колёсных арок
    bm = bmesh.new()
    bm.from_mesh(full)
    kill = []
    for f in bm.faces:
        c = f.calc_center_median()
        if abs(c.x) > 0.45:
            for wy in (WHEEL_Y, -WHEEL_Y):
                if math.hypot(c.y - wy, c.z - WHEEL_R) < 0.47:
                    kill.append(f)
                    break
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(full)
    bm.free()
    full.polygons.foreach_set("use_smooth", [True] * len(full.polygons))
    return full


def classify(c, n):
    s = "L" if c.x < 0 else "R"
    if c.z > belt_at(c.y) + 0.02 and -2.0 < c.y < 0.78:
        if abs(c.x) < 0.5 and -1.05 < c.y < -0.12:
            return "roof"
        if c.y >= -0.12 and abs(n.x) < 0.55:
            return "glass_front"
        if c.y <= -1.05 and abs(n.x) < 0.55:
            return "glass_rear"
        return "glass_" + s
    if c.y > 2.08 and n.z < 0.6:
        return "bumper_F"
    if c.y < -2.12 and n.z < 0.6:
        return "bumper_R"
    if n.z >= 0.6 and c.y > 0.65 and abs(c.x) < 0.8:
        return "hood"
    if n.z >= 0.6 and c.y < -1.55 and abs(c.x) < 0.8:
        return "trunk"
    if c.y > 0.72:
        return "fender_F" + s
    if c.y > -1.0:
        return "door_" + s
    return "fender_R" + s


def split_panels(full, mats, coll):
    groups = {}
    for p in full.polygons:
        groups.setdefault(classify(p.center, p.normal), []).append(p.index)
    panels = {}
    for name, idxs in groups.items():
        bm = bmesh.new()
        bm.from_mesh(full)
        bm.faces.ensure_lookup_table()
        keep = set(idxs)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context="FACES")
        cen = sum((v.co for v in bm.verts), Vector()) / max(1, len(bm.verts))
        for v in bm.verts:
            v.co = (v.co - cen) * 0.994  # микрозазор между панелями
        me = bpy.data.meshes.new("CAR_" + name)
        bm.to_mesh(me)
        bm.free()
        o = link(bpy.data.objects.new("CAR_" + name, me), coll)
        o.location = cen
        glass = name.startswith("glass")
        o.data.materials.append(mats["glass"] if glass else mats["paint"])
        sol = o.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness = 0.008 if glass else 0.022
        sol.offset = -1
        panels[name] = o
    return panels


# ----------------------------------------------------------------------------- колёса и начинка


def make_wheel(name, mats, coll, side):
    """side=-1 левое (внешняя сторона -X), +1 правое."""
    root = link(bpy.data.objects.new(name, None), coll)
    root.empty_display_size = 0.4
    rotY = (0, math.pi / 2, 0)
    tire = [(-0.14, 0.272), (-0.146, 0.30), (-0.14, 0.352), (-0.12, 0.374), (-0.08, 0.38),
            (0.08, 0.38), (0.12, 0.374), (0.14, 0.352), (0.146, 0.30), (0.14, 0.272)]
    rim = [(-0.12, 0.262), (0.10, 0.262), (0.135, 0.276), (0.148, 0.272), (0.13, 0.25), (0.10, 0.245),
           (-0.12, 0.245)]
    parts = [
        lathe(name + "_tire", [(x * side, r) for x, r in tire], 96, mats["rubber"], coll),
        lathe(name + "_rim", [(x * side, r) for x, r in rim], 96, mats["rim"], coll),
        cylinder(name + "_disc", 0.2, 0.03, 48, loc=(-0.06 * side, 0, 0), rot=rotY, mat=mats["steel"], coll=coll),
        cylinder(name + "_hub", 0.055, 0.05, 24, loc=(0.135 * side, 0, 0), rot=rotY, mat=mats["rim_dark"], coll=coll),
        cylinder(name + "_cap", 0.03, 0.012, 24, loc=(0.163 * side, 0, 0), rot=rotY, mat=mats["caliper"], coll=coll),
    ]
    for k in range(5):
        a = 2 * math.pi * k / 5
        sp = box(f"{name}_spoke{k}", (0.035, 0.055, 0.21), mat=mats["rim_dark"], coll=coll, bevel=0.008)
        sp.location = (0.128 * side, 0.152 * math.sin(a), 0.152 * math.cos(a))
        sp.rotation_euler = (-a, 0, 0)
        parts.append(sp)
    for p in parts:
        p.parent = root
    return root


def make_bolts(wheel_root, mats, coll, side):
    bolts = []
    for k in range(5):
        a = 2 * math.pi * k / 5 + math.pi / 5
        b = cylinder(f"{wheel_root.name}_bolt{k}", 0.014, 0.04, 6, rot=(0, math.pi / 2, 0),
                     mat=mats["steel"], coll=coll, smooth=False)
        b.location = wheel_root.location + Vector((0.16 * side, 0.075 * math.sin(a), 0.075 * math.cos(a)))
        bolts.append(b)
    return bolts


# ----------------------------------------------------------------------------- окружение


def setup_world(scene, sun_dir):
    world = bpy.data.worlds.new("World")
    scene.world = world
    try:
        world.use_nodes = True
    except Exception:
        pass
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    sky = nt.nodes.new("ShaderNodeTexSky")
    for t in ("MULTIPLE_SCATTERING", "NISHITA", "SINGLE_SCATTERING", "HOSEK_WILKIE"):
        try:
            sky.sky_type = t
            break
        except TypeError:
            continue
    el = math.asin(-sun_dir.z)
    try:
        sky.sun_elevation = el
        # направление НА солнце = -sun_dir; Blender считает азимут от +Y по часовой… подобрано визуально
        sky.sun_rotation = math.atan2(-sun_dir.x, -sun_dir.y) * -1 + math.pi / 2
        sky.sun_size = math.radians(1.2)
        sky.sun_intensity = 0.6
        sky.air_density = 1.0
        sky.dust_density = 1.2
        sky.altitude = 120
    except Exception:
        pass
    nt.links.new(sky.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.35


def setup_env(mats, coll):
    g = mesh_obj("ENV_ground", [(-80, -80, 0), (80, -80, 0), (80, 80, 0), (-80, 80, 0)], [(0, 1, 2, 3)],
                 mats["asphalt"], coll)
    # разметка парковки
    for x in (-1.45, 1.45, -4.35, 4.35):
        box(f"ENV_line_{x}", (0.1, 5.4, 0.004), loc=(x, -0.2, 0.002), mat=mats["paint_line"], coll=coll)
    box("ENV_line_back", (8.8, 0.1, 0.004), loc=(0, -2.9, 0.002), mat=mats["paint_line"], coll=coll)
    # бордюр и дома на заднем плане (силуэты многоэтажек)
    box("ENV_curb", (40, 0.3, 0.15), loc=(0, -6.5, 0.075), mat=mats["concrete"], coll=coll)
    rng = random.Random(3)
    for i in range(9):
        a = math.radians(-40 + i * 22) + math.pi * 1.25
        d = rng.uniform(32, 55)
        h = rng.choice([15, 27, 27, 30, 15])
        b = box(f"ENV_block{i}", (rng.uniform(12, 40), 12, h),
                loc=(d * math.cos(a), d * math.sin(a), h / 2), mat=mats["concrete"], coll=coll)
        b.rotation_euler.z = a + math.pi / 2
    for i, (x, y) in enumerate([(-6, 5), (6, 7), (-7, -4), (7, -3)]):
        cylinder(f"ENV_pole{i}", 0.06, 7, 12, loc=(x, y, 3.5), mat=mats["steel_dark"], coll=coll)
    return g


# ----------------------------------------------------------------------------- сцена


def build():
    reset()
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, FRAMES
    scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Punchy"
    except TypeError:
        try:
            scene.view_settings.look = "Punchy"
        except TypeError:
            pass

    C_CAR, C_FX, C_ENV, C_CAM = (new_coll(n) for n in ("CAR_parts", "FX", "ENV", "CAMS"))
    mats = {
        "paint": material("M_paint_matte_graphite", (0.018, 0.019, 0.021), rough=0.42, coat=0.25),
        "glass": material("M_glass_tint", (0.25, 0.3, 0.33), rough=0.02, transmission=1.0, ior=1.5),
        "rubber": material("M_rubber", (0.012, 0.012, 0.012), rough=0.85),
        "rim": material("M_rim_black", (0.02, 0.02, 0.022), rough=0.25, metal=1.0),
        "rim_dark": material("M_rim_gloss", (0.03, 0.03, 0.035), rough=0.18, metal=1.0),
        "steel": material("M_steel", (0.55, 0.55, 0.56), rough=0.28, metal=1.0),
        "steel_dark": material("M_steel_dark", (0.12, 0.12, 0.13), rough=0.4, metal=1.0),
        "carbon": material("M_carbon", (0.03, 0.03, 0.032), rough=0.3, metal=0.4),
        "caliper": material("M_caliper_orange", ORANGE, rough=0.3, coat=0.6),
        "seat": material("M_alcantara", (0.025, 0.025, 0.027), rough=0.9),
        "head": material("M_headlight", (1, 1, 1), rough=0.2, emit=ORANGE, strength=0.0),
        "tail": material("M_taillight", (0.2, 0.0, 0.0), rough=0.2, emit=(1, 0.02, 0.01), strength=0.0),
        "holo": material("M_holo", ORANGE, emit=ORANGE, strength=7.0),
        "spark": material("M_spark", (1, 0.6, 0.2), emit=(1, 0.55, 0.15), strength=60.0),
        "screen": material("M_screen", (0, 0, 0), emit=ORANGE, strength=3.0),
        "asphalt": material("M_asphalt", (0.035, 0.035, 0.037), rough=0.62),
        "paint_line": material("M_line", (0.75, 0.75, 0.7), rough=0.7),
        "concrete": material("M_concrete", (0.32, 0.3, 0.28), rough=0.9),
    }
    # мокрый асфальт: шум управляет шероховатостью (лужи бликуют)
    nt = mats["asphalt"].node_tree
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.35
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.45, 0.62
    ramp.color_ramp.elements[0].color = (0.08, 0.08, 0.08, 1)
    ramp.color_ramp.elements[1].color = (0.7, 0.7, 0.7, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Roughness"])

    # --- солнце: низкое, контровое для кадра SH08
    sun_dir = Vector((-0.95, 0.12, -0.09)).normalized()
    sun = bpy.data.objects.new("LIGHT_sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 4.5
    sun.data.color = (1.0, 0.8, 0.62)
    sun.data.angle = math.radians(1.5)
    sun.rotation_euler = sun_dir.to_track_quat("-Z", "Y").to_euler()
    link(sun, C_ENV)
    setup_world(scene, sun_dir)
    setup_env(mats, C_ENV)

    # --- кузов
    full = build_body_mesh()
    body_ref = link(bpy.data.objects.new("BODY_full_ref", full), C_FX)
    panels = split_panels(full, mats, C_CAR)
    holo = holo_contour(body_ref, mats["holo"], C_FX)
    body_ref.hide_render = True
    body_ref.hide_viewport = True

    # --- рама и начинка
    chassis = box("CAR_chassis", (1.55, 4.1, 0.09), loc=(0, 0, 0.27), mat=mats["carbon"], coll=C_CAR, bevel=0.02)
    for x in (-0.6, 0.6):
        r = box(f"CAR_rail{x}", (0.12, 4.3, 0.14), loc=(x, 0, 0.0), mat=mats["steel_dark"], coll=C_CAR, bevel=0.015)
        r.location = (x, 0, 0.36)
        parent_to(r, chassis)
    for y in (WHEEL_Y, -WHEEL_Y, 0.0):
        r = box(f"CAR_cross{y}", (1.6, 0.1, 0.1), loc=(0, y, 0.36), mat=mats["steel_dark"], coll=C_CAR, bevel=0.01)
        parent_to(r, chassis)
    engine = box("CAR_engine", (0.78, 0.7, 0.36), loc=(0, 1.55, 0.55), mat=mats["steel_dark"], coll=C_CAR, bevel=0.03)
    cover = box("CAR_engine_cover", (0.5, 0.5, 0.04), loc=(0, 1.55, 0.75), mat=mats["caliper"], coll=C_CAR, bevel=0.01)
    parent_to(cover, engine)
    axles = [cylinder(f"CAR_axle{y}", 0.035, 1.6, 16, loc=(0, y, WHEEL_R), rot=(0, math.pi / 2, 0),
                      mat=mats["steel"], coll=C_CAR) for y in (WHEEL_Y, -WHEEL_Y)]
    dash = box("CAR_dash", (1.75, 0.38, 0.22), loc=(0, 0.48, 0.78), mat=mats["carbon"], coll=C_CAR, bevel=0.04)
    scr = box("CAR_screen", (0.5, 0.02, 0.16), loc=(0.05, 0.28, 0.93), rot=(math.radians(-15), 0, 0),
              mat=mats["screen"], coll=C_CAR)
    parent_to(scr, dash)
    steer = torus("CAR_steering", 0.17, 0.02, loc=(-0.42, 0.2, 0.86), rot=(math.radians(65), 0, 0),
                  mat=mats["carbon"], coll=C_CAR)
    seats = []
    for x in (-0.42, 0.42):
        s = box(f"CAR_seat{x}", (0.5, 0.5, 0.14), loc=(x, -0.45, 0.42), mat=mats["seat"], coll=C_CAR, bevel=0.05)
        bk = box(f"CAR_seatback{x}", (0.5, 0.12, 0.65), loc=(x, -0.72, 0.75), rot=(math.radians(-14), 0, 0),
                 mat=mats["seat"], coll=C_CAR, bevel=0.05)
        parent_to(bk, s)
        seats.append(s)

    # --- колёса
    wheels, calipers = {}, {}
    for key, sx, sy in (("FL", -1, 1), ("FR", 1, 1), ("RL", -1, -1), ("RR", 1, -1)):
        w = make_wheel("WHEEL_" + key, mats, C_CAR, sx)
        w.location = (WHEEL_X * sx, WHEEL_Y * sy, WHEEL_R)
        wheels[key] = w
        cal = box("CAR_caliper_" + key, (0.07, 0.11, 0.17), mat=mats["caliper"], coll=C_CAR, bevel=0.015)
        cal.location = (WHEEL_X * sx - 0.02 * sx, WHEEL_Y * sy - 0.15, WHEEL_R + 0.1)
        cal.rotation_euler = (math.radians(35), 0, 0)
        calipers[key] = cal
    bolts = make_bolts(wheels["FL"], mats, C_CAR, -1)

    # --- фары и фонари: сегменты, посаженные лучом на поверхность кузова
    dg = bpy.context.evaluated_depsgraph_get()
    body_ref.hide_viewport = False
    dg.update()
    head_segs, tail_segs = [], []
    for kind, ysign, z, lst, mat in (("head", 1, 0.62, head_segs, mats["head"]), ("tail", -1, 0.84, tail_segs, mats["tail"])):
        n = 14
        for i in range(n):
            x = -0.8 + 1.6 * i / (n - 1)
            ok, loc, nor, _ = body_ref.ray_cast(Vector((x, 6 * ysign, z)), Vector((0, -ysign, 0)))
            if not ok:
                continue
            seg = box(f"CAR_{kind}{i:02d}", (0.1, 0.02, 0.028), mat=mat.copy(), coll=C_CAR)
            seg.location = loc + nor * 0.012
            seg.rotation_euler = nor.to_track_quat("Y", "Z").to_euler()
            lst.append(seg)
    body_ref.hide_viewport = True

    # ============================== ХРОНОМЕТРАЖ ==============================
    # SH06 (1–72): контур → рама → двигатель → оси → салон → три колеса
    fly_in(chassis, 30, 12, (0, 0, 5.5), (0.25, -0.15, 0.6))
    impact(30, 0.035, None)
    for cx, cy in ((-0.7, 1.9), (0.7, 1.9), (-0.7, -1.9), (0.7, -1.9)):
        impact(30, 0, (cx, cy, 0.25), 45)
    fly_in(engine, 40, 9, (0, 0.5, 4.5), (0.6, 0.2, 1.2))
    impact(40, 0.018, (0, 1.55, 0.4), 25)
    for i, a in enumerate(axles):
        fly_in(a, 44 + i * 2, 8, (6 * (1 if i else -1), 0, 0.3), (0, 0, 0))
    fly_in(dash, 48, 8, (0, 3.5, 2.5), (0.8, 0, 0), "BACK", "EASE_OUT")
    fly_in(steer, 51, 8, (-2.5, 1.5, 2.5), (0, 2.5, 0), "BACK", "EASE_OUT")
    for i, s in enumerate(seats):
        fly_in(s, 50 + i * 2, 8, (4 * (1 if i else -1), -2, 2.5), (0, 0, 1.6), "BACK", "EASE_OUT")
    for key, f in (("RR", 56), ("RL", 60), ("FR", 64)):
        fly_in(calipers[key], f - 4, 6, (0, 0, 3), (1, 0, 0))
        side = 1 if key in ("FR", "RR") else -1
        fly_in(wheels[key], f, 10, (5.5 * side, 0, 0.6), (0, 0, 0), "BACK", "EASE_OUT")
        wheels[key].keyframe_insert("rotation_euler", frame=f - 10)
        impact(f, 0.012, wheels[key].location + Vector((0, 0, -0.3)), 20)
    # вращение колёс при подлёте
    for key, f in (("RR", 56), ("RL", 60), ("FR", 64)):
        w = wheels[key]
        w.rotation_euler.x = 0
        w.keyframe_insert("rotation_euler", frame=f)
        w.rotation_euler.x = -math.pi * 6
        w.keyframe_insert("rotation_euler", frame=f - 10)
        w.rotation_euler.x = 0
        set_interp(w, f - 10, "QUART", "EASE_OUT")

    # SH07 (73–120): суппорт → колесо FL → 5 болтов с искрами
    fly_in(calipers["FL"], 80, 6, (0, 0, 1.4), (1.4, 0, 0))
    impact(80, 0.02, calipers["FL"].location, 18)
    w = wheels["FL"]
    fly_in(w, 92, 10, (-3.2, 0, 0.15), (0, 0, 0), "BACK", "EASE_OUT")
    w.rotation_euler.x = math.pi * 8
    w.keyframe_insert("rotation_euler", frame=82)
    w.rotation_euler.x = 0
    w.keyframe_insert("rotation_euler", frame=92)
    set_interp(w, 82, "QUART", "EASE_OUT")
    impact(92, 0.03, None)
    for i, b in enumerate(bolts):
        f = 97 + i * 4
        fly_in(b, f, 5, (-0.45, 0, 0), (math.pi * 6, 0, 0), "CUBIC", "EASE_OUT")
        impact(f, 0.008, b.location + Vector((-0.02, 0, 0)), 30)

    # SH08 (121–192): панели кузова захлопываются каскадом, стёкла, фары
    order = [("fender_FL", 128), ("fender_FR", 130), ("bumper_F", 133), ("hood", 137),
             ("door_L", 141), ("door_R", 143), ("fender_RL", 146), ("fender_RR", 148),
             ("bumper_R", 150), ("trunk", 152), ("roof", 157),
             ("glass_front", 163), ("glass_L", 166), ("glass_R", 166), ("glass_rear", 168)]
    for name, f in order:
        p = panels.get(name)
        if not p:
            continue
        c = p.location
        out = Vector((c.x * 2.2, c.y * 0.6, 0)).normalized() * 2.6 + Vector((0, 0, 2.2 + random.uniform(0, 1)))
        rot = tuple(random.uniform(-0.7, 0.7) for _ in range(3))
        fly_in(p, f, 7 if not name.startswith("glass") else 6, tuple(out), rot)
        glass = name.startswith("glass")
        impact(f, 0.006 if glass else 0.014, None if glass else c, 0 if glass else 14)
    # отставшие панели (если классификация дала лишние куски) — тоже прилетают
    for name, p in panels.items():
        if name not in dict(order):
            fly_in(p, 158, 7, (0, 0, 3), (0.4, 0.3, 0.2))

    # фары: пауза 0.3 с → загораются слева направо
    for i, seg in enumerate(sorted(head_segs, key=lambda s: s.location.x)):
        e = seg.active_material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        f = 176 + i // 2
        e.default_value = 0
        e.keyframe_insert("default_value", frame=f - 1)
        e.default_value = 90
        e.keyframe_insert("default_value", frame=f + 1)
        e.default_value = 35
        e.keyframe_insert("default_value", frame=f + 4)
    for seg in tail_segs:
        e = seg.active_material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        e.default_value = 0
        e.keyframe_insert("default_value", frame=175)
        e.default_value = 25
        e.keyframe_insert("default_value", frame=178)
    for x in (-0.6, 0.6):
        sp = bpy.data.objects.new(f"LIGHT_head{x}", bpy.data.lights.new(f"head{x}", "SPOT"))
        sp.data.color = ORANGE
        sp.data.spot_size = math.radians(70)
        sp.data.spot_blend = 0.6
        sp.location = (x, 2.45, 0.62)
        sp.rotation_euler = (math.radians(-80), 0, 0)
        sp.data.energy = 0
        sp.data.keyframe_insert("energy", frame=177)
        sp.data.energy = 1500
        sp.data.keyframe_insert("energy", frame=183)
        link(sp, C_FX)
    impact(183, 0.01, None)

    sparks_system(mats["spark"], C_FX)

    # ============================== КАМЕРЫ ==============================
    def camera(name, lens):
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        cam.data.lens = lens
        cam.data.sensor_fit = "VERTICAL"
        cam.data.sensor_height = 36
        cam.data.clip_start = 0.05
        cam.data.clip_end = 500
        return link(cam, C_CAM)

    def target(name, loc):
        t = link(bpy.data.objects.new(name, None), C_CAM)
        t.location = loc
        return t

    def track(cam, tgt):
        c = cam.constraints.new("TRACK_TO")
        c.target = tgt
        c.track_axis = "TRACK_NEGATIVE_Z"
        c.up_axis = "UP_Y"

    # SH06: строго сверху, медленный поворот 15°
    c6 = camera("CAM_SH06_top", 35)
    c6.location = (0, 0.1, 8.6)
    c6.rotation_euler = (0, 0, 0)
    c6.keyframe_insert("rotation_euler", frame=1)
    c6.rotation_euler = (0, 0, math.radians(-15))
    c6.keyframe_insert("rotation_euler", frame=72)
    c6.data.dof.use_dof = False

    # SH07: колесо FL крупно, наезд
    c7 = camera("CAM_SH07_wheel", 70)
    t7 = target("TGT_SH07", (-0.95, 1.36, 0.4))
    wl = Vector((-0.86, 1.4, 0.38))
    d7 = Vector((-0.93, 0.33, 0.12)).normalized()
    c7.location = wl + d7 * 3.0
    c7.keyframe_insert("location", frame=73)
    c7.location = wl + d7 * 2.45
    c7.keyframe_insert("location", frame=120)
    track(c7, t7)
    c7.data.dof.use_dof = True
    c7.data.dof.focus_object = t7
    c7.data.dof.aperture_fstop = 2.8

    # SH08: 3/4 спереди-слева, низкая точка, наезд к фарам
    c8 = camera("CAM_SH08_34", 35)
    t8 = target("TGT_SH08", (0.0, 0.45, 0.95))
    c8.location = (-4.4, 6.6, 0.55)
    c8.keyframe_insert("location", frame=121)
    c8.location = (-3.55, 5.5, 0.5)
    c8.keyframe_insert("location", frame=192)
    t8.keyframe_insert("location", frame=121)
    t8.location = (0.1, 1.4, 0.8)
    t8.keyframe_insert("location", frame=192)
    track(c8, t8)
    c8.data.dof.use_dof = True
    c8.data.dof.focus_distance = 6.2
    c8.data.dof.aperture_fstop = 4.0

    for cam, a, b in ((c6, 1, 73), (c7, 73, 121), (c8, 121, 193)):
        shake(cam, a, b)
    for name, f, cam in (("SH06", 1, c6), ("SH07", 73, c7), ("SH08", 121, c8)):
        m = scene.timeline_markers.new(name, frame=f)
        m.camera = cam
    scene.camera = c6
    scene.frame_set(1)
    return scene


# ----------------------------------------------------------------------------- рендер


def setup_render(scene, engine, samples, scale):
    scene.render.resolution_percentage = scale
    if engine == "CYCLES":
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 6
        scene.render.use_motion_blur = True
        scene.render.motion_blur_shutter = 0.5
    else:
        scene.render.engine = "BLENDER_EEVEE"
        try:
            scene.eevee.taa_render_samples = samples
        except Exception:
            pass
        scene.render.use_motion_blur = True
    scene.render.film_transparent = False
    setup_compositor(scene)


def setup_compositor(scene):
    """Блум (Glare) + лёгкий анаморфный блик. Для Blender 5.x и 4.x."""
    try:
        if hasattr(scene, "compositing_node_group"):
            ng = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
            ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            scene.compositing_node_group = ng
            out = ng.nodes.new("NodeGroupOutput")
            out_in = out.inputs[0]
        else:
            scene.use_nodes = True
            ng = scene.node_tree
            ng.nodes.clear()
            out = ng.nodes.new("CompositorNodeComposite")
            out_in = out.inputs["Image"]
        rl = ng.nodes.new("CompositorNodeRLayers")
        bloom = ng.nodes.new("CompositorNodeGlare")
        streak = ng.nodes.new("CompositorNodeGlare")
        for n, gtype in ((bloom, "BLOOM"), (streak, "STREAKS")):
            if "Type" in n.inputs:  # 5.x: параметры — сокеты
                n.inputs["Type"].default_value = gtype.title() if gtype != "BLOOM" else "Bloom"
            else:
                n.glare_type = gtype
        def setp(n, sock_name, attr, val):
            if sock_name in n.inputs:
                n.inputs[sock_name].default_value = val
            elif hasattr(n, attr):
                setattr(n, attr, val)
        setp(bloom, "Threshold", "threshold", 1.6)
        setp(bloom, "Strength", "mix", 0.35 if "Strength" in bloom.inputs else -0.3)
        setp(bloom, "Size", "size", 0.45)
        setp(streak, "Threshold", "threshold", 8.0)
        setp(streak, "Streaks", "streaks", 2)
        setp(streak, "Diagonal", "use_rotate_45", False)
        setp(streak, "Strength", "mix", 0.18 if "Strength" in streak.inputs else -0.7)
        ng.links.new(rl.outputs["Image"], bloom.inputs["Image"])
        ng.links.new(sock(bloom.outputs, "Image"), streak.inputs["Image"])
        ng.links.new(sock(streak.outputs, "Image"), out_in)
    except Exception as e:  # компоновщик — не критичен
        print("compositor skipped:", e)


def camera_at(scene, f):
    cam = None
    for m in sorted(scene.timeline_markers, key=lambda m: m.frame):
        if m.frame <= f:
            cam = m.camera
    return cam


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--save")
    ap.add_argument("--stills")
    ap.add_argument("--frames", default="30,64,100,140,186")
    ap.add_argument("--anim")
    ap.add_argument("--range", default=None, help="напр. 1-72")
    ap.add_argument("--engine", default="CYCLES")
    ap.add_argument("--samples", type=int, default=48)
    ap.add_argument("--scale", type=int, default=50)
    a = ap.parse_args(argv)
    scene = build()
    setup_render(scene, a.engine, a.samples, a.scale)
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save), compress=True)
    if a.stills:
        os.makedirs(a.stills, exist_ok=True)
        for f in [int(x) for x in a.frames.split(",")]:
            scene.frame_set(f)
            scene.camera = camera_at(scene, f)
            scene.render.filepath = os.path.join(os.path.abspath(a.stills), f"f{f:03d}.png")
            bpy.ops.render.render(write_still=True)
    if a.anim:
        os.makedirs(a.anim, exist_ok=True)
        lo, hi = (1, FRAMES) if not a.range else map(int, a.range.split("-"))
        for f in range(lo, hi + 1):
            out = os.path.join(os.path.abspath(a.anim), f"{f:04d}.png")
            if os.path.exists(out):
                continue
            scene.frame_set(f)
            scene.camera = camera_at(scene, f)
            scene.render.filepath = out
            bpy.ops.render.render(write_still=True)
            print("frame", f, flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if bpy.app.background or argv:
        main(argv)
    else:
        build()  # запуск из Text Editor в Blender GUI
