# -*- coding: utf-8 -*-
"""Higher-level procedural assets for 《成都 · 烟火与雪山》."""
import bpy, math, random
from mathutils import Vector, Euler
import cd_lib as L
from cd_lib import cube, sphere, ico, cyl, cone, torus, plane, tube, mesh_obj, empty, mat, emission_mat

TAU = 2 * math.pi

# ----------------------------------------------------------------------------- lathe
def lathe(name, loc, profile, material, segments=36, rot=(0, 0, 0), parent=None, smooth_shade=True, close_ends=False):
    """Surface of revolution around Z from [(r,z), ...]."""
    verts, faces = [], []
    n = len(profile)
    for i in range(segments):
        a = TAU * i / segments
        ca, sa = math.cos(a), math.sin(a)
        for r, z in profile:
            verts.append((r * ca, r * sa, z))
    for i in range(segments):
        ni = (i + 1) % segments
        for j in range(n - 1):
            a = i * n + j; b = ni * n + j; c = ni * n + j + 1; d = i * n + j + 1
            faces.append((a, b, c, d))
    if close_ends:
        faces.append(tuple(i * n for i in range(segments - 1, -1, -1)))
        faces.append(tuple(i * n + n - 1 for i in range(segments)))
    return mesh_obj(name, verts, faces, material, loc=loc, rot=rot, smooth_shade=smooth_shade, parent=parent)

def bowl_mesh(name, loc, radius, height, material, rim=0.06, segments=36, parent=None):
    """Open bowl with wall thickness (exterior + interior)."""
    prof = [
        (radius * 0.36, 0.0), (radius * 0.62, height * 0.12), (radius * 0.9, height * 0.55),
        (radius, height), (radius - rim, height), (radius * 0.86, height * 0.55),
        (radius * 0.58, height * 0.18), (radius * 0.30, 0.06),
    ]
    return lathe(name, loc, prof, material, segments=segments, parent=parent, close_ends=False)

# ----------------------------------------------------------------------------- roofs
def chinese_roof(name, loc, width, depth, height, mat_tile, mat_ridge, rot_z=0.0, upturn=0.55,
                 thickness=0.10, ribs=5, parent=None, ridge=True):
    """Gable roof with concave slopes and upturned corners. Ridge runs along local X."""
    root = empty(name, loc, parent=parent)
    root.rotation_euler = (0, 0, rot_z)
    nu, nv = 22, 8
    verts, faces = [], []
    for side in (-1, 1):
        base = len(verts)
        for j in range(nv + 1):
            v = j / nv
            for i in range(nu + 1):
                u = i / nu
                x = (u - 0.5) * width
                y = side * (v * depth * 0.5)
                z = height * (1 - v ** 1.45) + upturn * ((abs(2 * u - 1)) ** 6) * (v ** 2.2)
                verts.append((x, y, z))
        for j in range(nv):
            for i in range(nu):
                a = base + j * (nu + 1) + i; b = a + 1; c = a + nu + 2; d = a + nu + 1
                faces.append((a, b, c, d) if side == 1 else (a, d, c, b))
    roof = mesh_obj(name + "_tiles", verts, faces, mat_tile, smooth_shade=True, parent=root)
    sol = roof.modifiers.new("Solidify", 'SOLIDIFY'); sol.thickness = thickness; sol.offset = -1.0
    bev = roof.modifiers.new("Bevel", 'BEVEL'); bev.width = 0.04; bev.segments = 2; bev.limit_method = 'ANGLE'; bev.angle_limit = 0.8
    # tile ribs
    if ribs > 0:
        for k in range(ribs):
            u = (k + 0.5) / ribs
            x = (u - 0.5) * width
            corner = (abs(2 * u - 1)) ** 6
            for side in (-1, 1):
                pts = []
                for j in range(7):
                    v = 0.03 + 0.97 * j / 6
                    y = side * v * depth * 0.5
                    z = height * (1 - v ** 1.45) + upturn * corner * (v ** 2.2) + 0.05
                    pts.append((x, y, z))
                tube(f"{name}_rib_{k}_{side}", pts, 0.052, mat_ridge, spline='POLY', bevel_res=1, parent=root)
    if ridge:
        cyl(name + "_ridge", (0, 0, height + 0.07), 0.11, width * 1.03, mat_ridge, vertices=12, rot=(0, math.pi / 2, 0), parent=root, bevel=0.02)
        for sgn in (-1, 1):
            pts = [(sgn * width * 0.5, 0, height + 0.07), (sgn * (width * 0.5 + 0.28), 0, height + 0.2),
                   (sgn * (width * 0.5 + 0.42), 0, height + 0.52)]
            tube(f"{name}_horn_{sgn}", pts, 0.10, mat_ridge, radii=[1.0, 0.85, 0.35], parent=root)
    return root

def pyramid_roof(name, loc, size, height, mat_tile, mat_ridge, rot_z=0.0, upturn=0.7, ribs=4,
                 thickness=0.10, parent=None, finial=True):
    """Hip/pyramid roof for pavilions and pagodas with upturned corners."""
    root = empty(name, loc, parent=parent)
    root.rotation_euler = (0, 0, rot_z)
    nu, nv = 14, 7
    verts, faces = [], []
    for side in range(4):
        base = len(verts)
        ang = side * math.pi / 2
        ca, sa = math.cos(ang), math.sin(ang)
        for j in range(nv + 1):
            v = j / nv
            half = v * size * 0.5
            for i in range(nu + 1):
                u = i / nu
                lx = (u - 0.5) * 2 * half
                ly = half
                z = height * (1 - v ** 1.28) + upturn * ((abs(2 * u - 1)) ** 5) * (v ** 2.3)
                x = lx * ca - ly * sa
                y = lx * sa + ly * ca
                verts.append((x, y, z))
        for j in range(nv):
            for i in range(nu):
                a = base + j * (nu + 1) + i; b = a + 1; c = a + nu + 2; d = a + nu + 1
                faces.append((a, b, c, d))
    roof = mesh_obj(name + "_tiles", verts, faces, mat_tile, smooth_shade=True, parent=root)
    sol = roof.modifiers.new("Solidify", 'SOLIDIFY'); sol.thickness = thickness; sol.offset = -1.0
    bev = roof.modifiers.new("Bevel", 'BEVEL'); bev.width = 0.035; bev.segments = 2; bev.limit_method = 'ANGLE'; bev.angle_limit = 0.8
    # hip ridges
    for side in range(4):
        ang = side * math.pi / 2 + math.pi / 4
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for j in range(7):
            v = 0.04 + 0.96 * j / 6
            half = v * size * 0.5 * math.sqrt(2)
            # diagonal corner location: (u=1 on side) -> local x=half, y=half rotated
            # use corner direction at 45 deg, radius v*size/2*sqrt2
            r = v * size * 0.5 * math.sqrt(2)
            z = height * (1 - v ** 1.28) + upturn * (v ** 2.3) + 0.06
            pts.append((r * ca, r * sa, z))
        tube(f"{name}_hip_{side}", pts, 0.075, mat_ridge, spline='POLY', bevel_res=2, parent=root)
    if finial:
        cyl(name + "_finial", (0, 0, height + 0.22), 0.14, 0.5, mat_ridge, vertices=12, parent=root, bevel=0.03)
        sphere(name + "_finial_ball", (0, 0, height + 0.55), 0.20, mat_ridge, parent=root)
        cone(name + "_finial_tip", (0, 0, height + 0.86), 0.10, 0.45, mat_ridge, vertices=12, parent=root)
    return root

