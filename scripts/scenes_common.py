# -*- coding: utf-8 -*-
"""Shared scene-level helpers: mountains, cloud banks, sun bird motif, finalize."""
import bpy, math, random
from mathutils import Vector
import cd_lib as L
from cd_lib import mat, emission_mat, ico, sphere, empty, tube, mesh_obj, cube, plane, cone, cyl

TAU = 2 * math.pi

def mountain_peak(name, loc, radius, height, mat_rock, mat_snow=None, seed=0, snowline=0.52,
                  scale=(1.0, 1.0, 1.0), rot_z=0.0, segments=28, levels=10, jag=0.22, peak_shift=0.12,
                  snow_slope=0.62, smooth_shade=True, parent=None):
    """Rugged stylized mountain: concave profile, multi-frequency buttresses/gullies, broken ridgeline."""
    rng = random.Random(seed)
    ph1, ph2, ph3, ph4 = [rng.uniform(0, TAU) for _ in range(4)]
    ridge_n = rng.choice([3, 4, 5])
    sx, sy = peak_shift * radius * math.cos(ph1), peak_shift * radius * math.sin(ph1)
    verts, faces, face_levels = [], [], []
    for j in range(levels + 1):
        t = j / levels
        rr = radius * ((1 - t) ** 0.88)
        z = height * (t ** 1.22)
        for i in range(segments):
            a = TAU * i / segments
            mod = 1.0 + jag * (
                0.46 * math.sin(ridge_n * a + ph1 + 1.9 * t)
                + 0.26 * math.sin(2 * ridge_n * a + ph2 - 2.4 * t)
                + 0.16 * math.sin(7 * a + ph3 + 3.2 * t)
                + 0.10 * math.sin(13 * a + ph4 - 4.5 * t)
            )
            mod *= 1.0 + 0.055 * rng.uniform(-1, 1) * (1 - 0.4 * t)
            r = rr * mod
            x = sx * t + math.cos(a) * r
            y = sy * t + math.sin(a) * r
            zz = z + height * (0.075 * math.sin(3 * a + ph2 + 1.1 * t) + 0.04 * math.sin(5 * a + ph4 - 2.0 * t)) * t * (1 - 0.55 * t)
            zz += rng.uniform(-0.012, 0.012) * height * (1 - t * 0.5)
            verts.append((x, y, zz))
    for j in range(levels):
        for i in range(segments):
            ni = (i + 1) % segments
            a = j * segments + i; b = j * segments + ni; c = (j + 1) * segments + ni; d = (j + 1) * segments + i
            faces.append((a, b, c, d))
            face_levels.append((j + 0.5) / levels)
    top = len(verts)
    verts.append((sx, sy, height * 1.02))
    for i in range(segments):
        ni = (i + 1) % segments
        faces.append((levels * segments + i, levels * segments + ni, top))
        face_levels.append(1.0)
    verts.append((0, 0, -height * 0.05))
    bot = len(verts) - 1
    for i in range(segments):
        ni = (i + 1) % segments
        faces.append((ni, i, bot))
        face_levels.append(0.0)
    mats = [mat_rock] + ([mat_snow] if mat_snow is not None else [])
    obj = mesh_obj(name, verts, faces, mats, loc=loc, rot=(0, 0, rot_z), smooth_shade=smooth_shade, parent=parent)
    obj.scale = scale
    if mat_snow is not None:
        rng2 = random.Random(seed + 99)
        for p, lv in zip(obj.data.polygons, face_levels):
            c = p.center
            nz = p.normal.z
            local_z = c.z / max(1e-6, height)
            sl = snowline + 0.10 * math.sin(c.x * 1.7 / max(radius, 1e-3) * 6.0 + seed) + 0.05 * rng2.uniform(-1, 1)
            if local_z > sl and (nz > snow_slope * 0.35 or local_z > sl + 0.16):
                p.material_index = 1
            else:
                p.material_index = 0
    return obj

