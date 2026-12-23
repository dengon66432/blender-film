# -*- coding: utf-8 -*-
"""Higher-level procedural assets for 《成都 · 烟火与雪山》."""
import bpy, math, random
from mathutils import Vector, Euler
import cd_lib as L
from cd_lib import cube, sphere, ico, cyl, cone, torus, plane, tube, mesh_obj, empty, mat, emission_mat

TAU = 2 * math.pi

def loft(name, sections, material, segments=24, loc=(0, 0, 0), rot=(0, 0, 0), parent=None,
         smooth_shade=True, cap=True):
    """Loft a smooth solid through elliptical sections [(z, rx, ry, cx, cy), ...]."""
    verts, faces = [], []
    n = len(sections)
    for (z, rx, ry, cx, cy) in sections:
        for i in range(segments):
            a = TAU * i / segments
            verts.append((cx + rx * math.cos(a), cy + ry * math.sin(a), z))
    for s in range(n - 1):
        for i in range(segments):
            ni = (i + 1) % segments
            a = s * segments + i; b = s * segments + ni
            c = (s + 1) * segments + ni; d = (s + 1) * segments + i
            faces.append((a, b, c, d))
    if cap:
        faces.append(tuple(range(segments - 1, -1, -1)))
        faces.append(tuple((n - 1) * segments + i for i in range(segments)))
    return mesh_obj(name, verts, faces, material, loc=loc, rot=rot, smooth_shade=smooth_shade, parent=parent)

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
    """Gable roof with concave slopes, upturned corners, tile ribs, eave trim, corner horns and bells."""
    root = empty(name, loc, parent=parent)
    root.rotation_euler = (0, 0, rot_z)
    nu, nv = 26, 9

    def surf(u, v, side):
        x = (u - 0.5) * width
        y = side * (v * depth * 0.5)
        z = height * (1 - v ** 1.45) + upturn * ((abs(2 * u - 1)) ** 6) * (v ** 2.2)
        return x, y, z

    verts, faces = [], []
    for side in (-1, 1):
        base = len(verts)
        for j in range(nv + 1):
            v = j / nv
            for i in range(nu + 1):
                verts.append(surf(i / nu, v, side))
        for j in range(nv):
            for i in range(nu):
                a = base + j * (nu + 1) + i; b = a + 1; c = a + nu + 2; d = a + nu + 1
                faces.append((a, b, c, d) if side == 1 else (a, d, c, b))
    roof = mesh_obj(name + "_tiles", verts, faces, mat_tile, smooth_shade=True, parent=root)
    sol = roof.modifiers.new("Solidify", 'SOLIDIFY'); sol.thickness = thickness; sol.offset = -1.0
    bev = roof.modifiers.new("Bevel", 'BEVEL'); bev.width = 0.035; bev.segments = 2; bev.limit_method = 'ANGLE'; bev.angle_limit = 0.8
    if ribs > 0:
        for k in range(ribs):
            u = (k + 0.5) / ribs
            for side in (-1, 1):
                pts = []
                for j in range(8):
                    v = 0.02 + 0.98 * j / 7
                    x, y, z = surf(u, v, side)
                    pts.append((x, y, z + 0.055))
                tube(f"{name}_rib_{k}_{side}", pts, 0.055, mat_ridge, spline='POLY', bevel_res=2, parent=root)
        for side in (-1, 1):
            pts = [surf(j / 12, 1.0, side) for j in range(13)]
            pts = [(p[0], p[1], p[2] + 0.02) for p in pts]
            tube(f"{name}_eave_{side}", pts, 0.06, mat_ridge, spline='POLY', bevel_res=2, parent=root)
        for side in (-1, 1):
            for sgn in (-1, 1):
                x0, y0, z0 = surf(0.5 + 0.5 * sgn, 1.0, side)
                pts = [(x0, y0, z0 + 0.02), (x0 + sgn * 0.20, y0 + side * 0.10, z0 + 0.18), (x0 + sgn * 0.36, y0 + side * 0.16, z0 + 0.44)]
                tube(f"{name}_corner_{side}_{sgn}", pts, 0.075, mat_ridge, radii=[1.0, 0.85, 0.35], parent=root)
                sphere(f"{name}_bell_{side}_{sgn}", (x0 + sgn * 0.16, y0 + side * 0.10, z0 - 0.22), 0.075, mat_ridge, parent=root, segments=12, rings=8)
                cyl(f"{name}_bellcap_{side}_{sgn}", (x0 + sgn * 0.16, y0 + side * 0.10, z0 - 0.11), 0.035, 0.14, mat_ridge, vertices=8, parent=root)
    if ridge:
        cyl(name + "_ridge", (0, 0, height + 0.07), 0.115, width * 1.03, mat_ridge, vertices=12, rot=(0, math.pi / 2, 0), parent=root, bevel=0.02)
        for sgn in (-1, 1):
            pts = [(sgn * width * 0.5, 0, height + 0.07), (sgn * (width * 0.5 + 0.26), 0, height + 0.20), (sgn * (width * 0.5 + 0.42), 0, height + 0.55)]
            tube(f"{name}_horn_{sgn}", pts, 0.105, mat_ridge, radii=[1.0, 0.85, 0.35], parent=root)
        sphere(name + "_ridgejewel", (0, 0, height + 0.30), 0.16, mat_ridge, parent=root, segments=16, rings=10)
        cone(name + "_ridgejewel_tip", (0, 0, height + 0.52), 0.085, 0.34, mat_ridge, vertices=12, parent=root)
    return root

def pyramid_roof(name, loc, size, height, mat_tile, mat_ridge, rot_z=0.0, upturn=0.7, ribs=4,
                 thickness=0.10, parent=None, finial=True):
    """Hip/pyramid roof for pavilions and pagodas: upturned corners, hip ridges, tile ribs, eave trim and finial."""
    root = empty(name, loc, parent=parent)
    root.rotation_euler = (0, 0, rot_z)
    nu, nv = 16, 8

    def face_pt(side, u, v):
        ang = side * math.pi / 2
        ca, sa = math.cos(ang), math.sin(ang)
        half = v * size * 0.5
        lx = (u - 0.5) * 2 * half
        ly = half
        z = height * (1 - v ** 1.28) + upturn * ((abs(2 * u - 1)) ** 5) * (v ** 2.3)
        return (lx * ca - ly * sa, lx * sa + ly * ca, z)

    verts, faces = [], []
    for side in range(4):
        base = len(verts)
        for j in range(nv + 1):
            v = j / nv
            for i in range(nu + 1):
                verts.append(face_pt(side, i / nu, v))
        for j in range(nv):
            for i in range(nu):
                a = base + j * (nu + 1) + i; b = a + 1; c = a + nu + 2; d = a + nu + 1
                faces.append((a, b, c, d))
    roof = mesh_obj(name + "_tiles", verts, faces, mat_tile, smooth_shade=True, parent=root)
    sol = roof.modifiers.new("Solidify", 'SOLIDIFY'); sol.thickness = thickness; sol.offset = -1.0
    bev = roof.modifiers.new("Bevel", 'BEVEL'); bev.width = 0.03; bev.segments = 2; bev.limit_method = 'ANGLE'; bev.angle_limit = 0.8
    for side in range(4):
        ang = side * math.pi / 2 + math.pi / 4
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for j in range(8):
            v = 0.03 + 0.97 * j / 7
            r = v * size * 0.5 * math.sqrt(2)
            z = height * (1 - v ** 1.28) + upturn * (v ** 2.3) + 0.055
            pts.append((r * ca, r * sa, z))
        tube(f"{name}_hip_{side}", pts, 0.075, mat_ridge, spline='POLY', bevel_res=2, parent=root)
        r_tip = size * 0.5 * math.sqrt(2)
        z_tip = upturn + 0.055
        tube(f"{name}_hiptip_{side}", [(r_tip * 0.97 * ca, r_tip * 0.97 * sa, z_tip), (r_tip * 1.06 * ca, r_tip * 1.06 * sa, z_tip + 0.16), (r_tip * 1.10 * ca, r_tip * 1.10 * sa, z_tip + 0.40)], 0.07, mat_ridge, radii=[1.0, 0.8, 0.3], parent=root)
        sphere(f"{name}_bell_{side}", (r_tip * 0.95 * ca, r_tip * 0.95 * sa, z_tip - 0.26), 0.07, mat_ridge, parent=root, segments=12, rings=8)
    if ribs > 1:
        for side in range(4):
            for k in range(1, ribs):
                u = k / ribs
                pts = []
                for j in range(6):
                    v = 0.08 + 0.90 * j / 5
                    x, y, z = face_pt(side, u, v)
                    pts.append((x, y, z + 0.045))
                tube(f"{name}_tilerib_{side}_{k}", pts, 0.045, mat_ridge, spline='POLY', bevel_res=1, parent=root)
    for side in range(4):
        pts = [face_pt(side, j / 8, 1.0) for j in range(9)]
        pts = [(p[0], p[1], p[2] + 0.015) for p in pts]
        tube(f"{name}_eave_{side}", pts, 0.055, mat_ridge, spline='POLY', bevel_res=2, parent=root)
    if finial:
        cyl(name + "_finial", (0, 0, height + 0.20), 0.15, 0.42, mat_ridge, vertices=12, parent=root, bevel=0.03)
        sphere(name + "_finial_ball", (0, 0, height + 0.50), 0.21, mat_ridge, parent=root, segments=20, rings=12)
        cyl(name + "_finial_neck", (0, 0, height + 0.72), 0.07, 0.22, mat_ridge, vertices=10, parent=root)
        sphere(name + "_finial_ball2", (0, 0, height + 0.88), 0.11, mat_ridge, parent=root, segments=16, rings=10)
        cone(name + "_finial_tip", (0, 0, height + 1.08), 0.075, 0.34, mat_ridge, vertices=12, parent=root)
    return root