# ----------------------------------------------------------------------------- lantern
def lantern(name, loc, radius=0.28, color='#d62b1f', emit=4.0, light_energy=0.0, tassel=True,
            parent=None, gold_mat=None, body_mat=None, light_color='#ff7a3a'):
    root = empty(name, loc, parent=parent)
    gm = gold_mat or mat("gold_trim", '#e8b64c', rough=0.3, metal=0.9)
    bm = body_mat or mat("lantern_red", color, rough=0.35, emission=color, emit_strength=emit, coat=0.3)
    body = sphere(name + "_body", (0, 0, 0), radius, bm, scale=(1.0, 1.0, 1.18), parent=root)
    cyl(name + "_cap_top", (0, 0, radius * 1.12), radius * 0.42, radius * 0.22, gm, vertices=16, parent=root, bevel=0.02)
    cyl(name + "_cap_bot", (0, 0, -radius * 1.12), radius * 0.42, radius * 0.22, gm, vertices=16, parent=root, bevel=0.02)
    tube(name + "_string", [(0, 0, radius * 1.25), (0, 0, radius * 1.9)], 0.018, gm, spline='POLY', bevel_res=1, parent=root)
    if tassel:
        cyl(name + "_tassel_cap", (0, 0, -radius * 1.42), 0.04, 0.14, gm, vertices=10, parent=root)
        for k in range(5):
            a = TAU * k / 5
            tube(f"{name}_tassel_{k}", [(0, 0, -radius * 1.46), (0.04 * math.cos(a), 0.04 * math.sin(a), -radius * 2.05)], 0.018, mat("tassel_red", '#b01f1f', rough=0.7), spline='POLY', bevel_res=1, parent=root)
    if light_energy > 0:
        L.point_light(name + "_light", loc, light_energy, light_color, radius=radius * 1.2)
    return root

# ----------------------------------------------------------------------------- bamboo / trees
def leaf_cluster(name, loc, n=7, length=0.5, width=0.10, mat_leaf=None, seed=0, spread=1.1,
                 droop=0.55, parent=None, rot=(0, 0, 0)):
    rng = random.Random(seed)
    verts, faces = [], []
    for k in range(n):
        ang = rng.uniform(0, TAU)
        elev = rng.uniform(-0.15, 0.45)
        ln = length * rng.uniform(0.75, 1.25)
        wd = width * rng.uniform(0.75, 1.2)
        dx, dy = math.cos(ang), math.sin(ang)
        px, py = -dy, dx
        base = Vector((0, 0, 0))
        mid = Vector((dx * ln * 0.45, dy * ln * 0.45, ln * elev * 0.5))
        tip = Vector((dx * ln, dy * ln, ln * elev - droop * ln * 0.45))
        v0 = base
        v1 = mid + Vector((px * wd * 0.5, py * wd * 0.5, 0.02))
        v2 = tip
        v3 = mid - Vector((px * wd * 0.5, py * wd * 0.5, -0.02))
        b = len(verts)
        verts.extend([tuple(v0), tuple(v1), tuple(v2), tuple(v3)])
        faces.append((b, b + 1, b + 2)); faces.append((b, b + 2, b + 3))
    m = mat_leaf or mat("leaf_green", '#3e7d3a', rough=0.55, sss=0.15, sss_radius=(0.2, 0.5, 0.1))
    obj = mesh_obj(name, verts, faces, m, loc=loc, rot=rot, smooth_shade=False, parent=parent)
    return obj

def bamboo_stalk(name, loc, height=8.0, radius=0.075, seed=0, mat_stalk=None, mat_leaf=None,
                 leaf_mat2=None, nodes=True, parent=None, clusters=4, lean=0.0, rot_z=0.0):
    rng = random.Random(seed)
    ms = mat_stalk or mat("bamboo_stalk", '#6b9a3a', rough=0.42, coat=0.15)
    ml = mat_leaf or mat("bamboo_leaf", '#3c8a44', rough=0.5, sss=0.12)
    root = empty(name, loc, parent=parent)
    root.rotation_euler = (0, 0, rot_z)
    # slightly bent segmented stalk via poly tube with per-point radius
    pts, radii = [], []
    seg = 7
    for i in range(seg + 1):
        t = i / seg
        pts.append((lean * t * t + rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), height * t))
        radii.append(1.0 - 0.55 * t)
    tube(name + "_stalk", pts, radius, ms, spline='BEZIER', bevel_res=3, radii=radii, parent=root)
    if nodes:
        for i in range(1, seg):
            t = i / seg
            rr = radius * (1.0 - 0.55 * t)
            cyl(f"{name}_node_{i}", (lean * t * t, 0, height * t), rr * 1.22, 0.035, mat("bamboo_node", '#4f7a2d', rough=0.5), vertices=10, parent=root)
    # leaf clusters near top
    for k in range(clusters):
        t = 0.58 + 0.42 * (k / max(1, clusters - 1)) if clusters > 1 else 0.8
        z = height * t
        ang = rng.uniform(0, TAU)
        off = rng.uniform(0.1, 0.55) * (1.2 - 0.5 * t)
        cx, cy = lean * t * t + math.cos(ang) * off, math.sin(ang) * off
        lc = leaf_cluster(f"{name}_leaves_{k}", (cx, cy, z), n=rng.randint(6, 9),
                          length=rng.uniform(0.45, 0.75), width=0.11, mat_leaf=(ml if k % 2 == 0 or leaf_mat2 is None else leaf_mat2),
                          seed=seed * 31 + k, spread=1.0, droop=0.6, parent=root,
                          rot=(rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(0, TAU)))
    return root

def bamboo_instance(name, loc, height=9.0, seed=0, mat_stalk=None, mat_leaf=None, mat_leaf2=None, parent=None, lean=0.4):
    """Two or three culms + foliage, used inside a Geometry Nodes scatter collection."""
    root = empty(name, loc, parent=parent)
    rng = random.Random(seed)
    for i in range(3):
        dx, dy = rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35)
        h = height * rng.uniform(0.78, 1.12)
        bamboo_stalk(f"{name}_c{i}", (dx, dy, 0), height=h, radius=0.065, seed=seed * 17 + i,
                     mat_stalk=mat_stalk, mat_leaf=mat_leaf if i % 2 == 0 else (mat_leaf2 or mat_leaf),
                     nodes=False, parent=root, clusters=4, lean=lean * rng.uniform(0.4, 1.0), rot_z=rng.uniform(0, TAU))
    return root

def persimmon_tree(name, loc, height=3.2, seed=1, parent=None, scale=1.0):
    root = empty(name, loc, parent=parent)
    root.scale = (scale, scale, scale)
    rng = random.Random(seed)
    trunk_m = mat("tree_trunk", '#4a3324', rough=0.8, noise_bump=0.3, noise_scale=6.0)
    leaf_m = mat("persimmon_leaf", '#b5541e', rough=0.55, sss=0.1)
    leaf_m2 = mat("persimmon_leaf2", '#d17a25', rough=0.55, sss=0.1)
    fruit_m = mat("persimmon_fruit", '#f07a1a', rough=0.28, coat=0.35)
    # trunk
    tube(name + "_trunk", [(0, 0, 0), (0.05, 0.05, height * 0.45), (-0.05, 0.02, height * 0.72)], 0.16, trunk_m, radii=[1.15, 0.9, 0.55], parent=root)
    # branches + foliage clusters + fruits
    branch_ends = []
    for k in range(6):
        a = TAU * k / 6 + rng.uniform(-0.3, 0.3)
        r = rng.uniform(0.9, 1.5)
        z = height * rng.uniform(0.68, 0.95)
        end = (math.cos(a) * r, math.sin(a) * r, z)
        branch_ends.append(end)
        tube(f"{name}_branch_{k}", [(-0.05, 0.02, height * 0.6), (end[0] * 0.5, end[1] * 0.5, z * 0.88), end], 0.06, trunk_m, radii=[1.0, 0.75, 0.35], parent=root)
        leaf_cluster(f"{name}_lc_{k}", end, n=14, length=0.42, width=0.16, mat_leaf=(leaf_m if k % 2 else leaf_m2), seed=seed * 13 + k, droop=0.5, parent=root, rot=(rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(0, TAU)))
        # extra cluster
        leaf_cluster(f"{name}_lc2_{k}", (end[0] * 0.75, end[1] * 0.75, end[2] + 0.3), n=9, length=0.36, width=0.14, mat_leaf=leaf_m, seed=seed * 29 + k, droop=0.5, parent=root)
        for f in range(rng.randint(2, 4)):
            fx = end[0] + rng.uniform(-0.4, 0.4)
            fy = end[1] + rng.uniform(-0.4, 0.4)
            fz = end[2] - rng.uniform(0.15, 0.55)
            sphere(f"{name}_fruit_{k}_{f}", (fx, fy, fz), 0.105, fruit_m, scale=(1.0, 1.0, 0.85), parent=root, segments=14, rings=10)
            cyl(f"{name}_calyx_{k}_{f}", (fx, fy, fz + 0.085), 0.055, 0.025, mat("calyx", '#4a6a2a', rough=0.6), vertices=6, parent=root)
    return root

