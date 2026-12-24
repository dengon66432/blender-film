# -*- coding: utf-8 -*-
"""Shared scene-level helpers: mountains, cloud banks, sun bird motif, finalize."""
import bpy, math, random
from mathutils import Vector
import cd_lib as L
from cd_lib import mat, emission_mat, ico, sphere, empty, tube, mesh_obj, cube, plane, cone, cyl

TAU = 2 * math.pi

# ----------------------------------------------------------------------------- heightfield noise helpers
_MTN_NORM = {}

def _hash2(ix, iy, seed):
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return (n & 0xFFFFFF) / 16777215.0

def _vnoise(x, y, seed):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    ux = fx * fx * (3 - 2 * fx); uy = fy * fy * (3 - 2 * fy)
    a = _hash2(ix, iy, seed); b = _hash2(ix + 1, iy, seed)
    c = _hash2(ix, iy + 1, seed); d = _hash2(ix + 1, iy + 1, seed)
    return a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy

def _fbm(x, y, seed, octaves=5, lac=2.03, gain=0.5):
    amp, f, s, n = 0.5, 1.0, 0.0, 0.0
    for o in range(octaves):
        s += amp * _vnoise(x * f + o * 17.3, y * f - o * 9.1, seed + o * 131)
        n += amp; amp *= gain; f *= lac
    return s / n

def _ridged(x, y, seed, octaves=4, lac=2.1, gain=0.52):
    amp, f, s, n = 0.5, 1.0, 0.0, 0.0
    for o in range(octaves):
        v = _vnoise(x * f + o * 31.7, y * f + o * 11.9, seed + o * 197)
        v = 1.0 - abs(2.0 * v - 1.0)
        s += amp * v * v
        n += amp; amp *= gain; f *= lac
    return s / n

def _mtn_raw(u, v, seed, jag, peak_shift):
    """Raw heightfield value (0..~1.1) at normalized local coords (u,v); 0 outside the mountain footprint."""
    rng = random.Random(seed)
    ph1, ph2, ph3, ph4 = [rng.uniform(0, TAU) for _ in range(4)]
    # peak offset
    px, py = peak_shift * math.cos(ph4), peak_shift * math.sin(ph4)
    du, dv = u - px, v - py
    dist = math.hypot(du, dv)
    th = math.atan2(dv, du)
    # irregular star-shaped footprint
    Rth = 1.0 + 0.20 * math.sin(3 * th + ph1) + 0.13 * math.sin(5 * th + ph2) + 0.07 * math.sin(9 * th + ph3)
    rn = dist / max(0.35, Rth)
    if rn >= 1.0:
        return 0.0
    base = (1.0 - rn) ** 1.42
    # domain-warped ridged multifractal -> spurs, gullies and secondary summits
    wx = u + 0.20 * (_fbm(u * 1.5 + 5.2, v * 1.5 - 3.1, seed + 7, 3) - 0.5)
    wy = v + 0.20 * (_fbm(u * 1.5 - 2.4, v * 1.5 + 6.7, seed + 11, 3) - 0.5)
    spur = _ridged(wx * 2.25 + 3.3, wy * 2.25 - 1.7, seed + 31, 4)
    spur2 = _ridged(wx * 4.8 - 2.1, wy * 4.8 + 4.4, seed + 47, 3)
    sm = min(1.15, 0.52 + 1.15 * jag)
    shape = (1.0 - 0.48 * sm) + 0.62 * sm * (0.70 * spur + 0.30 * spur2)
    asym = 0.86 + 0.28 * _fbm(u * 0.9 + 1.7, v * 0.9 + 2.3, seed + 53, 3)
    h = base * shape * asym
    # multi-scale detail (larger on jagged peaks), masked by footprint
    h += base * 0.075 * (1.0 + 1.6 * jag) * (_fbm(wx * 5.2 + 0.7, wy * 5.2 - 0.4, seed + 71, 4) - 0.5)
    h += base * 0.022 * (1.0 + 1.2 * jag) * (_fbm(u * 12.0, v * 12.0, seed + 97, 3) - 0.5)
    # gentle erosion benches / cliff bands along height
    h -= base * 0.028 * (1.0 + 2.0 * jag) * math.sin(h * 21.0 + 0.6 * math.sin(u * 6.0 + ph2))
    return max(0.0, h)

def _mtn_norm(seed, jag, peak_shift):
    key = (int(seed), round(float(jag), 3), round(float(peak_shift), 3))
    if key not in _MTN_NORM:
        mx = 1e-6
        for j in range(-14, 15):
            for i in range(-14, 15):
                mx = max(mx, _mtn_raw(i / 13.0, j / 13.0, seed, jag, peak_shift))
        _MTN_NORM[key] = mx
    return _MTN_NORM[key]