# ----------------------------------------------------------------------------- lantern
def lantern(name, loc, radius=0.28, color='#d62b1f', emit=4.0, light_energy=0.0, tassel=True,
            parent=None, gold_mat=None, body_mat=None, light_color='#ff7a3a'):
    root = empty(name, loc, parent=parent)
    gm = gold_mat or mat("gold_trim", '#e8b64c', rough=0.3, metal=0.9)
    bm = body_mat or mat("lantern_red", color, rough=0.35, emission=color, emit_strength=emit, coat=0.3)
    sphere(name + "_body", (0, 0, 0), radius, bm, scale=(1.0, 1.0, 1.16), parent=root, segments=28, rings=18)
    # gold meridian ribs
    for k in range(8):
        a = TAU * k / 8
        pts = []
        for j in range(7):
            t = -1 + 2 * j / 6
            rr = radius * math.sqrt(max(0.0, 1 - t * t)) * 1.005
            pts.append((math.cos(a) * rr, math.sin(a) * rr, t * radius * 1.16))
        tube(f"{name}_rib_{k}", pts, 0.012, gm, spline='POLY', bevel_res=1, parent=root)
    cyl(name + "_cap_top", (0, 0, radius * 1.14), radius * 0.40, radius * 0.20, gm, vertices=18, parent=root, bevel=0.02)
    cyl(name + "_cap_top2", (0, 0, radius * 1.27), radius * 0.26, radius * 0.10, gm, vertices=16, parent=root, bevel=0.015)
    cyl(name + "_cap_bot", (0, 0, -radius * 1.14), radius * 0.40, radius * 0.20, gm, vertices=18, parent=root, bevel=0.02)
    tube(name + "_string", [(0, 0, radius * 1.32), (0, 0, radius * 2.0)], 0.016, gm, spline='POLY', bevel_res=1, parent=root)
    if tassel:
        cyl(name + "_tassel_cap", (0, 0, -radius * 1.40), 0.045, 0.14, gm, vertices=10, parent=root)
        sphere(name + "_tassel_knot", (0, 0, -radius * 1.52), 0.055, mat("tassel_red", '#b01f1f', rough=0.7), parent=root, segments=12, rings=8)
        for k in range(6):
            a = TAU * k / 6
            tube(f"{name}_tassel_{k}", [(0.03 * math.cos(a), 0.03 * math.sin(a), -radius * 1.56), (0.055 * math.cos(a), 0.055 * math.sin(a), -radius * 2.12)], 0.014, mat("tassel_red", '#b01f1f', rough=0.7), spline='POLY', bevel_res=1, parent=root)
    if light_energy > 0:
        L.point_light(name + "_light", loc, light_energy, light_color, radius=radius * 1.2)
    return root

# ----------------------------------------------------------------------------- bamboo / trees
def leaf_cluster(name, loc, n=7, length=0.5, width=0.10, mat_leaf=None, seed=0, spread=1.1,
                 droop=0.55, parent=None, rot=(0, 0, 0)):
    """Cluster of curved lanceolate leaves (5 stations along the midrib, V-folded)."""
    rng = random.Random(seed)
    verts, faces = [], []
    stations = [(0.0, 0.0), (0.26, 0.52), (0.56, 0.95), (0.82, 0.62), (1.0, 0.0)]
    for k in range(n):
        ang = rng.uniform(0, TAU)
        elev = rng.uniform(-0.22, 0.55)
        ln = length * rng.uniform(0.72, 1.28)
        wd = width * rng.uniform(0.75, 1.25)
        dx, dy = math.cos(ang), math.sin(ang)
        px, py = -dy, dx
        b = len(verts)
        for st, hw in stations:
            dist = ln * st
            z = ln * (elev * st - droop * 0.55 * st * st)
            cx, cy = dx * dist, dy * dist
            if hw <= 0.0:
                verts.append((cx, cy, z)); verts.append((cx, cy, z))
            else:
                off = wd * 0.5 * hw
                verts.append((cx + px * off, cy + py * off, z - off * 0.22))
                verts.append((cx - px * off, cy - py * off, z - off * 0.22))
        for i in range(len(stations) - 1):
            a = b + i * 2; c = a + 1; d = b + (i + 1) * 2; e = d + 1
            faces.append((a, c, e, d))
    m = mat_leaf or mat("leaf_green", '#3e7d3a', rough=0.55, sss=0.15, sss_radius=(0.2, 0.5, 0.1))
    return mesh_obj(name, verts, faces, m, loc=loc, rot=rot, smooth_shade=True, parent=parent)

def bamboo_stalk(name, loc, height=8.0, radius=0.075, seed=0, mat_stalk=None, mat_leaf=None,
                 leaf_mat2=None, nodes=True, parent=None, clusters=4, lean=0.0, rot_z=0.0):
    rng = random.Random(seed)
    ms = mat_stalk or mat("bamboo_stalk", '#6b9a3a', rough=0.42, coat=0.15)
    ml = mat_leaf or mat("bamboo_leaf", '#3c8a44', rough=0.5, sss=0.12)
    node_m = mat("bamboo_node_light", '#9bbf6a', rough=0.55)
    root = empty(name, loc, parent=parent)
    root.rotation_euler = (0, 0, rot_z)
    pts, radii = [], []
    seg = 10
    bend = rng.uniform(-0.06, 0.06)
    for i in range(seg + 1):
        t = i / seg
        pts.append((lean * t * t + bend * math.sin(t * 3.0), bend * 0.6 * math.sin(t * 2.1 + 1.0), height * t))
        radii.append(1.0 - 0.58 * t)
    tube(name + "_stalk", pts, radius, ms, spline='BEZIER', bevel_res=3, radii=radii, parent=root)
    if nodes:
        for i in range(1, seg):
            t = i / seg
            rr = radius * (1.0 - 0.58 * t)
            px = lean * t * t + bend * math.sin(t * 3.0)
            py = bend * 0.6 * math.sin(t * 2.1 + 1.0)
            cyl(f"{name}_node_{i}", (px, py, height * t), rr * 1.18, 0.04, mat("bamboo_node", '#4f7a2d', rough=0.5), vertices=12, parent=root)
            if i % 2 == 0:
                cyl(f"{name}_nodering_{i}", (px, py, height * t + 0.036), rr * 1.26, 0.022, node_m, vertices=12, parent=root)
    nb = max(1, clusters)
    for k in range(nb):
        t = 0.55 + 0.45 * (k / max(1, nb - 1)) if nb > 1 else 0.8
        z = height * t
        ang = rng.uniform(0, TAU) if k > 0 else rng.uniform(-0.7, 0.7)
        off = rng.uniform(0.18, 0.62) * (1.25 - 0.45 * t)
        px = lean * t * t + bend * math.sin(t * 3.0)
        cx, cy = px + math.cos(ang) * off, math.sin(ang) * off
        tube(f"{name}_branch_{k}", [(px, 0.0, z - 0.12), (px + math.cos(ang) * off * 0.55, math.sin(ang) * off * 0.55, z + 0.02), (cx, cy, z + 0.05)], radius * 0.26, ms, radii=[1.0, 0.75, 0.4], bevel_res=1, parent=root)
        for side in (0, 1):
            mm = ml if (k + side) % 2 == 0 or leaf_mat2 is None else leaf_mat2
            leaf_cluster(f"{name}_leaves_{k}_{side}", (cx, cy, z + 0.04 - side * 0.08), n=rng.randint(7, 10),
                         length=rng.uniform(0.48, 0.80), width=0.115, mat_leaf=mm,
                         seed=seed * 31 + k * 3 + side, spread=1.1, droop=0.62, parent=root,
                         rot=(rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), ang + side * 1.3 + rng.uniform(-0.4, 0.4)))
    return root