def pine_branch(name, loc, length=2.0, seed=0, mat_leaf=None, parent=None, rot=(0, 0, 0)):
    root = empty(name, loc, parent=parent); root.rotation_euler = rot
    ml = mat_leaf or mat("pine_leaf", '#1f4a3a', rough=0.6)
    tube(name + "_branch", [(0, 0, 0), (length * 0.5, 0.1, 0.15), (length, 0.05, 0.0)], 0.07, mat("pine_bark", '#3a2a20', rough=0.8), radii=[1.0, 0.7, 0.3], parent=root)
    rng = random.Random(seed)
    for k in range(7):
        t = 0.25 + 0.7 * k / 6
        x = length * t
        for s in (-1, 1):
            leaf_cluster(f"{name}_lf_{k}_{s}", (x, 0.05, 0.03), n=10, length=0.55, width=0.10, mat_leaf=ml, seed=seed * 7 + k + s, droop=0.1, parent=root, rot=(0.2 * s, rng.uniform(-0.3, 0.3), rng.uniform(-0.6, 0.6)))
    return root

def simple_tree(name, loc, height=5.0, canopy_radius=2.0, mat_leaf=None, seed=0, parent=None, trunk_mat=None, canopy_n=6):
    root = empty(name, loc, parent=parent)
    rng = random.Random(seed)
    tm = trunk_mat or mat("tree_trunk", '#4a3324', rough=0.8, noise_bump=0.3, noise_scale=6.0)
    lm = mat_leaf or mat("tree_leaf", '#3f7a3a', rough=0.65, sss=0.1)
    tube(name + "_trunk", [(0, 0, 0), (0.1, 0.05, height * 0.45), (0, 0, height * 0.72)], 0.16 * height / 5.0, tm, radii=[1.2, 0.85, 0.5], parent=root)
    for k in range(canopy_n):
        a = TAU * k / max(1, canopy_n) + rng.uniform(-0.3, 0.3)
        r = canopy_radius * rng.uniform(0.3, 0.65)
        ico(f"{name}_canopy_{k}", (math.cos(a) * r, math.sin(a) * r, height * rng.uniform(0.74, 0.98)), canopy_radius * rng.uniform(0.45, 0.7), lm, subdiv=2, scale=(1.0, 1.0, rng.uniform(0.65, 0.85)), parent=root)
    return root

# ----------------------------------------------------------------------------- buildings
def window_grid(name, loc, w, d, h, cols, rows, lit_mat, dark_mat, lit_ratio=0.55, seed=0,
                faces='FBLR', margin=0.14, win_w=0.55, win_h=0.55, parent=None, rot_z=0.0):
    """One mesh of window quads wrapped around a box (local origin at building center base)."""
    rng = random.Random(seed)
    verts, faces_lit, faces_dark = [], [], []
    def add_quad(p0, p1, p2, p3, lit):
        b = len(verts)
        verts.extend([p0, p1, p2, p3])
        (faces_lit if lit else faces_dark).append((b, b + 1, b + 2, b + 3))
    # faces: F=-Y, B=+Y, L=-X, R=+X
    for fc in faces:
        if fc in ('F', 'B'):
            y = -d / 2 - 0.02 if fc == 'F' else d / 2 + 0.02
            for r in range(rows):
                for c in range(cols):
                    x0 = -w / 2 + margin + (w - 2 * margin) * (c + 0.2) / cols
                    x1 = -w / 2 + margin + (w - 2 * margin) * (c + 0.8) / cols
                    z0 = margin + (h - 2 * margin) * (r + 0.22) / rows
                    z1 = margin + (h - 2 * margin) * (r + 0.78) / rows
                    lit = rng.random() < lit_ratio
                    if fc == 'F':
                        add_quad((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), lit)
                    else:
                        add_quad((x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1), lit)
        else:
            x = -w / 2 - 0.02 if fc == 'L' else w / 2 + 0.02
            for r in range(rows):
                for c in range(cols):
                    y0 = -d / 2 + margin + (d - 2 * margin) * (c + 0.2) / cols
                    y1 = -d / 2 + margin + (d - 2 * margin) * (c + 0.8) / cols
                    z0 = margin + (h - 2 * margin) * (r + 0.22) / rows
                    z1 = margin + (h - 2 * margin) * (r + 0.78) / rows
                    lit = rng.random() < lit_ratio
                    if fc == 'L':
                        add_quad((x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1), lit)
                    else:
                        add_quad((x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1), lit)
    mesh = bpy.data.meshes.new(name)
    all_faces = faces_lit + faces_dark
    mesh.from_pydata(verts, [], all_faces)
    mesh.materials.append(lit_mat); mesh.materials.append(dark_mat)
    mesh.update()
    # assign material indices
    for i, p in enumerate(mesh.polygons):
        p.material_index = 0 if i < len(faces_lit) else 1
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc; obj.rotation_euler = (0, 0, rot_z); obj.parent = parent
    L.link(obj)
    return obj

def city_building(name, loc, w, d, h, facade_mat, lit_mat, dark_mat, cols=None, rows=None, lit_ratio=0.5,
                  seed=0, roof_detail=True, rot_z=0.0, bevel=0.15, crown=None, parent=None):
    root = empty(name, loc, parent=parent); root.rotation_euler = (0, 0, rot_z)
    cube(name + "_body", (0, 0, h / 2), (w, d, h), facade_mat, bevel=bevel, segments=2, parent=root)
    cols = cols or max(2, int(w / 2.2)); rows = rows or max(2, int(h / 2.6))
    window_grid(name + "_win", (0, 0, 0), w, d, h, cols, rows, lit_mat, dark_mat, lit_ratio, seed, parent=root)
    if roof_detail:
        cube(name + "_roofbox", (w * 0.1, 0, h + 0.6), (w * 0.3, d * 0.3, 1.2), facade_mat, bevel=0.1, parent=root)
        if crown:
            cube(name + "_crown", (0, 0, h + 1.5), (w * 0.9, d * 0.9, 0.5), crown, bevel=0.1, parent=root)
    return root