def cloud_bank(name, loc, width, depth, height, count, mat_cloud, seed=0, puff_r=(2.0, 4.5),
               flat_bottom=True, parent=None, puffs=3):
    """Layered stylized cloud sea built from multi-puff cumulus clusters (softer, more organic silhouettes)."""
    rng = random.Random(seed)
    root = empty(name, loc, parent=parent)
    for i in range(count):
        u = rng.uniform(-1, 1); v = rng.uniform(-1, 1)
        r = rng.uniform(*puff_r)
        x = u * width * 0.5; y = v * depth * 0.5
        z = rng.uniform(0.0, height) * (0.5 + 0.5 * (1 - abs(u))) if not flat_bottom else rng.uniform(0.1, height) * 0.55
        n = puffs if rng.random() < 0.62 else max(1, puffs - 1)
        for k in range(n):
            rr = r * (1.0 if k == 0 else rng.uniform(0.55, 0.92))
            ox = 0.0 if k == 0 else rng.uniform(-1.0, 1.0) * r * 0.95
            oy = 0.0 if k == 0 else rng.uniform(-0.55, 0.55) * r * 0.85
            oz = 0.0 if k == 0 else rng.uniform(0.08, 0.5) * r
            ico(f"{name}_{i}_{k}", (x + ox, y + oy, z + oz), rr, mat_cloud, subdiv=3,
                scale=(rng.uniform(1.25, 1.9), rng.uniform(1.0, 1.5), rng.uniform(0.48, 0.72)), parent=root)
    return root

def soft_cloud_mat(name, color='#f1d8c8', emit=0.25, rough=1.0):
    return mat(name, color, rough=rough, emission=color, emit_strength=emit, spec=0.05)

def sun_bird_motif(root, gold, index, radius=0.56, scale=1.0):
    """One stylized Sun Bird motif in the XY plane, clockwise around the disc."""
    a = index * math.pi / 2 + 0.0
    bx, by = math.cos(a) * radius, math.sin(a) * radius
    g = empty(f"sunbird_{index}", (bx, by, 0.055), parent=root)
    g.rotation_euler = (0, 0, a - math.pi / 2)
    g.scale = (scale, scale, scale)
    r = 0.028 * scale
    def st(name, pts, rr, radii=None):
        pts3 = [(p[0], p[1], 0.06) if len(p) == 2 else p for p in pts]
        tube(name, pts3, rr, gold, bevel_res=3, radii=radii, parent=g)
    # body + long neck + beak
    st(f"sb{index}_body", [(-0.20, -0.02), (-0.10, -0.065), (0.02, -0.055), (0.11, -0.015), (0.15, 0.04)], r * 1.15, radii=[0.5, 1.0, 1.15, 0.95, 0.65])
    st(f"sb{index}_head", [(0.13, 0.035), (0.18, 0.075), (0.225, 0.065), (0.265, 0.025)], r * 0.9, radii=[0.9, 1.0, 0.8, 0.3])
    # upper wing (swept back and up)
    st(f"sb{index}_wing_u", [(-0.02, -0.01), (-0.015, 0.09), (-0.06, 0.16), (-0.135, 0.195), (-0.20, 0.185)], r * 1.05, radii=[0.8, 1.0, 0.9, 0.65, 0.25])
    # lower wing
    st(f"sb{index}_wing_l", [(-0.01, -0.03), (-0.035, -0.10), (-0.095, -0.155), (-0.175, -0.165)], r * 0.95, radii=[0.8, 1.0, 0.8, 0.25])
    # tail feathers
    st(f"sb{index}_tail1", [(-0.18, -0.02), (-0.25, -0.075), (-0.31, -0.065)], r * 0.8, radii=[0.9, 0.75, 0.25])
    st(f"sb{index}_tail2", [(-0.19, -0.005), (-0.27, 0.015), (-0.33, 0.045)], r * 0.75, radii=[0.9, 0.7, 0.25])
    # small crest
    st(f"sb{index}_crest", [(0.16, 0.06), (0.14, 0.105), (0.105, 0.125)], r * 0.55, radii=[0.9, 0.7, 0.25])
    return g

def finalize_scene(shot, preview=False, exposure=0.0, samples=None, glare=True, dispersion=0.01):
    scene = L.setup_render(shot, preview=preview, samples=samples, exposure=exposure, glare=glare, dispersion=dispersion)
    return scene