def bamboo_instance(name, loc, height=9.0, seed=0, mat_stalk=None, mat_leaf=None, mat_leaf2=None, parent=None, lean=0.4):
    """Three or four culms + foliage, used inside a Geometry Nodes scatter collection."""
    root = empty(name, loc, parent=parent)
    rng = random.Random(seed)
    for i in range(4):
        dx, dy = rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4)
        h = height * rng.uniform(0.74, 1.12)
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
    leaf_m3 = mat("persimmon_leaf3", '#8f3f1a', rough=0.6, sss=0.08)
    fruit_m = mat("persimmon_fruit", '#f07a1a', rough=0.28, coat=0.35)
    calyx_m = mat("calyx", '#4a6a2a', rough=0.6)
    # gnarled trunk
    tube(name + "_trunk", [(0, 0, 0), (0.08, 0.04, height * 0.24), (-0.06, 0.08, height * 0.48), (0.03, 0.02, height * 0.70)], 0.15, trunk_m, radii=[1.45, 1.1, 0.9, 0.55], bevel_res=3, parent=root)
    for k in range(3):
        a = TAU * k / 3 + 0.5
        tube(f"{name}_root_{k}", [(0, 0, 0.12), (math.cos(a) * 0.34, math.sin(a) * 0.34, 0.01)], 0.07, trunk_m, radii=[1.0, 0.3], bevel_res=2, parent=root)
    for k in range(8):
        a = TAU * k / 8 + rng.uniform(-0.25, 0.25)
        r = rng.uniform(0.95, 1.75)
        z = height * rng.uniform(0.66, 0.98)
        end = (math.cos(a) * r, math.sin(a) * r, z)
        mid = (end[0] * 0.45, end[1] * 0.45, z * 0.86)
        tube(f"{name}_branch_{k}", [(0.03, 0.02, height * 0.56), mid, end], 0.055, trunk_m, radii=[1.0, 0.72, 0.3], parent=root)
        # secondary twig
        a2 = a + rng.uniform(-0.7, 0.7)
        end2 = (end[0] + math.cos(a2) * 0.55, end[1] + math.sin(a2) * 0.55, z + rng.uniform(-0.25, 0.3))
        tube(f"{name}_twig_{k}", [mid, ((mid[0] + end2[0]) / 2, (mid[1] + end2[1]) / 2, z * 0.9), end2], 0.03, trunk_m, radii=[0.9, 0.65, 0.25], parent=root)
        for ci, (pt, cnt) in enumerate(((end, 16), (end2, 11))):
            lm = (leaf_m, leaf_m2, leaf_m3)[(k + ci) % 3]
            leaf_cluster(f"{name}_lc_{k}_{ci}", pt, n=cnt, length=0.44, width=0.17, mat_leaf=lm, seed=seed * 13 + k * 3 + ci, droop=0.52, parent=root, rot=(rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(0, TAU)))
        for f in range(rng.randint(2, 4)):
            fx = end[0] + rng.uniform(-0.42, 0.42)
            fy = end[1] + rng.uniform(-0.42, 0.42)
            fz = end[2] - rng.uniform(0.18, 0.6)
            sphere(f"{name}_fruit_{k}_{f}", (fx, fy, fz), 0.11, fruit_m, scale=(1.0, 1.0, 0.82), parent=root, segments=16, rings=12)
            cyl(f"{name}_calyx_{k}_{f}", (fx, fy, fz + 0.088), 0.06, 0.028, calyx_m, vertices=6, parent=root)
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
    lm_d = mat("tree_leaf_dark", '#2c5a30', rough=0.7, sss=0.08)
    tr = 0.16 * height / 5.0
    tube(name + "_trunk", [(0, 0, 0), (0.12, 0.06, height * 0.25), (0.08, -0.02, height * 0.5), (0, 0, height * 0.72)], tr, tm, radii=[1.5, 1.15, 0.9, 0.55], bevel_res=3, parent=root)
    for k in range(3):
        a = TAU * k / 3 + 0.4
        tube(f"{name}_root_{k}", [(0, 0, tr * 0.8), (math.cos(a) * tr * 2.2, math.sin(a) * tr * 2.2, 0.02)], tr * 0.5, tm, radii=[1.0, 0.35], bevel_res=2, parent=root)
    n = max(4, canopy_n)
    for k in range(n):
        a = TAU * k / n + rng.uniform(-0.35, 0.35)
        r = canopy_radius * rng.uniform(0.32, 0.72)
        z = height * rng.uniform(0.70, 0.97)
        cx, cy = math.cos(a) * r, math.sin(a) * r
        tube(f"{name}_branch_{k}", [(0.04, 0, height * 0.58), (cx * 0.45, cy * 0.45, z * 0.88), (cx * 0.8, cy * 0.8, z)], tr * 0.42, tm, radii=[1.0, 0.7, 0.3], bevel_res=2, parent=root)
        for j in range(3):
            a2 = rng.uniform(0, TAU); rr = canopy_radius * rng.uniform(0.10, 0.40)
            px, py = cx + math.cos(a2) * rr, cy + math.sin(a2) * rr
            pz = z + rng.uniform(-0.25, 0.35) * canopy_radius * 0.5
            ico(f"{name}_canopy_{k}_{j}", (px, py, pz), canopy_radius * rng.uniform(0.30, 0.48), lm if (k + j) % 3 else lm_d, subdiv=2, scale=(1.05, 1.05, rng.uniform(0.62, 0.82)), parent=root)
    return root

# ----------------------------------------------------------------------------- buildings
def window_grid(name, loc, w, d, h, cols, rows, lit_mat, dark_mat, lit_ratio=0.55, seed=0,
                faces='FBLR', margin=0.14, win_w=0.62, win_h=0.58, parent=None, rot_z=0.0,
                lit_mat2=None, dim_mat=None, style='grid', panes=2, gap=0.10, z_from=0.0, z_to=1.0):
    """Window quads wrapped around a box (local origin at building base centre).
    Styles: grid (paned windows) | ribbon (horizontal strips) | curtain (full-height glass strips) | band."""
    rng = random.Random(seed)
    mats = [lit_mat, dark_mat]
    idx_lit, idx_dark = 0, 1
    idx_lit2 = idx_dim = None
    if lit_mat2 is not None:
        mats.append(lit_mat2); idx_lit2 = len(mats) - 1
    if dim_mat is not None:
        mats.append(dim_mat); idx_dim = len(mats) - 1
    verts, faces_all, face_mat = [], [], []

    def add_quad(p0, p1, p2, p3, mi):
        b = len(verts)
        verts.extend([p0, p1, p2, p3]); faces_all.append((b, b + 1, b + 2, b + 3)); face_mat.append(mi)

    def pick():
        r = rng.random()
        if r < lit_ratio:
            if idx_lit2 is not None and rng.random() < 0.34:
                return idx_lit2
            return idx_lit
        if idx_dim is not None and r < lit_ratio + 0.13:
            return idx_dim
        return idx_dark

    def rect(fc, u0, u1, z0, z1, mi):
        if fc == 'F':
            y = -d / 2 - 0.02
            add_quad((u0, y, z0), (u1, y, z0), (u1, y, z1), (u0, y, z1), mi)
        elif fc == 'B':
            y = d / 2 + 0.02
            add_quad((u1, y, z0), (u0, y, z0), (u0, y, z1), (u1, y, z1), mi)
        elif fc == 'L':
            x = -w / 2 - 0.02
            add_quad((x, u0, z0), (x, u0, z1), (x, u1, z1), (x, u1, z0), mi)
        else:
            x = w / 2 + 0.02
            add_quad((x, u1, z0), (x, u1, z1), (x, u0, z1), (x, u0, z0), mi)

    m = margin
    cols = max(1, int(cols)); rows = max(1, int(rows))
    zlo = m + (h - 2 * m) * z_from
    zhi = m + (h - 2 * m) * z_to
    for fc in faces:
        U = w if fc in ('F', 'B') else d
        ulo, uhi = -U / 2, U / 2
        if style == 'curtain':
            for c in range(cols):
                cu0 = ulo + m + (U - 2 * m) * c / cols
                cu1 = ulo + m + (U - 2 * m) * (c + 1) / cols
                g = (cu1 - cu0) * (1 - win_w) * 0.45
                for r in range(rows):
                    rz0 = zlo + (zhi - zlo) * r / rows
                    rz1 = zlo + (zhi - zlo) * (r + 1) / rows
                    gz = (rz1 - rz0) * gap * 0.45
                    rect(fc, cu0 + g, cu1 - g, rz0 + gz, rz1 - gz, pick())
        elif style == 'ribbon':
            for r in range(rows):
                rz0 = zlo + (zhi - zlo) * r / rows
                rz1 = zlo + (zhi - zlo) * (r + 1) / rows
                gz = (rz1 - rz0) * (1 - win_h) * 0.5
                z0, z1 = rz0 + gz, rz1 - gz
                for c in range(cols):
                    cu0 = ulo + m + (U - 2 * m) * c / cols
                    cu1 = ulo + m + (U - 2 * m) * (c + 1) / cols
                    g = (cu1 - cu0) * gap * 0.55
                    rect(fc, cu0 + g, cu1 - g, z0, z1, pick())
        elif style == 'band':
            for r in range(rows):
                rz0 = zlo + (zhi - zlo) * r / rows
                rz1 = zlo + (zhi - zlo) * (r + 1) / rows
                gz = (rz1 - rz0) * (1 - win_h) * 0.5
                z0, z1 = rz0 + gz, rz1 - gz
                for c in range(cols):
                    cu0 = ulo + m + (U - 2 * m) * c / cols
                    cu1 = ulo + m + (U - 2 * m) * (c + 1) / cols
                    rect(fc, cu0, cu1, z0, z1, pick())
        else:
            for r in range(rows):
                rz0 = zlo + (zhi - zlo) * r / rows
                rz1 = zlo + (zhi - zlo) * (r + 1) / rows
                gz = (rz1 - rz0) * (1 - win_h) * 0.5
                for c in range(cols):
                    cu0 = ulo + m + (U - 2 * m) * c / cols
                    cu1 = ulo + m + (U - 2 * m) * (c + 1) / cols
                    g = (cu1 - cu0) * (1 - win_w) * 0.5
                    w0, w1 = cu0 + g, cu1 - g
                    z0, z1 = rz0 + gz, rz1 - gz
                    mi_cell = pick()
                    if panes <= 1:
                        rect(fc, w0, w1, z0, z1, mi_cell)
                    else:
                        for pr in range(panes):
                            for pc in range(panes):
                                pu0 = w0 + (w1 - w0) * (pc + gap * 0.5) / panes
                                pu1 = w0 + (w1 - w0) * (pc + 1 - gap * 0.5) / panes
                                pz0 = z0 + (z1 - z0) * (pr + gap * 0.5) / panes
                                pz1 = z0 + (z1 - z0) * (pr + 1 - gap * 0.5) / panes
                                rect(fc, pu0, pu1, pz0, pz1, mi_cell)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces_all)
    for mm in mats:
        mesh.materials.append(mm)
    mesh.update()
    for p, mi in zip(mesh.polygons, face_mat):
        p.material_index = mi
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc; obj.rotation_euler = (0, 0, rot_z); obj.parent = parent
    L.link(obj)
    return obj