def tv_tower_339(name, loc, scale=1.0, parent=None, rot_z=0.0):
    """Stylized Sichuan TV Tower (339) - recognizable silhouette, not survey-accurate."""
    root = empty(name, loc, parent=parent); root.scale = (scale,) * 3; root.rotation_euler = (0, 0, rot_z)
    body = mat("tower339_body", '#c9d4dc', rough=0.32, metal=0.55, coat=0.3)
    body_dark = mat("tower339_dark", '#536878', rough=0.35, metal=0.6)
    glow = emission_mat("tower339_glow", '#ffd48a', 5.0)
    glow_cool = emission_mat("tower339_glow_cool", '#8fdcff', 4.0)
    # podium
    cyl(name + "_podium", (0, 0, 7), 14, 14, body_dark, vertices=32, radius2=10, parent=root, bevel=0.4)
    # flared base legs
    for k in range(6):
        a = TAU * k / 6
        tube(f"{name}_leg_{k}", [(math.cos(a) * 12, math.sin(a) * 12, 14), (math.cos(a) * 7.5, math.sin(a) * 7.5, 34), (math.cos(a) * 4.2, math.sin(a) * 4.2, 58)], 1.0, body, radii=[1.3, 0.9, 0.55], parent=root)
    # main shaft (slightly tapered, in 3 sections)
    cyl(name + "_shaft1", (0, 0, 70), 4.6, 78, body, vertices=28, radius2=3.9, parent=root)
    cyl(name + "_shaft2", (0, 0, 136), 3.8, 54, body, vertices=28, radius2=3.3, parent=root)
    # pod: observation deck cluster around z=170
    sphere(name + "_pod", (0, 0, 171), 11.5, body, scale=(1.0, 1.0, 0.52), parent=root, segments=36, rings=18)
    cyl(name + "_deck_low", (0, 0, 164.5), 12.2, 2.6, body_dark, vertices=36, parent=root, bevel=0.3)
    cyl(name + "_deck_high", (0, 0, 178.0), 11.0, 2.2, body_dark, vertices=36, parent=root, bevel=0.3)
    torus(name + "_deck_glow_low", (0, 0, 164.2), 12.35, 0.28, glow, major_segments=48, minor_segments=8, parent=root)
    torus(name + "_deck_glow_high", (0, 0, 178.2), 11.1, 0.25, glow, major_segments=48, minor_segments=8, parent=root)
    torus(name + "_pod_band", (0, 0, 171.0), 11.52, 0.22, glow_cool, major_segments=48, minor_segments=8, parent=root)
    # small window band
    cyl(name + "_pod_windows", (0, 0, 170.0), 11.58, 1.2, glow_cool, vertices=36, parent=root)
    # upper neck + antenna
    cyl(name + "_neck", (0, 0, 188), 3.0, 18, body, vertices=24, radius2=2.2, parent=root)
    cyl(name + "_mast1", (0, 0, 222), 1.6, 52, body, vertices=18, radius2=0.9, parent=root)
    cyl(name + "_mast2", (0, 0, 262), 0.55, 38, body_dark, vertices=12, radius2=0.18, parent=root)
    # rings / platforms
    for z, r in ((200, 3.2), (216, 2.6), (238, 1.8)):
        cyl(f"{name}_ring_{z}", (0, 0, z), r, 1.4, body_dark, vertices=24, parent=root, bevel=0.2)
        torus(f"{name}_ringglow_{z}", (0, 0, z + 0.7), r + 0.05, 0.12, glow, major_segments=32, minor_segments=6, parent=root)
    sphere(name + "_beacon", (0, 0, 282), 1.1, emission_mat("beacon_red", '#ff2a1a', 12.0), parent=root)
    # vertical light strips on shaft
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        x, y = math.cos(a) * 4.05, math.sin(a) * 4.05
        tube(f"{name}_strip_{k}", [(x, y, 42), (x * 0.85, y * 0.85, 150)], 0.10, glow, spline='POLY', bevel_res=1, parent=root)
    return root

def twin_towers(name, loc, scale=1.0, parent=None):
    """Tianfu Twin Towers - stylized glowing twin towers with diagonal lattice and crowns."""
    root = empty(name, loc, parent=parent); root.scale = (scale,) * 3
    body = mat("twin_body", '#162a3e', rough=0.18, metal=0.7, coat=0.4)
    glow_a = emission_mat("twin_glow_cyan", '#58d8ff', 7.0)
    glow_b = emission_mat("twin_glow_amber", '#ffb85a', 6.0)
    glow_w = emission_mat("twin_glow_white", '#e8f6ff', 8.0)
    for ti, (ox, oy) in enumerate(((-8.5, 0), (8.5, 0))):
        h = 68 if ti == 0 else 64
        # main tower body: octagonal-ish tapered prism (two stacked cones)
        cyl(f"{name}_t{ti}_low", (ox, oy, h * 0.32), 5.0, h * 0.64, body, vertices=8, radius2=4.0, parent=root, smooth_shade=False)
        cyl(f"{name}_t{ti}_high", (ox, oy, h * 0.82), 4.0, h * 0.36, body, vertices=8, radius2=3.2, parent=root, smooth_shade=False)
        # crown
        cone(f"{name}_t{ti}_crown", (ox, oy, h + 4), 3.3, 8, body, vertices=8, parent=root)
        cyl(f"{name}_t{ti}_spire", (ox, oy, h + 13), 0.35, 12, glow_w, vertices=8, parent=root)
        # glowing lattice lines on 4 visible faces (front -Y, sides)
        for face_ang, off in ((-math.pi / 2, 0.0), (0, 0.0), (math.pi, 0.0), (math.pi / 2, 0.0)):
            ca, sa = math.cos(face_ang), math.sin(face_ang)
            # face normal direction; tangent direction
            tx, ty = -sa, ca
            for sgn in (-1, 1):
                for lvl in range(6):
                    z0 = 4 + lvl * (h - 8) / 6
                    z1 = z0 + (h - 8) / 6
                    r0 = 4.9 - (4.9 - 3.2) * (z0 / h)
                    r1 = 4.9 - (4.9 - 3.2) * (z1 / h)
                    # tangent offset from -r to +r, crossing diagonals
                    t0 = sgn * r0 * 0.82
                    t1 = -sgn * r1 * 0.82
                    p0 = (ox + ca * r0 * 0.92 + tx * t0, oy + sa * r0 * 0.92 + ty * t0, z0)
                    p1 = (ox + ca * r1 * 0.92 + tx * t1, oy + sa * r1 * 0.92 + ty * t1, z1)
                    tube(f"{name}_t{ti}_lat_{face_ang:.1f}_{sgn}_{lvl}", [p0, p1], 0.11,
                         glow_a if (lvl + ti) % 2 == 0 else glow_b, spline='POLY', bevel_res=1, parent=root)
        # horizontal glowing rings
        for z, r in ((h * 0.34, 4.35), (h * 0.64, 3.9), (h * 0.86, 3.45), (h, 3.25)):
            torus(f"{name}_t{ti}_ring_{z:.0f}", (ox, oy, z), r, 0.14, glow_w, major_segments=24, minor_segments=6, parent=root)
        # vertical corner strips
        for k in range(8):
            a = TAU * k / 8 + math.pi / 8
            r = 4.35
            tube(f"{name}_t{ti}_edge_{k}", [(ox + math.cos(a) * r, oy + math.sin(a) * r, 6), (ox + math.cos(a) * r * 0.72, oy + math.sin(a) * r * 0.72, h)], 0.075, glow_a if k % 2 == 0 else glow_b, spline='POLY', bevel_res=1, parent=root)
    # skybridge between towers
    cube(name + "_skybridge", (0, 0, 34), (13, 2.4, 2.2), body, bevel=0.3, parent=root)
    cube(name + "_skybridge_glow", (0, -1.3, 34), (11.5, 0.15, 0.5), glow_w, bevel=0.05, parent=root)
    return root