def mtn_eval(u, v, seed=0, jag=0.3, peak_shift=0.12):
    """Normalized height (0..~1.05) at local coords (u,v) in units of the peak radius."""
    h = _mtn_raw(u, v, seed, jag, peak_shift)
    if h <= 0.0:
        return 0.0
    return min(1.06, h / _mtn_norm(seed, jag, peak_shift))


def mountain_peak(name, loc, radius, height, mat_rock, mat_snow=None, seed=0, snowline=0.52,
                  scale=(1.0, 1.0, 1.0), rot_z=0.0, segments=28, levels=10, jag=0.22, peak_shift=0.12,
                  snow_slope=0.62, smooth_shade=True, parent=None, grid=None):
    """Heightfield mountain built on a 2D grid: irregular footprint, domain-warped ridged multifractal spurs,
    secondary summits, erosion benches and a solid base skirt. `segments` drives grid resolution."""
    n = grid or max(30, min(96, int(segments * 1.6)))
    ext = 1.3
    verts, faces, face_levels, hs = [], [], [], []
    for j in range(n + 1):
        v = (-ext + 2 * ext * j / n)
        for i in range(n + 1):
            u = (-ext + 2 * ext * i / n)
            h = mtn_eval(u, v, seed, jag, peak_shift)
            z = height * h
            if i == 0 or j == 0 or i == n or j == n:
                z = -0.06 * height
            verts.append((u * radius, v * radius, z))
            hs.append(h)
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i; b = a + 1; c = a + n + 2; d = a + n + 1
            faces.append((a, b, c, d))
            face_levels.append((hs[a] + hs[b] + hs[c] + hs[d]) * 0.25)
    mats = [mat_rock] + ([mat_snow] if mat_snow is not None else [])
    obj = mesh_obj(name, verts, faces, mats, loc=loc, rot=(0, 0, rot_z), smooth_shade=smooth_shade, parent=parent)
    obj.scale = scale
    if mat_snow is not None:
        rng2 = random.Random(seed + 99)
        for p, lv in zip(obj.data.polygons, face_levels):
            c = p.center
            nz = p.normal.z
            local_z = lv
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


def trees_on_peak(name, loc, R, H, n, mats, seed=0, scale=(1.0, 1.0), tree_h=(0.8, 1.9), spread=0.88, zmin=0.18,
                  mtn_seed=None, jag=0.3, peak_shift=0.12):
    """Layered conifers sampled on the actual heightfield of the matching mountain_peak."""
    rng = random.Random(seed)
    px, py, pz = loc
    sx, sy = scale
    ms = seed if mtn_seed is None else mtn_seed
    out = []
    tries = 0
    placed = 0
    while placed < n and tries < n * 14:
        tries += 1
        u = rng.uniform(-spread, spread)
        v = rng.uniform(-spread, spread)
        h = mtn_eval(u, v, ms, jag, peak_shift)
        if h < zmin or h > 0.80:
            continue
        x = px + u * R * sx
        y = py + v * R * sy
        z = pz + H * h
        th = rng.uniform(*tree_h)
        m = rng.choice(mats)
        tiers = 3 if th > 1.15 else 2
        for k in range(tiers):
            frac = (k + 0.6) / tiers
            rr = th * (0.27 - 0.065 * k)
            ob = cone(f"{name}_{placed}_{k}", (x, y, z - 0.06 * th + th * (0.12 + 0.74 * frac)), rr, th * 0.46, m, vertices=8)
            out.append(ob)
        placed += 1
    return out