def city_building(name, loc, w, d, h, facade_mat, lit_mat, dark_mat, cols=None, rows=None, lit_ratio=0.5,
                  seed=0, roof_detail=True, rot_z=0.0, bevel=0.15, crown=None, parent=None,
                  lit_mat2=None, dim_mat=None, style=None, tiers=None, podium=None, spire=None,
                  band_mat=None, detail=True):
    """Procedural urban building with podium, shop strip, paned window styles, cornice bands,
    setback tier, rooftop plant and optional spire/crown."""
    rng = random.Random(seed * 131 + 7)
    root = empty(name, loc, parent=parent); root.rotation_euler = (0, 0, rot_z)
    if style is None:
        style = rng.choices(['grid', 'ribbon', 'curtain', 'band'], weights=[0.42, 0.24, 0.20, 0.14])[0]
    if podium is None:
        podium = (h >= 15 and w >= 5.5)
    hp = min(4.6, h * 0.17) if podium else 0.0
    band = band_mat or mat('bld_trim_common', '#8d99a1', rough=0.5, metal=0.2)
    if hp > 0:
        cube(name + "_podium", (0, 0, hp / 2), (w * 1.10, d * 1.10, hp), facade_mat, bevel=bevel * 0.8, segments=2, parent=root)
        cube(name + "_shopstrip", (0, 0, hp * 0.42), (w * 1.106, d * 1.106, hp * 0.34), dim_mat or lit_mat, parent=root)
        cube(name + "_canopy", (0, 0, hp + 0.12), (w * 1.16, d * 1.16, 0.22), band, bevel=0.05, parent=root)
        bh = h - hp
        cube(name + "_body", (0, 0, hp + bh / 2), (w, d, bh), facade_mat, bevel=bevel, segments=2, parent=root)
    else:
        bh = h
        cube(name + "_body", (0, 0, h / 2), (w, d, h), facade_mat, bevel=bevel, segments=2, parent=root)
    if detail and h > 12:
        for sx in (-1, 1):
            for sy in (-1, 1):
                cube(f"{name}_pil_{sx}_{sy}", (sx * (w / 2 - 0.12), sy * (d / 2 - 0.12), hp + bh / 2), (0.34, 0.34, bh), band, bevel=0.04, parent=root)
    cols = max(cols or 0, max(2, int(w / 1.45)))
    if rows is None:
        rows = max(2, int(bh / 1.9))
    else:
        if hp > 0:
            rows = max(2, int(round(rows * bh / h)))
        rows = max(rows, max(2, int(bh / 1.9)))
    window_grid(name + "_win", (0, 0, hp), w, d, bh, cols, rows, lit_mat, dark_mat, lit_ratio, seed, parent=root,
                lit_mat2=lit_mat2, dim_mat=dim_mat, style=style, panes=2, z_from=0.05, z_to=0.95)
    if detail and bh > 8:
        nsteps = max(2, rows // 2)
        for k in range(1, nsteps):
            z = hp + bh * k / nsteps
            cube(f"{name}_band_{k}", (0, 0, z), (w + 0.16, d + 0.16, 0.12), band, parent=root)
    tier_n = tiers if tiers is not None else (1 if (h > 26 and rng.random() < 0.55) else 0)
    top_z = h
    top_w, top_d = w, d
    if tier_n:
        tw, td = w * rng.uniform(0.56, 0.72), d * rng.uniform(0.56, 0.72)
        th = rng.uniform(3.0, 6.0) if tier_n == 1 else rng.uniform(2.2, 3.4)
        cube(name + "_tierledge", (0, 0, h + 0.25), (w + 0.24, d + 0.24, 0.5), band, bevel=0.06, parent=root)
        cube(name + "_tier", (0, 0, h + th / 2), (tw, td, th), facade_mat, bevel=bevel, segments=2, parent=root)
        window_grid(name + "_tierwin", (0, 0, h), tw, td, th, max(2, int(cols * 0.6)), max(1, int(th / 2.2)), lit_mat, dark_mat, lit_ratio, seed + 5, parent=root,
                    lit_mat2=lit_mat2, dim_mat=dim_mat, style=('ribbon' if style == 'curtain' else style), panes=2, z_from=0.10, z_to=0.90)
        top_z = h + th; top_w, top_d = tw, td
    if roof_detail:
        cube(name + "_roofbox", (top_w * 0.12, top_d * 0.08, top_z + 0.55), (top_w * 0.34, top_d * 0.34, 1.1), facade_mat, bevel=0.08, parent=root)
        cube(name + "_ac", (-top_w * 0.24, -top_d * 0.16, top_z + 0.35), (top_w * 0.16, top_d * 0.18, 0.7), band, bevel=0.05, parent=root)
        if rng.random() < 0.45:
            cyl(name + "_tank", (top_w * 0.28, -top_d * 0.2, top_z + 1.1), 0.55, 1.3, band, vertices=12, parent=root)
            cone(name + "_tankcap", (top_w * 0.28, -top_d * 0.2, top_z + 1.95), 0.62, 0.4, band, vertices=12, parent=root)
    if crown is not None:
        cube(name + "_crownband", (0, 0, top_z - 0.55), (top_w + 0.12, top_d + 0.12, 0.32), crown, parent=root)
        cube(name + "_crowncap", (0, 0, top_z + 0.05), (top_w * 0.92, top_d * 0.92, 0.22), crown, parent=root)
    if spire is None:
        spire = (h > 24 and rng.random() < 0.22)
    if spire:
        sh = rng.uniform(4.0, 9.0)
        cyl(name + "_spire", (0, 0, top_z + sh / 2), 0.14, sh, band, vertices=8, radius2=0.04, parent=root)
        sphere(name + "_beacon", (0, 0, top_z + sh + 0.1), 0.2, emission_mat('bld_beacon', '#ff3a2a', 10.0), parent=root, segments=8, rings=6)
    return root

def tv_tower_339(name, loc, scale=1.0, parent=None, rot_z=0.0):
    """Stylized Sichuan TV Tower (339) - recognizable silhouette with layered pod, ribs and light strips."""
    root = empty(name, loc, parent=parent); root.scale = (scale,) * 3; root.rotation_euler = (0, 0, rot_z)
    body = mat("tower339_body", '#c9d4dc', rough=0.30, metal=0.55, coat=0.3)
    body_dark = mat("tower339_dark", '#4c6072', rough=0.35, metal=0.6)
    glass_m = mat("tower339_glass", '#1c3a52', rough=0.08, metal=0.7, coat=0.5)
    glow = emission_mat("tower339_glow", '#ffd48a', 5.0)
    glow_cool = emission_mat("tower339_glow_cool", '#8fdcff', 4.0)
    red = emission_mat("beacon_red", '#ff2a1a', 12.0)
    # podium + ring lobby
    cyl(name + "_podium", (0, 0, 5), 17, 10, body_dark, vertices=40, radius2=13, parent=root, bevel=0.4)
    cyl(name + "_lobby", (0, 0, 10.6), 12.2, 2.2, glass_m, vertices=40, parent=root)
    torus(name + "_lobby_glow", (0, 0, 10.2), 12.35, 0.22, glow, major_segments=56, minor_segments=8, parent=root)
    cyl(name + "_lobby_roof", (0, 0, 11.9), 13.0, 0.7, body, vertices=40, parent=root, bevel=0.2)
    # flared base legs + connecting arches
    for k in range(6):
        a = TAU * k / 6
        tube(f"{name}_leg_{k}", [(math.cos(a) * 13, math.sin(a) * 13, 12), (math.cos(a) * 8.5, math.sin(a) * 8.5, 30), (math.cos(a) * 4.8, math.sin(a) * 4.8, 52), (math.cos(a) * 4.3, math.sin(a) * 4.3, 62)], 0.95, body, radii=[1.35, 1.05, 0.8, 0.6], parent=root)
        a2 = TAU * (k + 1) / 6
        pts = []
        for j in range(7):
            t = j / 6.0
            ang = a + (a2 - a) * t
            rr = 9.6 - 4.6 * math.sin(math.pi * t)
            pts.append((math.cos(ang) * rr, math.sin(ang) * rr, 26 + 6 * math.sin(math.pi * t)))
        tube(f"{name}_arch_{k}", pts, 0.36, body_dark, spline='POLY', bevel_res=2, parent=root)
    # main shaft (tapered sections + rib rings)
    cyl(name + "_shaft1", (0, 0, 68), 4.9, 82, body, vertices=32, radius2=4.1, parent=root)
    cyl(name + "_shaft2", (0, 0, 134), 4.0, 54, body, vertices=32, radius2=3.4, parent=root)
    for z, r in ((44, 4.85), (60, 4.65), (76, 4.45), (92, 4.25), (108, 4.05), (124, 3.85), (140, 3.65), (154, 3.45)):
        torus(f"{name}_shaftring_{z}", (0, 0, z), r, 0.16, body_dark, major_segments=36, minor_segments=6, parent=root)
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        x, y = math.cos(a) * 4.55, math.sin(a) * 4.55
        tube(f"{name}_strip_{k}", [(x, y, 40), (x * 0.86, y * 0.86, 152)], 0.11, glow, spline='POLY', bevel_res=1, parent=root)
    # pod: glass drum + lens-shaped deck + fins
    cyl(name + "_pod_core", (0, 0, 171), 9.2, 12.0, glass_m, vertices=40, parent=root)
    sphere(name + "_pod", (0, 0, 171), 11.8, body, scale=(1.0, 1.0, 0.42), parent=root, segments=40, rings=20)
    cyl(name + "_deck_low", (0, 0, 163.4), 12.6, 2.4, body_dark, vertices=40, parent=root, bevel=0.35)
    cyl(name + "_deck_high", (0, 0, 179.0), 11.4, 2.2, body_dark, vertices=40, parent=root, bevel=0.35)
    torus(name + "_deck_glow_low", (0, 0, 162.8), 12.72, 0.28, glow, major_segments=56, minor_segments=8, parent=root)
    torus(name + "_deck_glow_high", (0, 0, 179.6), 11.5, 0.25, glow, major_segments=56, minor_segments=8, parent=root)
    torus(name + "_pod_band", (0, 0, 171.0), 11.86, 0.22, glow_cool, major_segments=56, minor_segments=8, parent=root)
    cyl(name + "_pod_windows", (0, 0, 170.2), 11.92, 1.1, glow_cool, vertices=40, parent=root)
    for k in range(16):
        a = TAU * k / 16
        cube(f"{name}_fin_{k}", (math.cos(a) * 11.3, math.sin(a) * 11.3, 171.0), (0.22, 0.5, 7.2), body, rot=(0, 0, a), parent=root)
    # upper neck + antenna + rings
    cyl(name + "_neck", (0, 0, 188), 3.1, 18, body, vertices=28, radius2=2.3, parent=root)
    cyl(name + "_mast1", (0, 0, 222), 1.6, 52, body, vertices=20, radius2=0.9, parent=root)
    cyl(name + "_mast2", (0, 0, 262), 0.55, 38, body_dark, vertices=12, radius2=0.16, parent=root)
    for z, r in ((200, 3.3), (216, 2.7), (238, 1.9), (254, 1.1)):
        cyl(f"{name}_ring_{z}", (0, 0, z), r, 1.3, body_dark, vertices=24, parent=root, bevel=0.2)
        torus(f"{name}_ringglow_{z}", (0, 0, z + 0.66), r + 0.06, 0.12, glow, major_segments=32, minor_segments=6, parent=root)
    sphere(name + "_beacon", (0, 0, 282), 1.1, red, parent=root)
    for z, r in ((212, 2.9), (246, 1.4)):
        for k in range(3):
            a = TAU * k / 3
            sphere(f"{name}_red_{z}_{k}", (math.cos(a) * r, math.sin(a) * r, z), 0.28, red, parent=root, segments=8, rings=6)
    return root

def twin_towers(name, loc, scale=1.0, parent=None):
    """Tianfu Twin Towers - stylized glowing twin towers with diagonal lattice, fins and crowns."""
    root = empty(name, loc, parent=parent); root.scale = (scale,) * 3
    body = mat("twin_body", '#162a3e', rough=0.18, metal=0.7, coat=0.4)
    fin = mat("twin_fin", '#2a4258', rough=0.25, metal=0.65)
    glow_a = emission_mat("twin_glow_cyan", '#58d8ff', 7.0)
    glow_b = emission_mat("twin_glow_amber", '#ffb85a', 6.0)
    glow_w = emission_mat("twin_glow_white", '#e8f6ff', 8.0)
    for ti, (ox, oy) in enumerate(((-8.5, 0), (8.5, 0))):
        h = 68 if ti == 0 else 64
        cyl(f"{name}_t{ti}_low", (ox, oy, h * 0.32), 5.0, h * 0.64, body, vertices=8, radius2=4.0, parent=root, smooth_shade=False)
        cyl(f"{name}_t{ti}_high", (ox, oy, h * 0.82), 4.0, h * 0.36, body, vertices=8, radius2=3.2, parent=root, smooth_shade=False)
        # crown: layered glowing ring + tapered spire
        cyl(f"{name}_t{ti}_crownbase", (ox, oy, h + 0.6), 3.5, 1.4, fin, vertices=8, parent=root)
        cone(f"{name}_t{ti}_crown", (ox, oy, h + 4.6), 3.0, 7.0, body, vertices=8, parent=root)
        cyl(f"{name}_t{ti}_spire", (ox, oy, h + 13), 0.32, 12, glow_w, vertices=8, parent=root)
        # vertical fins on the 8 corners
        for k in range(8):
            a = TAU * k / 8 + math.pi / 8
            r0 = 5.15
            tube(f"{name}_t{ti}_fin_{k}", [(ox + math.cos(a) * r0, oy + math.sin(a) * r0, 4), (ox + math.cos(a) * r0 * 0.80, oy + math.sin(a) * r0 * 0.80, h * 0.64), (ox + math.cos(a) * r0 * 0.66, oy + math.sin(a) * r0 * 0.66, h)], 0.13, fin, spline='POLY', bevel_res=1, parent=root)
        # glowing lattice on 4 faces (denser, 8 levels)
        for face_ang in (-math.pi / 2, 0.0, math.pi, math.pi / 2):
            ca, sa = math.cos(face_ang), math.sin(face_ang)
            tx, ty = -sa, ca
            for sgn in (-1, 1):
                for lvl in range(8):
                    z0 = 4 + lvl * (h - 8) / 8
                    z1 = z0 + (h - 8) / 8
                    r0 = 4.95 - (4.95 - 3.25) * (z0 / h)
                    r1 = 4.95 - (4.95 - 3.25) * (z1 / h)
                    t0 = sgn * r0 * 0.82
                    t1 = -sgn * r1 * 0.82
                    p0 = (ox + ca * r0 * 0.92 + tx * t0, oy + sa * r0 * 0.92 + ty * t0, z0)
                    p1 = (ox + ca * r1 * 0.92 + tx * t1, oy + sa * r1 * 0.92 + ty * t1, z1)
                    tube(f"{name}_t{ti}_lat_{face_ang:.1f}_{sgn}_{lvl}", [p0, p1], 0.10,
                         glow_a if (lvl + ti) % 2 == 0 else glow_b, spline='POLY', bevel_res=1, parent=root)
        for z, r in ((h * 0.34, 4.38), (h * 0.64, 3.92), (h * 0.86, 3.48), (h, 3.28)):
            torus(f"{name}_t{ti}_ring_{z:.0f}", (ox, oy, z), r, 0.14, glow_w, major_segments=28, minor_segments=6, parent=root)
    cube(name + "_skybridge", (0, 0, 34), (13, 2.4, 2.2), body, bevel=0.3, parent=root)
    cube(name + "_skybridge_glow", (0, -1.3, 34), (11.5, 0.15, 0.5), glow_w, bevel=0.05, parent=root)
    cube(name + "_skybridge_glow2", (0, 1.3, 34), (11.5, 0.15, 0.5), glow_w, bevel=0.05, parent=root)
    return root

# ----------------------------------------------------------------------------- panda
def _panda_face(root, cx, cy, cz, r, mw, mb, name="panda", tilt=0.0):
    """Head group centred at (cx,cy,cz) with radius r, facing -Y. Returns the head root empty
    so animation can nod/tilt the head around its own centre."""
    head = empty(name + "_headroot", (cx, cy, cz), parent=root)
    if tilt:
        head.rotation_euler = (0, tilt, 0)
    sphere(name + "_head", (0, 0, 0), r, mw, scale=(1.10, 0.97, 0.95), parent=head, segments=36, rings=22)
    # wide cheeks for a panda's round face
    for s in (-1, 1):
        sphere(f"{name}_cheek_{s}", (s * r * 0.52, -r * 0.36, -r * 0.26), r * 0.52, mw, scale=(0.95, 0.82, 0.86), parent=head, segments=24, rings=16)
    ear_m = mat("panda_ear_black", '#151416', rough=0.72, noise_bump=0.06, noise_scale=25.0)
    ear_in = mat("panda_ear_in", '#2c2828', rough=0.78)
    for s in (-1, 1):
        sphere(f"{name}_ear_{s}", (s * r * 0.74, r * 0.02, r * 0.80), r * 0.30, ear_m, scale=(1.0, 0.62, 1.02), rot=(0.15, s * 0.25, 0), parent=head, segments=24, rings=16)
        sphere(f"{name}_ear_in_{s}", (s * r * 0.74, -r * 0.10, r * 0.80), r * 0.155, ear_in, scale=(1.0, 0.5, 1.0), rot=(0.15, s * 0.25, 0), parent=head, segments=18, rings=12)
    eye_white = mat("panda_eye_white", '#f4f1e6', rough=0.15, coat=0.4)
    iris_m = mat("panda_iris", '#5a3a1e', rough=0.2, coat=0.5)
    glint_m = emission_mat("panda_glint", '#ffffff', 2.2)
    # slanted eye patches (upper-outer to lower-inner)
    for s in (-1, 1):
        sphere(f"{name}_patch_{s}", (s * r * 0.37, -r * 0.82, r * 0.17), r * 0.215, mb,
               scale=(0.80, 0.34, 1.22), rot=(0.10, s * 0.52, s * 0.10), parent=head, segments=24, rings=16)
        sphere(f"{name}_patch2_{s}", (s * r * 0.47, -r * 0.80, r * 0.30), r * 0.12, mb,
               scale=(0.85, 0.34, 1.0), rot=(0.10, s * 0.75, s * 0.10), parent=head, segments=18, rings=12)
        sphere(f"{name}_eye_{s}", (s * r * 0.345, -r * 0.945, r * 0.215), r * 0.070, eye_white, parent=head, segments=18, rings=12)
        sphere(f"{name}_iris_{s}", (s * r * 0.335, -r * 0.985, r * 0.220), r * 0.048, iris_m, parent=head, segments=16, rings=10)
        sphere(f"{name}_pupil_{s}", (s * r * 0.330, -r * 1.000, r * 0.224), r * 0.030, mb, parent=head, segments=14, rings=8)
        sphere(f"{name}_glint_{s}", (s * r * 0.310, -r * 1.020, r * 0.245), r * 0.012, glint_m, parent=head, segments=8, rings=6)
    # muzzle, nose, mouth
    sphere(name + "_muzzle", (0, -r * 0.76, -r * 0.28), r * 0.44, mw, scale=(1.08, 0.74, 0.70), parent=head, segments=28, rings=18)
    sphere(name + "_nose", (0, -r * 1.075, -r * 0.16), r * 0.115, mb, scale=(1.35, 0.72, 0.78), parent=head, segments=20, rings=12)
    mouth_m = mat("panda_mouth", '#241c1c', rough=0.6)
    tube(name + "_mouth", [(0, -r * 1.03, -r * 0.24), (0, -r * 1.01, -r * 0.335), (-r * 0.09, -r * 0.985, -r * 0.375), (-r * 0.19, -r * 0.93, -r * 0.345)], 0.020 * r / 0.6, mouth_m, bevel_res=2, parent=head)
    tube(name + "_mouth2", [(0, -r * 1.01, -r * 0.335), (r * 0.09, -r * 0.985, -r * 0.375), (r * 0.19, -r * 0.93, -r * 0.345)], 0.020 * r / 0.6, mouth_m, bevel_res=2, parent=head)
    return head

def panda_adult(name, loc, scale=1.0, rot_z=0.0, parent=None, seed=0, with_bamboo=True):
    root = empty(name, loc, parent=parent)
    root.scale = (scale, scale, scale); root.rotation_euler = (0, 0, rot_z)
    mw = mat("panda_white", '#f2efe6', rough=0.82, noise_bump=0.07, noise_scale=42.0, sss=0.05, sss_radius=(0.4, 0.35, 0.3))
    mb = mat("panda_black", '#1b1a1d', rough=0.74, noise_bump=0.06, noise_scale=38.0)
    mp = mat("panda_pad", '#b98d84', rough=0.62)
    parts = {}
    # pear-shaped seated body
    body = loft(name + "_body", [
        (0.06, 0.52, 0.52, 0, 0.08), (0.24, 0.74, 0.70, 0, 0.06), (0.52, 0.86, 0.80, 0, 0.04),
        (0.82, 0.84, 0.76, 0, 0.02), (1.10, 0.72, 0.64, 0, 0.0), (1.34, 0.56, 0.50, 0, -0.01), (1.52, 0.40, 0.36, 0, -0.02),
    ], mw, segments=32, parent=root)
    parts['body'] = body
    # black shoulder cape
    sphere(name + "_saddle", (0, 0.12, 1.27), 0.64, mb, scale=(1.10, 0.78, 0.48), parent=root, segments=32, rings=20)
    # hind legs + feet + paw pads
    for s in (-1, 1):
        sphere(f"{name}_thigh_{s}", (s * 0.50, -0.18, 0.42), 0.40, mb, scale=(0.92, 1.12, 1.05), parent=root, segments=28, rings=18)
        sphere(f"{name}_foot_{s}", (s * 0.52, -0.76, 0.29), 0.30, mb, scale=(1.0, 1.42, 0.74), parent=root, segments=28, rings=18)
        sphere(f"{name}_pad_{s}", (s * 0.52, -1.085, 0.33), 0.115, mp, scale=(1.30, 0.30, 1.05), parent=root, segments=18, rings=12)
        for j in (-1.5, -0.5, 0.5, 1.5):
            sphere(f"{name}_toe_{s}_{j}", (s * 0.52 + j * 0.085, -1.06, 0.43 + 0.03 * (1.5 - abs(j))), 0.048, mp, scale=(1.0, 0.45, 1.0), parent=root, segments=12, rings=8)
    # arms holding the bamboo (kept slim and away from the face)
    arm_ends = {-1: (-0.22, -0.84, 0.96), 1: (0.14, -0.88, 1.28)}
    for s in (-1, 1):
        sh = (s * 0.52, -0.02, 1.24)
        el = (s * 0.66, -0.40, 1.00 if s < 0 else 1.10)
        pw = arm_ends[s]
        arm = tube(f"{name}_arm_{s}", [sh, ((sh[0] + el[0]) / 2, (sh[1] + el[1]) / 2, (sh[2] + el[2]) / 2), el,
                                        ((el[0] + pw[0]) / 2, (el[1] + pw[1]) / 2 - 0.04, (el[2] + pw[2]) / 2), pw],
                   0.165, mb, bevel_res=4, radii=[1.2, 1.05, 0.95, 0.88, 0.82], parent=root)
        sphere(f"{name}_shoulder_{s}", sh, 0.195, mb, parent=root, segments=20, rings=14)
        sphere(f"{name}_paw_{s}", (pw[0], pw[1] - 0.03, pw[2]), 0.175, mb, scale=(1.0, 0.92, 0.95), parent=root, segments=24, rings=16)
        parts[f'arm_{s}'] = arm
        sphere(f"{name}_pawpad_{s}", (pw[0], pw[1] - 0.185, pw[2] - 0.02), 0.06, mp, scale=(1.1, 0.3, 1.0), parent=root, segments=12, rings=8)
    # head
    head = _panda_face(root, 0.06, -0.36, 1.86, 0.58, mw, mb, name=name)
    parts['head'] = head
    if with_bamboo:
        stalk_m = mat("panda_bamboo", '#7fae3f', rough=0.4, coat=0.2)
        leaf_m = mat("panda_bamboo_leaf", '#4e9a43', rough=0.5, sss=0.15)
        node_m = mat("panda_bamboo_node", '#5c8a30', rough=0.5)
        pts = [(-0.30, -0.86, 0.28), (-0.22, -0.88, 0.96), (0.14, -0.92, 1.28), (0.50, -0.95, 1.72), (0.68, -0.94, 2.10)]
        tube(name + "_bamboo", pts, 0.046, stalk_m, bevel_res=3, parent=root, radii=[1.15, 1.05, 1.0, 0.9, 0.75])
        for i, p in enumerate(pts[1:4]):
            cyl(f"{name}_bn{i}", p, 0.058, 0.032, node_m, vertices=12, rot=(0.25, 0.3, 0), parent=root)
        for k, (p, rz) in enumerate(((pts[3], 0.2), (pts[4], 1.1), (pts[4], 2.3), (pts[4], 3.5), (pts[3], 4.8))):
            leaf_cluster(f"{name}_bleaf_{k}", (p[0] + 0.02, p[1], p[2] + 0.04), n=8, length=0.36, width=0.09, mat_leaf=leaf_m, seed=seed * 19 + k, droop=0.5, parent=root, rot=(0.1, 0.25, rz))
    return root, parts

def panda_cub(name, loc, scale=1.0, rot_z=0.0, parent=None):
    root = empty(name, loc, parent=parent)
    root.scale = (scale, scale, scale); root.rotation_euler = (0, 0, rot_z)
    mw = mat("panda_white", '#f2efe6', rough=0.82, noise_bump=0.07, noise_scale=42.0, sss=0.05, sss_radius=(0.4, 0.35, 0.3))
    mb = mat("panda_black", '#1b1a1d', rough=0.74, noise_bump=0.06, noise_scale=38.0)
    mp = mat("panda_pad", '#b98d84', rough=0.62)
    # round tummy body lying on its back
    loft(name + "_body", [
        (0.05, 0.22, 0.24, 0, 0.04), (0.22, 0.36, 0.36, 0, 0.02), (0.42, 0.40, 0.38, 0, 0.0),
        (0.58, 0.36, 0.34, 0, -0.02), (0.68, 0.26, 0.26, 0, -0.03),
    ], mw, segments=28, parent=root)
    sphere(name + "_belly", (0, -0.10, 0.40), 0.33, mw, scale=(0.92, 0.84, 0.86), parent=root, segments=24, rings=16)
    sphere(name + "_backpatch", (0, 0.10, 0.36), 0.38, mb, scale=(1.02, 0.9, 0.75), parent=root, segments=24, rings=16)
    # limbs up in the air, pink pads facing the camera
    for s in (-1, 1):
        tube(f"{name}_arm_{s}", [(s * 0.28, -0.10, 0.58), (s * 0.40, -0.18, 0.74), (s * 0.42, -0.26, 0.86)], 0.105, mb, bevel_res=3, radii=[1.1, 0.95, 0.85], parent=root)
        sphere(f"{name}_paw_{s}", (s * 0.42, -0.28, 0.89), 0.115, mb, scale=(1.0, 0.95, 0.95), parent=root, segments=20, rings=14)
        sphere(f"{name}_pad_{s}", (s * 0.42, -0.39, 0.91), 0.062, mp, scale=(1.0, 0.32, 1.0), parent=root, segments=14, rings=8)
        for j in (-1, 0, 1):
            sphere(f"{name}_toe_{s}_{j}", (s * 0.42 + j * 0.048, -0.385, 0.955), 0.024, mp, scale=(1, 0.4, 1), parent=root, segments=10, rings=6)
        tube(f"{name}_leg_{s}", [(s * 0.20, -0.34, 0.30), (s * 0.28, -0.52, 0.40), (s * 0.30, -0.62, 0.48)], 0.11, mb, bevel_res=3, radii=[1.15, 1.0, 0.88], parent=root)
        sphere(f"{name}_foot_{s}", (s * 0.30, -0.64, 0.50), 0.12, mb, scale=(1.0, 1.05, 0.95), parent=root, segments=20, rings=14)
        sphere(f"{name}_fpad_{s}", (s * 0.30, -0.75, 0.52), 0.066, mp, scale=(1.0, 0.32, 1.0), parent=root, segments=14, rings=8)
        for j in (-1, 0, 1):
            sphere(f"{name}_ftoe_{s}_{j}", (s * 0.30 + j * 0.05, -0.745, 0.57), 0.026, mp, scale=(1, 0.4, 1), parent=root, segments=10, rings=6)
    _panda_face(root, 0.0, -0.42, 0.86, 0.36, mw, mb, name=name)
    sphere(name + "_tail", (0, 0.30, 0.28), 0.11, mw, parent=root, segments=16, rings=10)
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
                    arm_raise=0.0, parent=None, cap=True, accent_mat=None, skirt=False, apron=False,
                    long_hair=False):
    """Stylized low-poly figure with tapered torso, articulated limbs, neck, hair/cap, collar and optional apron.
    pose: 'stand' | 'sit'. arm_raise: 0..1. No facial features (silhouette style)."""
    root = empty(name, loc, parent=parent)
    s = height / 1.68
    root.scale = (s, s, s); root.rotation_euler = (0, 0, rot_z)
    bm = body_mat or mat("fig_coat_dark", '#2d3a4a', rough=0.78, noise_bump=0.05, noise_scale=30)
    hm = head_mat or mat("fig_skin", '#d6a27e', rough=0.68)
    am = accent_mat or mat("fig_accent", '#b53a2a', rough=0.72)
    hair = mat("fig_hair", '#1a1716', rough=0.82)
    shoe = mat("fig_shoe", '#1b1b1e', rough=0.65)
    if pose == 'sit':
        loft(name + "_hips", [(0.46, 0.195, 0.145, 0, 0.0), (0.58, 0.215, 0.16, 0, 0.0), (0.68, 0.195, 0.14, 0, 0.0)], bm, segments=20, parent=root)
        loft(name + "_torso", [(0.62, 0.195, 0.14, 0, 0.0), (0.82, 0.185, 0.13, 0, 0.0), (1.04, 0.225, 0.148, 0, -0.01), (1.22, 0.248, 0.14, 0, -0.01), (1.30, 0.10, 0.09, 0, 0.0)], bm, segments=22, parent=root)
        for sd in (-1, 1):
            hip = (sd * 0.11, 0.0, 0.58); knee = (sd * 0.13, -0.40, 0.56); ankle = (sd * 0.13, -0.44, 0.12)
            tube(f"{name}_thigh_{sd}", [hip, ((hip[0] + knee[0]) / 2, -0.2, 0.585), knee], 0.095, bm, radii=[1.1, 1.02, 0.92], bevel_res=3, parent=root)
            tube(f"{name}_shin_{sd}", [knee, ((knee[0] + ankle[0]) / 2, -0.455, 0.33), ankle], 0.078, bm, radii=[0.95, 0.88, 0.72], bevel_res=3, parent=root)
            cube(f"{name}_shoe_{sd}", (sd * 0.13, -0.51, 0.055), (0.145, 0.28, 0.10), shoe, bevel=0.04, parent=root)
        head_z = 1.42
        for sd in (-1, 1):
            if arm_raise > 0:
                elbow = (sd * 0.33, -0.14, 1.02 + 0.22 * arm_raise); hand = (sd * 0.21, -0.46, 1.02 + 0.5 * arm_raise)
            else:
                elbow = (sd * 0.31, -0.16, 0.90); hand = (sd * 0.19, -0.46, 0.80)
            sh = (sd * 0.24, -0.01, 1.20)
            tube(f"{name}_arm_{sd}", [sh, ((sh[0] + elbow[0]) / 2, (sh[1] + elbow[1]) / 2, (sh[2] + elbow[2]) / 2), elbow, ((elbow[0] + hand[0]) / 2, (elbow[1] + hand[1]) / 2, (elbow[2] + hand[2]) / 2), hand], 0.068, bm, radii=[1.1, 1.0, 0.92, 0.86, 0.78], bevel_res=3, parent=root)
            sphere(f"{name}_shoulder_{sd}", sh, 0.082, bm, parent=root, segments=16, rings=10)
            sphere(f"{name}_hand_{sd}", hand, 0.058, hm, parent=root, segments=14, rings=10)
    else:
        for sd in (-1, 1):
            hip = (sd * 0.105, 0.0, 0.88); knee = (sd * 0.11, -0.025, 0.50); ankle = (sd * 0.105, 0.0, 0.10)
            tube(f"{name}_leg_{sd}", [hip, ((hip[0] + knee[0]) / 2, 0.0, 0.69), knee, ((knee[0] + ankle[0]) / 2, -0.015, 0.30), ankle], 0.088, bm, radii=[1.18, 1.05, 0.92, 0.82, 0.70], bevel_res=3, parent=root)
            cube(f"{name}_shoe_{sd}", (sd * 0.105, -0.055, 0.05), (0.14, 0.28, 0.10), shoe, bevel=0.04, parent=root)
        if skirt:
            loft(name + "_skirt", [(0.34, 0.36, 0.30, 0, 0.0), (0.60, 0.30, 0.25, 0, 0.0), (0.90, 0.215, 0.16, 0, 0.0)], am, segments=24, parent=root)
        loft(name + "_torso", [(0.84, 0.205, 0.145, 0, 0.0), (0.98, 0.185, 0.13, 0, 0.0), (1.18, 0.225, 0.148, 0, -0.005), (1.36, 0.25, 0.142, 0, -0.005), (1.45, 0.10, 0.09, 0, 0.0)], bm, segments=22, parent=root)
        head_z = 1.60
        for sd in (-1, 1):
            sh = (sd * 0.245, 0.0, 1.35)
            if arm_raise > 0:
                elbow = (sd * 0.36, -0.08, 1.24 + 0.14 * arm_raise); hand = (sd * 0.22, -0.34, 1.24 + 0.5 * arm_raise)
            else:
                elbow = (sd * 0.30, -0.02, 1.10); hand = (sd * 0.285, -0.10, 0.83)
            tube(f"{name}_arm_{sd}", [sh, ((sh[0] + elbow[0]) / 2, (sh[1] + elbow[1]) / 2, (sh[2] + elbow[2]) / 2), elbow, ((elbow[0] + hand[0]) / 2, (elbow[1] + hand[1]) / 2 - 0.015, (elbow[2] + hand[2]) / 2), hand], 0.072, bm, radii=[1.12, 1.0, 0.92, 0.85, 0.76], bevel_res=3, parent=root)
            sphere(f"{name}_shoulder_{sd}", sh, 0.088, bm, parent=root, segments=16, rings=10)
            sphere(f"{name}_hand_{sd}", hand, 0.058, hm, parent=root, segments=14, rings=10)
    # neck & head
    cyl(name + "_neck", (0, 0.0, head_z - 0.155), 0.062, 0.10, hm, vertices=14, parent=root)
    sphere(name + "_head", (0, -0.012, head_z), 0.135, hm, scale=(0.92, 1.0, 1.08), parent=root, segments=24, rings=16)
    for sd in (-1, 1):
        sphere(f"{name}_ear_{sd}", (sd * 0.128, 0.0, head_z - 0.005), 0.032, hm, scale=(0.6, 1.0, 1.15), parent=root, segments=12, rings=8)
    sphere(name + "_hair", (0, 0.035, head_z + 0.035), 0.143, hair, scale=(1.0, 1.0, 0.94), parent=root, segments=22, rings=14)
    if long_hair:
        tube(name + "_ponytail", [(0, 0.12, head_z + 0.03), (0, 0.17, head_z - 0.12), (0, 0.16, head_z - 0.30)], 0.06, hair, radii=[1.0, 0.85, 0.45], bevel_res=3, parent=root)
    if cap:
        cyl(name + "_cap", (0, 0.012, head_z + 0.125), 0.148, 0.085, am, vertices=22, parent=root, bevel=0.035)
        cube(name + "_brim", (0, -0.165, head_z + 0.105), (0.25, 0.19, 0.028), am, bevel=0.02, rot=(0.08, 0, 0), parent=root)
    collar_z = 1.45 if pose != 'sit' else 1.29
    torus(name + "_collar", (0, -0.005, collar_z), 0.095, 0.032, am, rot=(0.12, 0, 0), major_segments=24, minor_segments=8, parent=root)
    if apron:
        cube(name + "_apron", (0, -0.145 if pose != 'sit' else -0.135, 1.02 if pose != 'sit' else 0.90), (0.30, 0.035, 0.62 if pose != 'sit' else 0.52), am, bevel=0.03, rot=(0.03, 0, 0), parent=root)
    return root