# ----------------------------------------------------------------------------- panda
def _panda_face(root, cx, cy, cz, r, mw, mb, name="panda", tilt=0.0):
    """Head sphere at (cx,cy,cz) radius r, facing -Y."""
    head = sphere(name + "_head", (cx, cy, cz), r, mw, scale=(1.08, 0.96, 0.96), parent=root, segments=32, rings=20)
    # ears
    for s in (-1, 1):
        sphere(f"{name}_ear_{s}", (cx + s * r * 0.72, cy + 0.06 * r, cz + r * 0.78), r * 0.34, mb, scale=(1.0, 0.72, 1.0), parent=root)
        sphere(f"{name}_ear_in_{s}", (cx + s * r * 0.72, cy - 0.12 * r, cz + r * 0.76), r * 0.18, mat("panda_ear_in", '#2a2624', rough=0.7), scale=(1.0, 0.55, 1.0), parent=root)
    # eye patches (angled ovals)
    for s in (-1, 1):
        sphere(f"{name}_patch_{s}", (cx + s * r * 0.38, cy - r * 0.84, cz + r * 0.18), r * 0.24, mb,
               scale=(0.72, 0.30, 1.05), rot=(0, s * 0.45, 0), parent=root)
        # eye
        sphere(f"{name}_eye_{s}", (cx + s * r * 0.36, cy - r * 0.955, cz + r * 0.23), r * 0.075, mat("panda_eye_white", '#f2f0e8', rough=0.2), parent=root, segments=16, rings=10)
        sphere(f"{name}_pupil_{s}", (cx + s * r * 0.35, cy - r * 1.015, cz + r * 0.24), r * 0.042, mb, parent=root, segments=12, rings=8)
        # tiny eye glint
        sphere(f"{name}_glint_{s}", (cx + s * r * 0.335, cy - r * 1.045, cz + r * 0.265), r * 0.014, emission_mat("panda_glint", '#ffffff', 2.5), parent=root, segments=8, rings=6)
    # muzzle
    sphere(name + "_muzzle", (cx, cy - r * 0.78, cz - r * 0.26), r * 0.46, mw, scale=(1.05, 0.72, 0.72), parent=root)
    # nose
    sphere(name + "_nose", (cx, cy - r * 1.12, cz - r * 0.14), r * 0.13, mb, scale=(1.25, 0.7, 0.82), parent=root)
    # mouth
    tube(name + "_mouth", [(cx, cy - r * 1.1, cz - r * 0.22), (cx, cy - r * 1.06, cz - r * 0.34), (cx - r * 0.14, cy - r * 1.0, cz - r * 0.36)], 0.022 * r / 0.6, mb, spline='BEZIER', bevel_res=2, parent=root)
    tube(name + "_mouth2", [(cx, cy - r * 1.06, cz - r * 0.34), (cx + r * 0.14, cy - r * 1.0, cz - r * 0.36)], 0.022 * r / 0.6, mb, spline='BEZIER', bevel_res=2, parent=root)
    return head

def panda_adult(name, loc, scale=1.0, rot_z=0.0, parent=None, seed=0, with_bamboo=True):
    root = empty(name, loc, parent=parent)
    root.scale = (scale, scale, scale); root.rotation_euler = (0, 0, rot_z)
    mw = mat("panda_white", '#f1eee4', rough=0.72, noise_bump=0.12, noise_scale=35.0, sss=0.06, sss_radius=(0.4, 0.35, 0.3))
    mb = mat("panda_black", '#1b1a1c', rough=0.62, noise_bump=0.1, noise_scale=30.0)
    mp = mat("panda_pad", '#b98d84', rough=0.6)
    parts = {}
    # body
    parts['body'] = sphere(name + "_body", (0, 0.05, 0.88), 0.84, mw, scale=(1.02, 0.88, 1.08), parent=root, segments=32, rings=20)
    # black shoulder saddle
    sphere(name + "_saddle", (0, 0.14, 1.34), 0.72, mb, scale=(1.18, 0.78, 0.42), parent=root, segments=28, rings=16)
    # hind legs / feet forward
    for s in (-1, 1):
        sphere(f"{name}_thigh_{s}", (s * 0.5, -0.22, 0.46), 0.38, mb, scale=(0.9, 1.0, 1.1), parent=root)
        sphere(f"{name}_foot_{s}", (s * 0.52, -0.78, 0.36), 0.32, mb, scale=(0.95, 1.25, 0.7), parent=root)
        # paw pad + toe beans
        sphere(f"{name}_pad_{s}", (s * 0.52, -1.08, 0.40), 0.13, mp, scale=(1.2, 0.35, 1.05), parent=root, segments=16, rings=10)
        for j in (-1, 0, 1):
            sphere(f"{name}_toe_{s}_{j}", (s * 0.52 + j * 0.13, -1.05, 0.56), 0.055, mp, scale=(1, 0.5, 1), parent=root, segments=12, rings=8)
    # arms holding bamboo
    for s in (-1, 1):
        arm = sphere(f"{name}_arm_{s}", (s * 0.63, -0.28, 1.18), 0.3, mb, scale=(0.8, 1.0, 1.9), rot=(0.85, s * 0.15, s * -0.25), parent=root)
        sphere(f"{name}_paw_{s}", (s * 0.44, -0.78, 0.99), 0.22, mb, scale=(1.0, 0.85, 0.9), parent=root)
        parts[f'arm_{s}'] = arm
    # head, slightly tilted toward bamboo
    head = _panda_face(root, 0.14, -0.38, 1.86, 0.58, mw, mb, name=name)
    parts['head'] = head
    if with_bamboo:
        stalk_m = mat("panda_bamboo", '#7fae3f', rough=0.4, coat=0.2)
        leaf_m = mat("panda_bamboo_leaf", '#4e9a43', rough=0.5, sss=0.15)
        pts = [(-0.28, -0.95, 0.65), (-0.05, -1.08, 1.2), (0.22, -1.12, 1.72), (0.42, -1.08, 2.12)]
        tube(name + "_bamboo", pts, 0.052, stalk_m, bevel_res=3, parent=root, radii=[1.1, 1.0, 0.95, 0.8])
        for k, (p, rz) in enumerate(((pts[1], 0.2), (pts[2], 1.1), (pts[3], 2.3), (pts[3], 3.6))):
            leaf_cluster(f"{name}_bleaf_{k}", p, n=7, length=0.38, width=0.085, mat_leaf=leaf_m, seed=seed * 19 + k, droop=0.5, parent=root, rot=(0.1, 0.2, rz))
    return root, parts

def panda_cub(name, loc, scale=1.0, rot_z=0.0, parent=None):
    root = empty(name, loc, parent=parent)
    root.scale = (scale, scale, scale); root.rotation_euler = (0, 0, rot_z)
    mw = mat("panda_white", '#f1eee4', rough=0.72, noise_bump=0.12, noise_scale=35.0, sss=0.06)
    mb = mat("panda_black", '#1b1a1c', rough=0.62, noise_bump=0.1, noise_scale=30.0)
    mp = mat("panda_pad", '#b98d84', rough=0.6)
    # lying on its back, limbs up, about to roll
    sphere(name + "_body", (0, 0, 0.42), 0.42, mw, scale=(1.05, 0.95, 0.95), parent=root, segments=28, rings=18)
    sphere(name + "_belly", (0, -0.12, 0.4), 0.35, mw, scale=(0.9, 0.7, 0.85), parent=root)
    # limbs splayed
    for s in (-1, 1):
        sphere(f"{name}_arm_{s}", (s * 0.36, -0.15, 0.62), 0.15, mb, scale=(0.8, 1.0, 1.5), rot=(0.5, s * 0.7, 0), parent=root)
        sphere(f"{name}_paw_{s}", (s * 0.47, -0.25, 0.83), 0.13, mb, scale=(1.0, 0.9, 0.9), parent=root)
        sphere(f"{name}_pad_{s}", (s * 0.47, -0.36, 0.86), 0.065, mp, scale=(1.0, 0.35, 1.0), parent=root, segments=12, rings=8)
        sphere(f"{name}_leg_{s}", (s * 0.27, -0.36, 0.28), 0.16, mb, scale=(0.9, 1.1, 1.2), rot=(0.4, s * 0.3, 0), parent=root)
        sphere(f"{name}_foot_{s}", (s * 0.31, -0.56, 0.42), 0.14, mb, scale=(1.0, 1.0, 0.9), parent=root)
        sphere(f"{name}_fpad_{s}", (s * 0.31, -0.68, 0.45), 0.07, mp, scale=(1.0, 0.35, 1.0), parent=root, segments=12, rings=8)
    head = _panda_face(root, 0.0, -0.34, 0.88, 0.36, mw, mb, name=name)
    return root