def _strata_core(m, rock_cols, freq=11.0, warp=3.0, noise_scale=2.2, rough=0.86, bump=0.45,
                 emission=0.0, snow=None, snowline=0.58, noise_amt=0.26, snow_rough=0.5,
                 snow_slope_lo=0.10, snow_slope_hi=0.72, strata_mix=1.0, base_col=None):
    """Shared node builder: wavy sedimentary rock strata + mottled noise + optional slope-aware snow cover."""
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = noise_scale
    n1.inputs['Detail'].default_value = 6.0; n1.inputs['Roughness'].default_value = 0.62
    nt.links.new(tc.outputs['Generated'], n1.inputs['Vector'])
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = noise_scale * 5.0
    n2.inputs['Detail'].default_value = 6.0; n2.inputs['Roughness'].default_value = 0.6
    nt.links.new(tc.outputs['Generated'], n2.inputs['Vector'])
    # tilted, distorted horizontal strata bands
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0.10, 0.16, 0.0)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    wave = nt.nodes.new('ShaderNodeTexWave'); wave.wave_type = 'BANDS'; wave.bands_direction = 'Z'; wave.wave_profile = 'SIN'
    wave.inputs['Scale'].default_value = freq
    wave.inputs['Distortion'].default_value = warp
    wave.inputs['Detail'].default_value = 2.0; wave.inputs['Detail Scale'].default_value = 0.7; wave.inputs['Detail Roughness'].default_value = 0.55
    nt.links.new(mp.outputs['Vector'], wave.inputs['Vector'])
    # rock colour ramp (multi-stop strata palette)
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'EASE'
    els = ramp.color_ramp.elements
    els[0].position = 0.0; els[0].color = L.col(rock_cols[0])
    els[1].position = 1.0; els[1].color = L.col(rock_cols[-1])
    for k in range(1, len(rock_cols) - 1):
        e = els.new(k / (len(rock_cols) - 1)); e.color = L.col(rock_cols[k])
    nt.links.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    # mottled brightness from fine noise
    cr2 = nt.nodes.new('ShaderNodeValToRGB')
    cr2.color_ramp.elements[0].position = 0.28; cr2.color_ramp.elements[0].color = (0.60, 0.60, 0.60, 1)
    cr2.color_ramp.elements[1].position = 0.82; cr2.color_ramp.elements[1].color = (1.16, 1.16, 1.16, 1)
    nt.links.new(n2.outputs['Fac'], cr2.inputs['Fac'])
    # patchy outcrop mask: strata bands show through in patches, the rest is the base rock tone
    mixm = nt.nodes.new('ShaderNodeMixRGB'); mixm.blend_type = 'MULTIPLY'; mixm.inputs['Fac'].default_value = 0.55
    if strata_mix < 0.999:
        pm = nt.nodes.new('ShaderNodeMapRange'); pm.interpolation_type = 'SMOOTHSTEP'
        pm.inputs['From Min'].default_value = 0.40; pm.inputs['From Max'].default_value = 0.64
        pm.inputs['To Min'].default_value = 0.0; pm.inputs['To Max'].default_value = 1.0
        nt.links.new(n1.outputs['Fac'], pm.inputs['Value'])
        pm2 = nt.nodes.new('ShaderNodeMath'); pm2.operation = 'MULTIPLY'; pm2.inputs[1].default_value = strata_mix
        nt.links.new(pm.outputs[0], pm2.inputs[0])
        base_ramp = nt.nodes.new('ShaderNodeValToRGB')
        b0 = base_col or rock_cols[len(rock_cols) // 2]
        base_ramp.color_ramp.elements[0].position = 0.0; base_ramp.color_ramp.elements[0].color = L.col(L.mixc(b0, '#0a1410', 0.18))
        base_ramp.color_ramp.elements[1].position = 1.0; base_ramp.color_ramp.elements[1].color = L.col(L.mixc(b0, '#d8dcc8', 0.14))
        nt.links.new(n2.outputs['Fac'], base_ramp.inputs['Fac'])
        smix = nt.nodes.new('ShaderNodeMixRGB'); smix.blend_type = 'MIX'
        nt.links.new(pm2.outputs[0], smix.inputs['Fac'])
        nt.links.new(base_ramp.outputs['Color'], smix.inputs['Color1'])
        nt.links.new(ramp.outputs['Color'], smix.inputs['Color2'])
        nt.links.new(smix.outputs['Color'], mixm.inputs['Color1'])
    else:
        nt.links.new(ramp.outputs['Color'], mixm.inputs['Color1'])
    nt.links.new(cr2.outputs['Color'], mixm.inputs['Color2'])
    rock_out = mixm.outputs['Color']
    smask = None
    if snow is not None:
        sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = 0.5
        nt.links.new(n1.outputs['Fac'], sub.inputs[0])
        mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = noise_amt * 1.8
        nt.links.new(sub.outputs[0], mul.inputs[0])
        add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'
        nt.links.new(sep.outputs['Z'], add.inputs[0]); nt.links.new(mul.outputs[0], add.inputs[1])
        mz = nt.nodes.new('ShaderNodeMapRange'); mz.interpolation_type = 'SMOOTHSTEP'
        mz.inputs['From Min'].default_value = snowline - 0.07; mz.inputs['From Max'].default_value = snowline + 0.10
        mz.inputs['To Min'].default_value = 0.0; mz.inputs['To Max'].default_value = 1.0
        nt.links.new(add.outputs[0], mz.inputs['Value'])
        geo = nt.nodes.new('ShaderNodeNewGeometry'); nsep = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(geo.outputs['Normal'], nsep.inputs[0])
        msl = nt.nodes.new('ShaderNodeMapRange'); msl.interpolation_type = 'SMOOTHSTEP'
        msl.inputs['From Min'].default_value = snow_slope_lo; msl.inputs['From Max'].default_value = snow_slope_hi
        msl.inputs['To Min'].default_value = 0.32; msl.inputs['To Max'].default_value = 1.0
        nt.links.new(nsep.outputs['Z'], msl.inputs['Value'])
        smask = nt.nodes.new('ShaderNodeMath'); smask.operation = 'MULTIPLY'
        nt.links.new(mz.outputs[0], smask.inputs[0]); nt.links.new(msl.outputs[0], smask.inputs[1])
        # snow drift shading
        sn = nt.nodes.new('ShaderNodeMixRGB'); sn.blend_type = 'MIX'
        sn.inputs['Color1'].default_value = L.col(L.mixc(snow, '#93a8c4', 0.28)); sn.inputs['Color2'].default_value = L.col(snow)
        nt.links.new(n2.outputs['Fac'], sn.inputs['Fac'])
        mixc = nt.nodes.new('ShaderNodeMixRGB'); mixc.blend_type = 'MIX'
        nt.links.new(smask.outputs[0], mixc.inputs['Fac']); nt.links.new(rock_out, mixc.inputs['Color1']); nt.links.new(sn.outputs['Color'], mixc.inputs['Color2'])
        col_out = mixc.outputs['Color']
        rr = nt.nodes.new('ShaderNodeMapRange')
        rr.inputs['To Min'].default_value = rough; rr.inputs['To Max'].default_value = snow_rough
        nt.links.new(smask.outputs[0], rr.inputs['Value']); nt.links.new(rr.outputs[0], bsdf.inputs['Roughness'])
    else:
        col_out = rock_out
        bsdf.inputs['Roughness'].default_value = rough
    nt.links.new(col_out, bsdf.inputs['Base Color'])
    if emission > 0:
        nt.links.new(col_out, bsdf.inputs['Emission Color']); bsdf.inputs['Emission Strength'].default_value = emission
    # bump: strata relief + fine grain, damped where snow covers the rock
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; m1.inputs[1].default_value = 0.65
    nt.links.new(wave.outputs['Fac'], m1.inputs[0])
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = 0.35
    nt.links.new(n1.outputs['Fac'], m2.inputs[0])
    hb = nt.nodes.new('ShaderNodeMath'); hb.operation = 'ADD'
    nt.links.new(m1.outputs[0], hb.inputs[0]); nt.links.new(m2.outputs[0], hb.inputs[1])
    b1 = nt.nodes.new('ShaderNodeBump'); b1.inputs['Distance'].default_value = 0.8
    nt.links.new(hb.outputs[0], b1.inputs['Height'])
    b2 = nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = 0.25; b2.inputs['Distance'].default_value = 0.3
    nt.links.new(n2.outputs['Fac'], b2.inputs['Height']); nt.links.new(b1.outputs['Normal'], b2.inputs['Normal'])
    nt.links.new(b2.outputs['Normal'], bsdf.inputs['Normal'])
    if smask is not None:
        bs = nt.nodes.new('ShaderNodeMapRange')
        bs.inputs['To Min'].default_value = bump; bs.inputs['To Max'].default_value = bump * 0.32
        nt.links.new(smask.outputs[0], bs.inputs['Value']); nt.links.new(bs.outputs[0], b1.inputs['Strength'])
    else:
        b1.inputs['Strength'].default_value = bump

def strata_rock_mat(name, colors, freq=11.0, warp=3.0, rough=0.88, bump=0.45, noise_scale=2.2, emission=0.0,
                    strata_mix=1.0, base_col=None):
    """Rock material with wavy sedimentary strata bands (patchy outcrops when strata_mix<1), mottled noise and strata bump."""
    m = mat(name, colors[len(colors) // 2], rough=rough, unique=True)
    _strata_core(m, colors, freq=freq, warp=warp, noise_scale=noise_scale, rough=rough, bump=bump, emission=emission,
                 strata_mix=strata_mix, base_col=base_col)
    return m

def snow_mountain_mat(name, rock='#3b566e', snow='#f3f0ec', snowline=0.46, noise_scale=3.0, noise_amt=0.22,
                      rock_rough=0.84, snow_rough=0.5, emission=0.08, strata_freq=11.0, strata_warp=3.0, strata_mix=0.88):
    """Snow mountain material: layered sedimentary rock bands at the base, slope- and noise-aware snow cover above,
    with strata relief bump that softens under snow."""
    dark = L.mixc(rock, '#0a1420', 0.26)
    pale = L.mixc(rock, '#d2dae2', 0.12)
    warm = L.mixc(rock, '#c8b49a', 0.17)
    cols = [dark, pale, rock, warm, L.mixc(rock, '#0a1420', 0.14)]
    m = mat(name, rock, rough=rock_rough, unique=True)
    _strata_core(m, cols, freq=strata_freq, warp=strata_warp, noise_scale=noise_scale, rough=rock_rough, bump=0.46,
                 emission=emission, snow=snow, snowline=snowline, noise_amt=noise_amt, snow_rough=snow_rough,
                 strata_mix=strata_mix)
    return m