def bamboo_chair(name, loc, rot_z=0.0, mat_bamboo=None, mat_seat=None, parent=None):
    """Sichuan bamboo armchair: splayed legs, slatted seat, curved back with slats and armrests."""
    root = empty(name, loc, parent=parent); root.rotation_euler = (0, 0, rot_z)
    bm = mat_bamboo or mat("bamboo_chair", '#c69a54', rough=0.45, coat=0.25, noise_bump=0.08, noise_scale=18.0)
    sm = mat_seat or mat("bamboo_seat", '#b8894a', rough=0.5, noise_bump=0.1, noise_scale=20.0)
    node_m = mat("bamboo_chair_node", '#8e6a34', rough=0.55)
    seat_z = 0.44; hw = 0.22; hd = 0.21
    # legs (slightly splayed)
    for sx in (-1, 1):
        for sy in (-1, 1):
            top = (sx * hw, sy * hd, seat_z)
            bot = (sx * (hw + 0.035), sy * (hd + 0.035), 0.0)
            tube(f"{name}_leg_{sx}_{sy}", [bot, top], 0.024, bm, spline='POLY', bevel_res=2, parent=root)
            cyl(f"{name}_legnode_{sx}_{sy}", (bot[0] * 0.45 + top[0] * 0.55, bot[1] * 0.45 + top[1] * 0.55, seat_z * 0.45), 0.031, 0.03, node_m, vertices=8, parent=root)
    # seat frame rails
    for sy in (-1, 1):
        tube(f"{name}_rail_fb_{sy}", [(-hw, sy * hd, seat_z - 0.02), (hw, sy * hd, seat_z - 0.02)], 0.024, bm, spline='POLY', bevel_res=2, parent=root)
    for sx in (-1, 1):
        tube(f"{name}_rail_lr_{sx}", [(sx * hw, -hd, seat_z - 0.02), (sx * hw, hd, seat_z - 0.02)], 0.024, bm, spline='POLY', bevel_res=2, parent=root)
        tube(f"{name}_stretcher_{sx}", [(sx * (hw + 0.02), -hd * 0.92, 0.16), (sx * (hw + 0.02), hd * 0.92, 0.16)], 0.018, bm, spline='POLY', bevel_res=2, parent=root)
    tube(f"{name}_stretcher_b", [(-hw * 0.92, hd + 0.02, 0.18), (hw * 0.92, hd + 0.02, 0.18)], 0.018, bm, spline='POLY', bevel_res=2, parent=root)
    # seat slats
    for k in range(7):
        y = -hd + 0.035 + k * (2 * hd - 0.07) / 6
        tube(f"{name}_slat_{k}", [(-hw, y, seat_z), (hw, y, seat_z)], 0.016, sm, spline='POLY', bevel_res=2, parent=root)
    # back posts curving slightly backward + top rail
    for sx in (-1, 1):
        pts = [(sx * hw, hd, seat_z), (sx * hw, hd + 0.04, 0.68), (sx * hw, hd + 0.09, 0.90), (sx * hw, hd + 0.12, 1.02)]
        tube(f"{name}_backpost_{sx}", pts, 0.024, bm, bevel_res=2, parent=root)
    tube(f"{name}_toprail", [(-hw, hd + 0.12, 1.02), (0, hd + 0.135, 1.045), (hw, hd + 0.12, 1.02)], 0.03, bm, bevel_res=2, parent=root)
    for k in range(3):
        z = 0.62 + k * 0.13; yb = hd + 0.035 + k * 0.028
        tube(f"{name}_backslat_{k}", [(-hw, yb, z), (hw, yb, z)], 0.016, sm, spline='POLY', bevel_res=2, parent=root)
    # armrests + front posts
    for sx in (-1, 1):
        tube(f"{name}_armrest_{sx}", [(sx * hw, hd + 0.04, 0.72), (sx * hw, 0.02, 0.70), (sx * hw, -hd * 0.95, 0.66)], 0.022, bm, bevel_res=2, parent=root)
        tube(f"{name}_armpost_{sx}", [(sx * hw, -hd * 0.95, seat_z - 0.02), (sx * hw, -hd * 0.95, 0.66)], 0.02, bm, spline='POLY', bevel_res=2, parent=root)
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