# ----------------------------------------------------------------------------- gaiwan / tea / dishes
def gaiwan(name, loc, scale=1.0, parent=None, lid_tilt=0.0, tea=True):
    root = empty(name, loc, parent=parent); root.scale = (scale,) * 3
    porcelain = mat("porcelain_white", '#e9eef0', rough=0.16, coat=0.6, coat_rough=0.05, noise_bump=0.04, noise_scale=12)
    blue = mat("porcelain_blue", '#24518c', rough=0.2, coat=0.5, emission='#2f66b0', emit_strength=0.15)
    tea_m = mat("tea_liquid", '#b56b18', rough=0.06, coat=0.5, sss=0.3, sss_radius=(0.5, 0.3, 0.1))
    # saucer
    lathe(name + "_saucer", (0, 0, 0), [(0.05, 0.0), (0.75, 0.0), (0.82, 0.035), (0.82, 0.07), (0.72, 0.09), (0.2, 0.08)], porcelain, segments=36, parent=root)
    torus(name + "_saucer_band", (0, 0, 0.088), 0.66, 0.028, blue, major_segments=36, minor_segments=6, parent=root)
    # bowl
    bowl = lathe(name + "_bowl", (0, 0, 0.09), [
        (0.30, 0.0), (0.50, 0.03), (0.64, 0.17), (0.68, 0.36), (0.69, 0.40),
        (0.65, 0.40), (0.62, 0.20), (0.46, 0.08), (0.28, 0.06)], porcelain, segments=36, parent=root)
    torus(name + "_bowl_band", (0, 0, 0.40), 0.685, 0.032, blue, major_segments=36, minor_segments=6, parent=root)
    torus(name + "_bowl_band2", (0, 0, 0.30), 0.66, 0.02, blue, major_segments=36, minor_segments=6, parent=root)
    # tea surface
    if tea:
        cyl(name + "_tea", (0, 0, 0.42), 0.615, 0.02, tea_m, vertices=36, parent=root)
    # lid
    lid_root = empty(name + "_lid_root", (0, 0, 0.43), parent=root)
    lid_root.rotation_euler = (math.radians(lid_tilt), 0, 0)
    lathe(name + "_lid", (0, 0, 0), [(0.70, 0.0), (0.66, 0.035), (0.52, 0.09), (0.32, 0.125), (0.12, 0.14)], porcelain, segments=36, parent=lid_root)
    torus(name + "_lid_band", (0, 0, 0.02), 0.665, 0.026, blue, major_segments=36, minor_segments=6, parent=lid_root)
    # knob
    cyl(name + "_knob_base", (0, 0, 0.15), 0.14, 0.06, porcelain, vertices=24, parent=lid_root, bevel=0.02)
    sphere(name + "_knob", (0, 0, 0.20), 0.10, porcelain, scale=(1.2, 1.2, 0.8), parent=lid_root)
    # tiny blue motifs on bowl (simple diamond band marks)
    for k in range(12):
        a = TAU * k / 12
        cube(f"{name}_motif_{k}", (math.cos(a) * 0.668, math.sin(a) * 0.668, 0.35), (0.06, 0.02, 0.075), blue, rot=(0, 0, a + math.pi / 2), parent=root)
    return root, lid_root

def long_spout_kettle(name, loc, scale=1.0, parent=None, rot_z=0.0):
    root = empty(name, loc, parent=parent); root.scale = (scale,) * 3; root.rotation_euler = (0, 0, rot_z)
    copper = mat("copper_kettle", '#b56a2c', rough=0.22, metal=0.95, noise_bump=0.08, noise_scale=20)
    dark = mat("kettle_dark", '#3a2a20', rough=0.5, metal=0.3)
    # body
    lathe(name + "_body", (0, 0, 0), [(0.24, 0.0), (0.42, 0.04), (0.5, 0.25), (0.46, 0.52), (0.32, 0.68), (0.2, 0.72)], copper, segments=32, parent=root)
    cyl(name + "_lid", (0, 0, 0.73), 0.24, 0.06, copper, vertices=24, parent=root, bevel=0.02)
    sphere(name + "_knob", (0, 0, 0.82), 0.07, dark, parent=root)
    # handle arch
    tube(name + "_handle", [(-0.36, 0, 0.45), (-0.62, 0, 0.72), (-0.45, 0, 0.98), (-0.12, 0, 0.82)], 0.045, dark, bevel_res=3, parent=root)
    # long spout curving up and forward (-Y)
    tube(name + "_spout", [(0.25, 0.0, 0.38), (0.75, -0.05, 0.5), (1.15, -0.25, 0.85), (1.25, -0.65, 1.05), (1.15, -0.95, 0.98)], 0.05, copper,
         radii=[1.5, 1.2, 0.9, 0.65, 0.5], bevel_res=4, parent=root)
    return root

def chopsticks(name, loc, rot=(0, 0, 0), length=1.1, material=None, parent=None, gap=0.045):
    root = empty(name, loc, parent=parent); root.rotation_euler = rot
    m = material or mat("chopstick_wood", '#5a2f1a', rough=0.35, coat=0.2)
    for s in (-1, 1):
        cyl(f"{name}_{s}", (s * gap, 0, 0), 0.018, length, m, vertices=10, radius2=0.008, rot=(0, math.pi / 2, 0), parent=root)
    return root

def steamer(name, loc, tiers=3, radius=0.62, parent=None):
    root = empty(name, loc, parent=parent)
    bamboo = mat("steamer_bamboo", '#c79a58', rough=0.6, noise_bump=0.2, noise_scale=14)
    bamboo_d = mat("steamer_bamboo_dark", '#9b6f38', rough=0.65, noise_bump=0.2, noise_scale=14)
    for i in range(tiers):
        z = i * 0.26
        lathe(f"{name}_tier_{i}", (0, 0, z), [(radius * 0.92, 0.0), (radius, 0.04), (radius, 0.21), (radius * 0.92, 0.25), (radius * 0.88, 0.21), (radius * 0.88, 0.04)], bamboo, segments=28, parent=root)
        torus(f"{name}_rim_{i}", (0, 0, z + 0.22), radius * 0.98, 0.035, bamboo_d, major_segments=28, minor_segments=6, parent=root)
        torus(f"{name}_rim2_{i}", (0, 0, z + 0.04), radius * 0.98, 0.028, bamboo_d, major_segments=28, minor_segments=6, parent=root)
    # lid
    zt = tiers * 0.26
    lathe(name + "_lid", (0, 0, zt), [(radius * 1.02, 0.0), (radius * 0.98, 0.05), (radius * 0.72, 0.14), (radius * 0.3, 0.20), (0.05, 0.21)], bamboo_d, segments=28, parent=root)
    sphere(name + "_lid_knob", (0, 0, zt + 0.24), 0.09, bamboo_d, parent=root)
    return root