def trees_on_peak(name, loc, R, H, n, mats, seed=0, scale=(1.0, 1.0), tree_h=(0.8, 1.9), spread=0.88, zmin=0.18):
    """Stylized layered conifers placed on the approximate slope profile of a mountain_peak."""
    import random
    rng = random.Random(seed)
    px, py, pz = loc
    sx, sy = scale
    out = []
    for i in range(n):
        r = (rng.random() ** 0.65) * R * spread
        a = rng.uniform(0, TAU)
        t = 1.0 - (r / R) ** 1.22
        if t < zmin or t > 0.93:
            continue
        z = pz + H * t
        x = px + math.cos(a) * r * sx
        y = py + math.sin(a) * r * sy
        h = rng.uniform(*tree_h)
        m = rng.choice(mats)
        tiers = 3 if h > 1.15 else 2
        for k in range(tiers):
            frac = (k + 0.6) / tiers
            rr = h * (0.27 - 0.065 * k)
            ob = cone(f"{name}_{i}_{k}", (x, y, z + h * (0.12 + 0.74 * frac)), rr, h * 0.46, m, vertices=8)
            out.append(ob)
    return out

def snow_mountain_mat(name, rock='#3b566e', snow='#f3f0ec', snowline=0.46, noise_scale=3.0, noise_amt=0.22,
                      rock_rough=0.84, snow_rough=0.5, emission=0.08):
    """Single procedural snow mountain material: organic noisy snowline, rock strata tint and two-scale bump."""
    m = mat(name, rock, rough=0.8, unique=True)
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = noise_scale
    noise.inputs['Detail'].default_value = 7.0
    noise.inputs['Roughness'].default_value = 0.64
    nt.links.new(tc.outputs['Generated'], noise.inputs['Vector'])
    # second finer noise for ridge streaks / snow fingers
    noise2 = nt.nodes.new('ShaderNodeTexNoise')
    noise2.inputs['Scale'].default_value = noise_scale * 4.2
    noise2.inputs['Detail'].default_value = 6.0
    noise2.inputs['Roughness'].default_value = 0.6
    nt.links.new(tc.outputs['Generated'], noise2.inputs['Vector'])
    mixn = nt.nodes.new('ShaderNodeMath'); mixn.operation = 'ADD'
    nt.links.new(noise.outputs['Fac'], mixn.inputs[0])
    mul2 = nt.nodes.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; mul2.inputs[1].default_value = 0.35
    nt.links.new(noise2.outputs['Fac'], mul2.inputs[0])
    nt.links.new(mul2.outputs[0], mixn.inputs[1])
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = 0.675
    nt.links.new(mixn.outputs[0], sub.inputs[0])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = noise_amt * 1.35
    nt.links.new(sub.outputs[0], mul.inputs[0])
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'
    nt.links.new(sep.outputs['Z'], add.inputs[0]); nt.links.new(mul.outputs[0], add.inputs[1])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position = max(0.0, snowline - 0.05); els[0].color = L.col(rock)
    els[1].position = min(1.0, snowline + 0.09); els[1].color = L.col(snow)
    mid = els.new(snowline); mid.color = L.col(L.mixc(rock, snow, 0.42))
    nt.links.new(add.outputs[0], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(ramp.outputs['Color'], bw.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 1.0
    mr.inputs['To Min'].default_value = rock_rough; mr.inputs['To Max'].default_value = snow_rough
    nt.links.new(bw.outputs[0], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], bsdf.inputs['Roughness'])
    if emission > 0:
        nt.links.new(ramp.outputs['Color'], bsdf.inputs['Emission Color']); bsdf.inputs['Emission Strength'].default_value = emission
    # two-scale bump for crisp rock facets and snow drifts
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.42; bump.inputs['Distance'].default_value = 0.9
    nt.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    bump2 = nt.nodes.new('ShaderNodeBump'); bump2.inputs['Strength'].default_value = 0.28; bump2.inputs['Distance'].default_value = 0.35
    nt.links.new(noise2.outputs['Fac'], bump2.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bump2.inputs['Normal'])
    nt.links.new(bump2.outputs['Normal'], bsdf.inputs['Normal'])
    return m