def noodle_bowl(name, loc, scale=1.0, parent=None, with_chopsticks=True):
    root = empty(name, loc, parent=parent); root.scale = (scale,) * 3
    bowl_m = mat("bowl_ceramic", '#173a52', rough=0.16, coat=0.55)
    bowl_rim = mat("bowl_rim_gold", '#d6a24a', rough=0.28, metal=0.85)
    broth = mat("dandan_broth", '#7d1307', rough=0.11, coat=0.6, sss=0.16, sss_radius=(0.5, 0.15, 0.05), noise_bump=0.42, noise_scale=18.0)
    oil_ring = mat("chili_oil_dark", '#560b04', rough=0.07, coat=0.7, sss=0.1)
    noodle = mat("noodle", '#d9a23f', rough=0.4, sss=0.12, noise_bump=0.15, noise_scale=30.0)
    meat = mat("minced_meat", '#3f1c10', rough=0.42, noise_bump=0.55, noise_scale=40)
    green = mat("scallion", '#3d9a3c', rough=0.45, sss=0.12)
    peanut = mat("peanut", '#d8a35a', rough=0.5)
    # bowl
    lathe(name + "_bowl", (0, 0, 0), [(0.24, 0.0), (0.42, 0.05), (0.56, 0.2), (0.6, 0.34), (0.57, 0.34), (0.52, 0.22), (0.38, 0.09), (0.22, 0.06)], bowl_m, segments=40, parent=root)
    torus(name + "_rim", (0, 0, 0.345), 0.588, 0.022, bowl_rim, major_segments=40, minor_segments=8, parent=root)
    # red broth + glossy oil rings
    cyl(name + "_broth", (0, 0, 0.295), 0.535, 0.03, broth, vertices=40, parent=root)
    torus(name + "_oilring1", (0.02, 0.0, 0.313), 0.39, 0.012, oil_ring, major_segments=40, minor_segments=6, parent=root)
    torus(name + "_oilring2", (-0.03, 0.02, 0.314), 0.27, 0.009, oil_ring, major_segments=32, minor_segments=6, parent=root)
    # noodles: swirl curves
    for k in range(8):
        a0 = k * 0.82
        pts = []
        for j in range(9):
            t = j / 8
            a = a0 + t * 2.9
            r = 0.04 + 0.38 * t * (0.8 + 0.14 * math.sin(k * 1.7))
            pts.append((math.cos(a) * r, math.sin(a) * r, 0.318 + 0.022 * math.sin(t * 8 + k)))
        tube(f"{name}_noodle_{k}", pts, 0.021, noodle, bevel_res=2, parent=root)
    # toppings
    rng = random.Random(7)
    for k in range(42):
        a = rng.uniform(0, TAU); r = rng.uniform(0.04, 0.39)
        p = (math.cos(a) * r, math.sin(a) * r, 0.335 + rng.uniform(0.0, 0.012))
        if k < 18:
            sphere(f"{name}_meat_{k}", p, rng.uniform(0.032, 0.058), meat, scale=(1.35, 1.0, 0.62), rot=(0, 0, rng.uniform(0, 3)), parent=root, segments=10, rings=6)
        elif k < 31:
            cyl(f"{name}_scallion_{k}", p, 0.027, 0.018, green, vertices=10, parent=root)
        else:
            sphere(f"{name}_peanut_{k}", p, 0.032, peanut, scale=(1.25, 0.9, 0.8), parent=root, segments=10, rings=6)
    # lifted noodles + chopsticks gripping them (fits end close-up frame)
    if with_chopsticks:
        grip = (0.10, -0.055, 0.60)
        for k in range(7):
            off = (k - 3) * 0.028
            end_x = -0.10 + off * 2.2 + 0.05 * math.sin(k * 2.1)
            end_y = 0.02 + 0.05 * math.cos(k * 1.7)
            pts = [
                (grip[0] + off * 0.25, grip[1] + (k % 2) * 0.012, grip[2] - abs(off) * 0.15),
                (0.07 + off * 0.75, -0.10 + 0.02 * math.sin(k), 0.52),
                (0.02 + off * 1.15, -0.06 + 0.03 * math.cos(k * 1.3), 0.43),
                (end_x * 0.65, end_y * 0.8, 0.36),
                (end_x, end_y, 0.315),
            ]
            tube(f"{name}_liftnoodle_{k}", pts, 0.0175, noodle, bevel_res=2, radii=[0.75, 0.95, 1.0, 0.9, 0.65], parent=root)
        # dark wood chopsticks entering from frame right
        wood = mat("chopstick_wood", '#4a2416', rough=0.32, coat=0.25)
        for s, (dz, dy) in enumerate(((0.014, -0.018), (-0.008, 0.02))):
            p0 = (grip[0] - 0.05, grip[1] + dy, grip[2] + dz)
            p1 = (1.22, grip[1] + 0.12 + dy, grip[2] + 0.36 + dz)
            tube(f"{name}_chopstick_{s}", [p0, p1], 0.016, wood, spline='POLY', bevel_res=3, radii=[1.1, 0.85], parent=root)
    return root

def dish_plate(name, loc, radius, height, bowl_mat, parent=None, kind='plate'):
    if kind == 'plate':
        lathe(name, (0, 0, 0), [(radius * 0.45, 0.0), (radius * 0.92, 0.0), (radius, 0.05), (radius * 0.94, 0.075), (radius * 0.42, 0.035)], bowl_mat, segments=36, parent=parent)
    else:
        lathe(name, (0, 0, 0), [(radius * 0.36, 0.0), (radius * 0.62, height * 0.12), (radius * 0.9, height * 0.55), (radius, height), (radius - 0.03, height), (radius * 0.86, height * 0.55), (radius * 0.58, height * 0.18), (radius * 0.30, 0.05)], bowl_mat, segments=36, parent=parent)
    return None

# ----------------------------------------------------------------------------- figures (stylized silhouettes, no realistic faces)
def stylized_person(name, loc, height=1.68, body_mat=None, head_mat=None, pose='stand', rot_z=0.0,
                    arm_raise=0.0, parent=None, cap=True, accent_mat=None, skirt=False):
    """Low-poly stylized figure. pose: 'stand' | 'sit' | 'cheer'. arm_raise: 0..1."""
    root = empty(name, loc, parent=parent)
    s = height / 1.68
    root.scale = (s, s, s); root.rotation_euler = (0, 0, rot_z)
    bm = body_mat or mat("fig_coat_dark", '#2d3a4a', rough=0.75)
    hm = head_mat or mat("fig_skin", '#d6a27e', rough=0.7)
    am = accent_mat or mat("fig_accent", '#b53a2a', rough=0.7)
    hair = mat("fig_hair", '#1a1716', rough=0.8)
    shoe = mat("fig_shoe", '#1b1b1e', rough=0.7)
    if pose == 'sit':
        # seated on chair around z=0.5
        sphere(name + "_hips", (0, 0, 0.55), 0.22, bm, scale=(1.05, 0.85, 0.7), parent=root)
        torso = cyl(name + "_torso", (0, 0, 0.9), 0.21, 0.58, bm, vertices=16, radius2=0.25, parent=root, bevel=0.05)
        for sd in (-1, 1):
            # thighs forward (-Y), shins down
            cyl(f"{name}_thigh_{sd}", (sd * 0.13, -0.24, 0.53), 0.095, 0.46, bm, vertices=12, rot=(math.pi / 2, 0, 0), parent=root)
            cyl(f"{name}_shin_{sd}", (sd * 0.13, -0.45, 0.28), 0.08, 0.48, bm, vertices=12, parent=root)
            cube(f"{name}_shoe_{sd}", (sd * 0.13, -0.52, 0.045), (0.15, 0.28, 0.09), shoe, bevel=0.03, parent=root)
        head_z = 1.36
        # arms forward resting on table or raised
        for sd in (-1, 1):
            if arm_raise > 0:
                elbow = (sd * 0.34, -0.12, 1.08 + 0.25 * arm_raise)
                hand = (sd * 0.2, -0.42, 1.05 + 0.52 * arm_raise)
                tube(f"{name}_arm_{sd}", [(sd * 0.23, 0, 1.12), elbow, hand], 0.075, bm, radii=[1.1, 0.95, 0.8], parent=root)
                sphere(f"{name}_hand_{sd}", hand, 0.07, hm, parent=root, segments=12, rings=8)
            else:
                elbow = (sd * 0.3, -0.18, 0.92)
                hand = (sd * 0.18, -0.44, 0.82)
                tube(f"{name}_arm_{sd}", [(sd * 0.23, 0, 1.1), elbow, hand], 0.075, bm, radii=[1.1, 0.95, 0.8], parent=root)
                sphere(f"{name}_hand_{sd}", hand, 0.07, hm, parent=root, segments=12, rings=8)
    else:
        for sd in (-1, 1):
            cyl(f"{name}_leg_{sd}", (sd * 0.11, 0, 0.42), 0.095, 0.84, bm, vertices=12, parent=root)
            cube(f"{name}_shoe_{sd}", (sd * 0.11, -0.06, 0.045), (0.15, 0.28, 0.09), shoe, bevel=0.03, parent=root)
        if skirt:
            cone(name + "_skirt", (0, 0, 0.72), 0.34, 0.75, am, vertices=20, parent=root)
        sphere(name + "_hips", (0, 0, 0.88), 0.22, bm, scale=(1.0, 0.82, 0.7), parent=root)
        torso = cyl(name + "_torso", (0, 0, 1.12), 0.21, 0.58, bm, vertices=16, radius2=0.25, parent=root, bevel=0.05)
        for sd in (-1, 1):
            if arm_raise > 0:
                elbow = (sd * 0.36, -0.08, 1.22 + 0.15 * arm_raise)
                hand = (sd * 0.22, -0.3, 1.22 + 0.55 * arm_raise)
                tube(f"{name}_arm_{sd}", [(sd * 0.24, 0, 1.32), elbow, hand], 0.075, bm, radii=[1.1, 0.95, 0.8], parent=root)
                sphere(f"{name}_hand_{sd}", hand, 0.07, hm, parent=root, segments=12, rings=8)
            else:
                tube(f"{name}_arm_{sd}", [(sd * 0.24, 0, 1.32), (sd * 0.3, -0.02, 1.03), (sd * 0.29, -0.08, 0.82)], 0.075, bm, radii=[1.1, 0.95, 0.8], parent=root)
                sphere(f"{name}_hand_{sd}", (sd * 0.29, -0.09, 0.77), 0.07, hm, parent=root, segments=12, rings=8)
        head_z = 1.6
    sphere(name + "_head", (0, -0.02, head_z), 0.145, hm, scale=(0.95, 1.0, 1.08), parent=root, segments=20, rings=14)
    # hair / cap silhouette (no detailed face)
    sphere(name + "_hair", (0, 0.03, head_z + 0.045), 0.15, hair, scale=(1.02, 0.98, 0.82), parent=root, segments=20, rings=12)
    if cap:
        cyl(name + "_cap", (0, 0.01, head_z + 0.13), 0.15, 0.09, am, vertices=20, parent=root, bevel=0.03)
        cube(name + "_brim", (0, -0.16, head_z + 0.11), (0.24, 0.18, 0.03), am, bevel=0.02, parent=root)
    return root

# ----------------------------------------------------------------------------- vehicles / props
def car(name, loc, color='#1b2a38', rot_z=0.0, scale=1.0, parent=None, lights=True):
    root = empty(name, loc, parent=parent); root.scale = (scale,) * 3; root.rotation_euler = (0, 0, rot_z)
    body_m = mat("car_" + color, color, rough=0.18, metal=0.6, coat=0.6)
    glass_m = mat("car_glass", '#0d1a24', rough=0.06, metal=0.4)
    wheel_m = mat("car_wheel", '#111111', rough=0.8)
    head_m = emission_mat("car_headlight", '#fff1cf', 12.0)
    tail_m = emission_mat("car_taillight", '#ff2a1a', 10.0)
    cube(name + "_body", (0, 0, 0.55), (1.75, 4.1, 0.62), body_m, bevel=0.22, segments=3, parent=root)
    cube(name + "_cabin", (0, 0.15, 1.02), (1.5, 2.1, 0.62), glass_m, bevel=0.22, segments=3, parent=root)
    for sx in (-0.86, 0.86):
        for sy in (-1.3, 1.3):
            cyl(f"{name}_wheel_{sx}_{sy}", (sx, sy, 0.36), 0.34, 0.2, wheel_m, vertices=16, rot=(0, math.pi / 2, 0), parent=root)
    if lights:
        for sx in (-0.55, 0.55):
            cube(f"{name}_hl_{sx}", (sx, -2.07, 0.62), (0.32, 0.06, 0.14), head_m, parent=root)
            cube(f"{name}_tl_{sx}", (sx, 2.07, 0.62), (0.34, 0.06, 0.12), tail_m, parent=root)
    return root

def cafe_table(name, loc, mat_wood, mat_metal, parent=None, umbrella=False):
    root = empty(name, loc, parent=parent)
    cyl(name + "_top", (0, 0, 0.74), 0.55, 0.05, mat_wood, vertices=24, parent=root, bevel=0.015)
    cyl(name + "_leg", (0, 0, 0.37), 0.045, 0.74, mat_metal, vertices=12, parent=root)
    cyl(name + "_base", (0, 0, 0.025), 0.3, 0.05, mat_metal, vertices=20, parent=root)
    for k in range(2):
        a = k * math.pi + 0.4
        cx, cy = math.cos(a) * 0.85, math.sin(a) * 0.85
        croot = empty(f"{name}_chair{k}", (cx, cy, 0), parent=root); croot.rotation_euler = (0, 0, a + math.pi / 2)
        cube(f"{name}_seat{k}", (0, 0, 0.44), (0.42, 0.42, 0.04), mat_wood, bevel=0.03, parent=croot)
        cube(f"{name}_back{k}", (0, 0.2, 0.68), (0.42, 0.04, 0.46), mat_wood, bevel=0.03, parent=croot)
        for sx in (-0.17, 0.17):
            for sy in (-0.17, 0.17):
                cyl(f"{name}_leg{k}_{sx}_{sy}", (sx, sy, 0.22), 0.018, 0.44, mat_metal, vertices=8, parent=croot)
    if umbrella:
        cyl(name + "_pole", (0, 0, 1.3), 0.03, 2.6, mat_metal, vertices=10, parent=root)
        cone(name + "_canopy", (0, 0, 2.55), 1.45, 0.5, mat("umbrella_cream", '#e8d8b8', rough=0.7), vertices=12, parent=root)
    return root

def brick_mat(name, c1='#6f7b80', c2='#5a666b', mortar='#3a4448', orient='xz', scale=1.0, rough=0.78, bump=0.35):
    """Procedural gray brick wall material projected on XZ or YZ plane."""
    m = mat(name, c1, rough=rough, unique=True)
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    comb = nt.nodes.new('ShaderNodeCombineXYZ')
    if orient == 'xz':
        nt.links.new(sep.outputs['X'], comb.inputs['X']); nt.links.new(sep.outputs['Z'], comb.inputs['Y'])
    elif orient == 'yz':
        nt.links.new(sep.outputs['Y'], comb.inputs['X']); nt.links.new(sep.outputs['Z'], comb.inputs['Y'])
    else:
        nt.links.new(sep.outputs['X'], comb.inputs['X']); nt.links.new(sep.outputs['Y'], comb.inputs['Y'])
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    nt.links.new(comb.outputs[0], mp.inputs['Vector'])
    brick = nt.nodes.new('ShaderNodeTexBrick')
    brick.offset = 0.5
    for k, v in (('Color1', c1), ('Color2', c2), ('Mortar', mortar)):
        try:
            brick.inputs[k].default_value = L.col(v)
        except Exception:
            pass
    for k, v in (('Scale', 1.0), ('Mortar Size', 0.018), ('Mortar Smooth', 0.1), ('Brick Width', 0.48), ('Row Height', 0.17)):
        if k in brick.inputs:
            try:
                brick.inputs[k].default_value = v
            except Exception:
                pass
    nt.links.new(mp.outputs['Vector'], brick.inputs['Vector'])
    nt.links.new(brick.outputs['Color'], bsdf.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = bump
    bp.inputs['Distance'].default_value = 0.05
    nt.links.new(brick.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    return m
