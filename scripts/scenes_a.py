# -*- coding: utf-8 -*-
"""Scene builders S01–S08 for 《成都 · 烟火与雪山》."""
import bpy, math, random
from mathutils import Vector
import cd_lib as L
import cd_assets as A
import scenes_common as C
from cd_lib import (mat, emission_mat, cube, sphere, ico, cyl, cone, torus, plane, tube, mesh_obj,
                    empty, text3d, soft_alpha_mat, water_mat, sun_light, area_light, point_light,
                    spot_light, add_camera, camera_path, sf, key_loc, key_rot, key_scale,
                    key_hide, animate_drift, set_interp, HANDLE)
TAU = 2 * math.pi

# ============================================================================= S01 晨雾天府
def build_S01(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#ffd08a'), (0.16, '#ff9e63'), (0.34, '#b87870'), (0.52, '#54758a'), (0.75, '#274964'), (1.0, '#112b46')], strength=0.9)
    # sun disc + key light
    sun_disc = sphere('SunDisc', (-42, 212, 47), 14, emission_mat('sun_disc', '#ffcf88', 16.0), scale=(1, 1, 1), segments=24, rings=12)
    sun = sun_light('KeySun', (-60, 120, 52), (0, 10, 20), energy=5.5, color='#ffbc76', angle=0.07)
    area_light('SkyFill', (40, -70, 60), (0, 15, 25), energy=30000, color='#7fb5d8', size=80, size_y=50, shape='RECTANGLE', shadow=False)
    area_light('TowerRim', (35, 10, 70), (4, 22, 45), energy=18000, color='#ffd2a0', size=20, size_y=20, shape='DISK', shadow=False)
    # river + city ground
    river = plane('River', (0, -66, -1.2), 420, 140, water_mat('dawn_river', deep='#103444', foam='#f0b68c', rough=0.10, bump=0.55, scale=0.22))
    ground = plane('CityGround', (0, 88, -0.6), 420, 176, mat('city_ground', '#1b2a33', rough=0.85))
    cube('Embankment', (0, 0, 0.2), (360, 3.2, 2.2), mat('embankment', '#2a3940', rough=0.8, noise_bump=0.2), bevel=0.3)
    # materials
    facades = [
        mat('bld_glass_teal', '#1d3d52', rough=0.16, metal=0.55, coat=0.35),
        mat('bld_glass_blue', '#284b66', rough=0.14, metal=0.6, coat=0.35),
        mat('bld_concrete_warm', '#a3897a', rough=0.6),
        mat('bld_concrete_cool', '#7e9099', rough=0.65),
        mat('bld_dark', '#24313b', rough=0.3, metal=0.35),
        mat('bld_rose', '#b47f72', rough=0.55),
    ]
    win_lit = emission_mat('win_warm_s01', '#ffc27a', 2.5)
    win_lit2 = emission_mat('win_cool_s01', '#a9d4f2', 1.7)
    win_dim = emission_mat('win_dim_s01', '#ffae5c', 1.1)
    win_dark = mat('win_dark_s01', '#13232f', rough=0.18, metal=0.4)
    rng = random.Random(11)
    bcount = 0
    rows = [(2, 6, 13), (11, 9, 20), (22, 13, 28), (35, 18, 40), (50, 22, 48), (68, 22, 52), (90, 22, 48), (116, 18, 42), (145, 16, 38)]
    for row_i, (y, hmin, hmax) in enumerate(rows):
        x = -72 + rng.uniform(-4, 2)
        while x < 74:
            w = rng.uniform(7.5, 13.0); d = rng.uniform(7.0, 12.0)
            if abs(x - 4) < 14 and abs(y - 22) < 18:
                x += 10; continue
            h = rng.uniform(hmin, hmax)
            # keep sightline to 339 clear in front
            if y < 24 and -12 < x < 22:
                h = min(h, rng.uniform(7, 15))
            # add occasional taller landmark
            if row_i >= 4 and rng.random() < 0.16 and abs(x) > 20:
                h *= 1.25
            fm = rng.choice(facades)
            lit = win_lit if rng.random() < 0.78 else win_lit2
            b = A.city_building(f"S01_bld_{bcount}", (x + rng.uniform(-1, 1), y + rng.uniform(-1.5, 1.5), 0),
                                w, d, h, fm, lit, win_dark, cols=max(2, int(w / 2.4)), rows=max(2, int(h / 2.9)),
                                lit_ratio=rng.uniform(0.16, 0.30), seed=100 + bcount, bevel=0.24,
                                roof_detail=(rng.random() < 0.7), rot_z=rng.uniform(-0.12, 0.12),
                                lit_mat2=win_lit2, dim_mat=win_dim)
            # setback crown / rooftop silhouette variation
            style = rng.random()
            if style < 0.28 and h > 22:
                cube(f"S01_bld_{bcount}_step", (0, 0, h + 3.0), (w * 0.58, d * 0.58, 6.0), fm, bevel=0.18, parent=b)
                cube(f"S01_bld_{bcount}_capglow", (0, 0, h + 6.15), (w * 0.6, d * 0.6, 0.35), win_lit if rng.random() < 0.7 else win_lit2, parent=b)
            elif style < 0.5 and h > 18:
                cube(f"S01_bld_{bcount}_crownstrip", (0, 0, h + 0.3), (w * 1.02, d * 1.02, 0.45), win_lit, parent=b)
                cyl(f"S01_bld_{bcount}_spire", (0, 0, h + 4.5), 0.16, 9.0, facades[4], vertices=8, parent=b)
            bcount += 1
            x += w + rng.uniform(2.5, 6.0)
    # 339 tower
    tower = A.tv_tower_339('Tower339', (4, 22, 0), scale=0.32)
    point_light('TowerPodLight', (4, 18, 55), 900, '#ffcf8a', radius=5)
    point_light('TowerBaseLight', (4, 16, 8), 400, '#ffb870', radius=4)
    # mountains
    mrock = C.strata_rock_mat('mountain_dawn', ['#2c4658', '#3e5c72', '#4f7488', '#5e8096', '#3a566c'], freq=3.0, warp=4.0, rough=0.9, bump=0.3, noise_scale=2.0, emission=0.10, strata_mix=0.65, base_col='#4a6e84')
    mrock2 = C.strata_rock_mat('mountain_dawn2', ['#3a566a', '#4c6c82', '#61879a', '#7498aa', '#456277'], freq=2.7, warp=3.8, rough=0.9, bump=0.3, noise_scale=1.8, emission=0.10, strata_mix=0.6, base_col='#5b8096')
    msnow = mat('mountain_dawn_snow', '#e6d6cf', rough=0.8, emission='#d8b6a8', emit_strength=0.22)
    for i, (mx, my, mr, mh, sc) in enumerate([(-95, 205, 68, 62, (1.5, 0.6, 1.0)), (-35, 218, 62, 78, (1.4, 0.6, 1.0)), (30, 215, 64, 66, (1.5, 0.6, 1.0)), (95, 208, 62, 70, (1.5, 0.6, 1.0))]):
        C.mountain_peak(f"S01_mtn_{i}", (mx, my, -2), mr, mh, mrock if i % 2 == 0 else mrock2, mat_snow=msnow, seed=30 + i, scale=sc, jag=0.18, levels=8, segments=24, snowline=0.72)
    # low cloud band at mountain feet to soften hard bases
    cm2 = C.soft_cloud_mat('cloud_dawn_low', '#f2c6a8', emit=0.6)
    C.cloud_bank('S01_mtnclouds', (-10, 178, 0), 280, 20, 12, 22, cm2, seed=13, puff_r=(7, 13))
    # clouds & mist
    cm = C.soft_cloud_mat('cloud_dawn', '#edc0a2', emit=0.5)
    C.cloud_bank('S01_farclouds', (0, 150, 4), 260, 36, 20, 18, cm, seed=5, puff_r=(6, 13))
    C.cloud_bank('S01_midclouds', (-24, 78, 3), 130, 22, 14, 10, cm, seed=8, puff_r=(5, 10))
    # mist cards drifting (soft oval cards, warm/cool layers)
    mist_specs = [
        (-8, -6, 8, 170, 22, '#e4c8b4', 0.34, 1.3, 0.28, 0.2),
        (-34, 20, 10, 190, 24, '#f0c9a8', 0.34, 1.2, 0.22, 1.1),
        (24, 38, 10, 170, 24, '#e6c3a8', 0.32, 1.4, 0.2, 2.0),
        (-12, 58, 12, 210, 26, '#efc8a6', 0.36, 1.1, 0.18, 0.8),
        (16, 88, 12, 240, 26, '#ecc4a0', 0.32, 1.0, 0.16, 2.6),
        (0, 124, 10, 270, 24, '#edc9a4', 0.30, 0.8, 0.14, 1.7),
        (36, 6, 16, 120, 12, '#cbd6d9', 0.20, 1.8, 0.3, 3.1),
    ]
    for i, (x, y, z, sx, sy, colr, op, ns, cycles, ph) in enumerate(mist_specs):
        m = L.mist_card(f"S01_mist_{i}", (x, y, z), sx, sy, colr, opacity=op, emit=1.05, noise_scale=ns, axis='Y')
        # slow drift with two keyed endpoints (Bezier)
        base = Vector((x, y, z))
        for k in range(3):
            t = k / 2.0
            lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            m.location = base + Vector((math.sin(t * math.pi * 2 * cycles + ph) * 5.0, 0, 0))
            m.keyframe_insert('location', frame=sf(lf))
        set_interp(m, 'BEZIER', 'AUTO_CLAMPED')
    # birds
    bird_m = mat('bird_silhouette', '#1a222a', rough=0.8)
    def make_bird(name, x, y, z, size=1.0, phase=0.0, speed=1.0):
        root = empty(name, (x, y, z))
        # two wings as triangles in XZ plane
        verts = [(-0.05, 0, 0), (0, 0.02, 0), (-0.38, 0, 0.10), (-0.02, 0, 0), (0.38, 0, 0.10), (0.05, 0, 0)]
        faces = [(0, 1, 2), (3, 4, 5)]
        w = mesh_obj(name + "_wings", [(v[0] * size, v[1] * size, v[2] * size) for v in verts], faces, bird_m, parent=root)
        sphere(name + "_body", (0, 0, 0), 0.045 * size, bird_m, scale=(0.7, 1.8, 0.6), parent=root, segments=8, rings=6)
        for k in range(3):
            lf = -HANDLE + (k / 2.0) * (shot['n'] - 1 + 2 * HANDLE)
            px = x + speed * (lf / shot['n'] - 0.5) * 46.0 + math.sin(lf * 0.11 + phase) * 1.4
            pz = z + math.sin(lf * 0.17 + phase) * 1.3 + (lf / shot['n'] - 0.5) * 5.0
            root.location = (px, y, pz)
            root.keyframe_insert('location', frame=sf(lf))
        set_interp(root, 'BEZIER', 'AUTO_CLAMPED')
        return root
    for i in range(9):
        make_bird(f"S01_bird_{i}", -24 + rng.uniform(-5, 5), 9 + rng.uniform(-3, 3), 66 + rng.uniform(-7, 9),
                  size=rng.uniform(0.8, 1.3), phase=rng.uniform(0, 6), speed=rng.uniform(0.85, 1.2))
    # extra birds near horizon
    for i in range(5):
        make_bird(f"S01_bird_far_{i}", -40 + rng.uniform(-8, 8), 50 + rng.uniform(-5, 5), 50 + rng.uniform(-5, 6),
                  size=rng.uniform(1.2, 1.8), phase=rng.uniform(0, 6), speed=rng.uniform(0.7, 1.0))
    # warm glints along river bank (small emissive spheres)
    glint_m = emission_mat('river_glint', '#ffcf8a', 7.0)
    for i in range(28):
        x = rng.uniform(-55, 55); y = rng.uniform(-16, -2)
        sphere(f"S01_glint_{i}", (x, y, 0.8), rng.uniform(0.08, 0.16), glint_m, segments=8, rings=6)
    # --- riverside promenade: trees, lamps and small boats (foreground life)
    trunk_m = mat('s01_tree_trunk', '#3a2a20', rough=0.85)
    leaf_dark = mat('s01_tree_leaf', '#25443a', rough=0.7, sss=0.05)
    leaf_warm = mat('s01_tree_leaf2', '#3a5a40', rough=0.7, sss=0.05)
    lamp_m = emission_mat('s01_lamp', '#ffd08a', 8.0)
    for i in range(18):
        tx = -60 + i * 6.6 + rng.uniform(-1.2, 1.2)
        th = rng.uniform(4.2, 6.4)
        A.simple_tree(f'S01_banktree_{i}', (tx, -4.2 + rng.uniform(-0.8, 0.8), 1.25), height=th, canopy_radius=rng.uniform(1.5, 2.2), mat_leaf=(leaf_dark if i % 2 else leaf_warm), seed=900 + i, canopy_n=5)
    for i in range(9):
        lx = -56 + i * 13.0
        cyl(f'S01_lamppost_{i}', (lx, -1.6, 3.4), 0.09, 4.2, mat('s01_post', '#1d2a30', rough=0.5, metal=0.4), vertices=8)
        sphere(f'S01_lamp_{i}', (lx, -1.6, 5.65), 0.28, lamp_m, segments=12, rings=8)
    for i, (bx, by, br) in enumerate([(-38, -34, 0.0), (-12, -26, 0.3), (16, -40, -0.2), (34, -24, 0.15)]):
        b = empty(f'S01_boat_{i}', (bx, by, -1.15)); b.rotation_euler = (0, 0, br)
        cube(f'S01_boat_hull_{i}', (0, 0, 0.35), (5.2, 1.6, 0.7), mat('s01_hull', '#3a2a22', rough=0.6), bevel=0.25, parent=b)
        cube(f'S01_boat_cabin_{i}', (0.4, 0, 1.05), (2.4, 1.2, 0.9), mat('s01_cabin', '#5a4030', rough=0.6), bevel=0.12, parent=b)
        cube(f'S01_boat_glow_{i}', (0.4, -0.62, 1.1), (1.8, 0.05, 0.42), emission_mat('s01_boat_glow', '#ffbe6a', 4.0), parent=b)
        sphere(f'S01_boat_lantern_{i}', (-1.9, 0, 1.25), 0.18, emission_mat('s01_boat_lantern', '#ff5a3a', 6.0), parent=b, segments=10, rings=8)
    # camera
    cam = add_camera('S01_Cam', lens=24, dof=True, fstop=6.3)
    tgt = empty('S01_Target', (-7, 15, 52))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (-54, -102, 42), (-7, 15, 52), 24),
        (10, (-53.5, -101, 41.5), (-7, 15, 52), 24),
        (58, (-36, -88, 33.0), (-7, 15, 52), 24),
        (110, (-21, -75, 24.5), (-7, 15, 53), 24),
        (119, (-20.5, -74.3, 24.0), (-7, 15, 53), 24),
    ], shot['n'])
    C.finalize_scene(shot, preview=preview, exposure=0.3)
    return scene

# ============================================================================= S02 太阳神鸟
def build_S02(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#2a160a'), (0.35, '#160c07'), (1.0, '#050405')], strength=0.5)
    gold = mat('sunbird_gold', '#ffc24a', rough=0.25, metal=1.0, noise_bump=0.055, noise_scale=24.0, coat=0.25)
    gold_dark = mat('sunbird_gold_dark', '#8a5a18', rough=0.38, metal=0.9, noise_bump=0.15, noise_scale=22.0)
    base = mat('sunbird_disc_base', '#2b1a09', rough=0.45, metal=0.75, noise_bump=0.2, noise_scale=18.0)
    rim_gold = mat('sunbird_rim', '#ffd36a', rough=0.22, metal=1.0, coat=0.3)
    # tilt + spin hierarchy; disc in local XY plane facing +Z -> rotated X=90 to face -Y
    tilt = empty('DiscTilt', (0, 0, 0.02)); tilt.rotation_euler = (math.radians(80), 0, math.radians(-6))
    spin = empty('DiscSpin', (0, 0, 0), parent=tilt)
    R = 0.72
    # base plate: slightly domed disc via lathe-like cylinder
    cyl('SunDiscBase', (0, 0, 0), R, 0.035, base, vertices=64, parent=spin, bevel=0.012)
    cyl('SunDiscInner', (0, 0, 0.022), R * 0.93, 0.022, mat('sunbird_inner', '#1c1006', rough=0.5, metal=0.6), vertices=64, parent=spin, bevel=0.01)
    # rings
    torus('RingOuter', (0, 0, 0.04), R * 0.955, 0.036, rim_gold, major_segments=72, minor_segments=10, parent=spin)
    torus('RingInnerOuter', (0, 0, 0.04), R * 0.86, 0.017, gold, major_segments=64, minor_segments=8, parent=spin)
    torus('RingSun', (0, 0, 0.04), R * 0.66, 0.022, rim_gold, major_segments=56, minor_segments=8, parent=spin)
    torus('RingCenter', (0, 0, 0.04), R * 0.15, 0.018, gold, major_segments=32, minor_segments=8, parent=spin)
    # 12 swirling sun rays
    for k in range(12):
        a = k * TAU / 12
        pts = []
        radii = [0.35, 1.0, 0.95, 0.75, 0.3]
        for j in range(5):
            t = j / 4.0
            r = R * (0.19 + 0.43 * t)
            ang = a + 0.68 * (t ** 1.25)
            pts.append((math.cos(ang) * r, math.sin(ang) * r, 0.05 + 0.015 * t))
        tube(f"SunRay_{k}", pts, 0.052, gold, bevel_res=3, radii=radii, parent=spin)
        # small flame tip / dot
        ang = a + 0.68
        sphere(f"SunRayTip_{k}", (math.cos(ang) * R * 0.64, math.sin(ang) * R * 0.64, 0.055), 0.022, rim_gold, scale=(1.6, 0.8, 0.4), rot=(0, 0, ang + math.pi / 2), parent=spin, segments=12, rings=8)
    # center boss
    sphere('SunCenter', (0, 0, 0.055), R * 0.115, rim_gold, scale=(1, 1, 0.42), parent=spin, segments=28, rings=12)
    # 4 birds
    for k in range(4):
        C.sun_bird_motif(spin, gold, k, radius=R * 0.76, scale=1.18)
    # 4 small cloud scrolls between birds on outer ring
    for k in range(4):
        a0 = k * math.pi / 2 + math.pi / 4 - 0.16
        pts = [(math.cos(a0 + t * 0.32) * R * 0.915, math.sin(a0 + t * 0.32) * R * 0.915, 0.05 + 0.012 * math.sin(t * math.pi)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        tube(f"CloudScroll_{k}", pts, 0.024, gold, bevel_res=2, radii=[0.5, 0.9, 1.0, 0.8, 0.4], parent=spin)
    # dark circular halo plane behind disc
    halo_m = mat('halo_back', '#0b0705', rough=1.0)
    sphere('BackdropHalo', (0, 2.8, 0), 6.0, halo_m, scale=(1, 0.1, 1), segments=32, rings=12)
    # gold dust particles in 3D
    rng = random.Random(21)
    dust_m = emission_mat('gold_dust', '#ffc45a', 7.0)
    dust_m2 = emission_mat('gold_dust_soft', '#ffd98a', 3.0)
    dust_root = empty('DustRoot', (0, 0, 0))
    for i in range(130):
        r = rng.uniform(0.85, 3.1); a = rng.uniform(0, TAU)
        x = math.cos(a) * r * 1.15; y = rng.uniform(-1.9, 0.15); z = rng.uniform(-1.35, 1.35)
        rad = rng.uniform(0.0035, 0.010)
        sphere(f"Dust_{i}", (x, y, z), rad, dust_m if i % 3 else dust_m2, parent=dust_root, segments=8, rings=6)
    # bokeh spheres behind the disc only
    for i in range(20):
        x = rng.uniform(-2.8, 2.8); z = rng.uniform(-1.6, 1.6); y = rng.uniform(1.0, 3.0)
        sphere(f"Bokeh_{i}", (x, y, z), rng.uniform(0.03, 0.065), dust_m2, parent=dust_root, segments=12, rings=8)
    # animate spin, dust drift, spotlight target sweep
    spin.rotation_euler = (0, 0, 0); spin.keyframe_insert('rotation_euler', frame=sf(-HANDLE))
    spin.keyframe_insert('rotation_euler', frame=sf(0))
    spin.rotation_euler = (0, 0, math.radians(12)); spin.keyframe_insert('rotation_euler', frame=sf(10))
    spin.rotation_euler = (0, 0, math.radians(38)); spin.keyframe_insert('rotation_euler', frame=sf(shot['n'] - 10))
    spin.rotation_euler = (0, 0, math.radians(42)); spin.keyframe_insert('rotation_euler', frame=sf(shot['n'] - 1 + HANDLE))
    set_interp(spin, 'BEZIER', 'AUTO_CLAMPED')
    dust_root.location = (0, 0, 0); dust_root.keyframe_insert('location', frame=sf(-HANDLE))
    dust_root.location = (0, 0, 0.12); dust_root.keyframe_insert('location', frame=sf(0))
    dust_root.location = (0, 0, 0.42); dust_root.keyframe_insert('location', frame=sf(shot['n'] - 1 + HANDLE))
    dust_root.rotation_euler = (0, 0, 0); dust_root.keyframe_insert('rotation_euler', frame=sf(0))
    dust_root.rotation_euler = (0, 0, 0.22); dust_root.keyframe_insert('rotation_euler', frame=sf(shot['n'] - 1 + HANDLE))
    set_interp(dust_root, 'BEZIER', 'AUTO_CLAMPED')
    # lights
    key = spot_light('KeyBeam', (2.6, -4.5, 3.6), (0, 0, 0.1), energy=1500, color='#ffe1a6', size=26, blend=0.5, radius=0.2)
    key_tgt = bpy.data.objects.get('KeyBeam_tgt')
    if key_tgt:
        key_tgt.location = (-1.2, 0, 0.5); key_tgt.keyframe_insert('location', frame=sf(0))
        key_tgt.location = (1.2, 0, -0.45); key_tgt.keyframe_insert('location', frame=sf(shot['n'] - 1))
        set_interp(key_tgt, 'BEZIER', 'AUTO_CLAMPED')
    area_light('RimWarm', (2.5, 2.6, 2.4), (0, 0, 0), energy=450, color='#ff9d45', size=3.0, shadow=False)
    area_light('FillCool', (-3.5, -2.0, -1.5), (0, 0, 0), energy=120, color='#6a9fd0', size=4.0, shadow=False)
    # camera
    cam = add_camera('S02_Cam', lens=90, dof=True, fstop=4.0, focus=None)
    tgt = empty('S02_Target', (0, 0, 0.06))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (-0.62, -6.8, 0.95), (0, 0, 0.04), 90),
        (10, (-0.58, -6.72, 0.9), (0, 0, 0.04), 90),
        (56, (0.32, -5.85, 0.56), (0, 0, 0.04), 90),
        (86, (0.86, -5.35, 0.4), (0, 0, 0.04), 90),
        (95, (0.9, -5.3, 0.38), (0, 0, 0.04), 90),
    ], shot['n'])
    C.finalize_scene(shot, preview=preview, exposure=0.35)
    return scene

# ============================================================================= S03 武侯红墙
def build_S03(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#e8c39c'), (0.28, '#8fa5ab'), (0.6, '#3f6278'), (1.0, '#1a3448')], strength=0.55)
    # materials
    red = mat('wuhou_red_wall', '#b0271f', rough=0.62, noise_bump=0.18, noise_scale=5.0, coat=0.08)
    red_dark = mat('wuhou_red_dark', '#7d1a16', rough=0.7, noise_bump=0.12, noise_scale=6.0)
    tile = mat('wuhou_tile', '#253a3f', rough=0.62, noise_bump=0.18, noise_scale=12.0, coat=0.2)
    ridge_m = mat('wuhou_ridge', '#3a5158', rough=0.5, metal=0.2)
    stone = mat('wuhou_stone', '#4b5558', rough=0.3, noise_bump=0.3, noise_scale=7.0, coat=0.25)
    stone2 = mat('wuhou_stone2', '#3d474a', rough=0.26, noise_bump=0.3, noise_scale=7.0, coat=0.3)
    stone3 = mat('wuhou_stone3', '#596266', rough=0.34, noise_bump=0.25, noise_scale=7.0, coat=0.2)
    white = mat('wuhou_white_wall', '#d8d0bd', rough=0.75, noise_bump=0.15, noise_scale=4.0)
    wood = mat('wuhou_wood', '#4b2a1c', rough=0.55, noise_bump=0.15, noise_scale=8.0)
    gold = mat('wuhou_gold', '#e2ad4a', rough=0.3, metal=0.85)
    # ground base + stone slabs
    plane('S03_GroundBase', (0, 4, -0.05), 10, 32, mat('wuhou_ground_dark', '#2d3538', rough=0.5, noise_bump=0.2))
    rng = random.Random(31)
    for row in range(34):
        y = -10.5 + row * 0.72
        for col in range(5):
            x = -2.95 + col * 1.08
            if x > 2.0:
                continue
            m = rng.choice([stone, stone, stone2, stone3])
            cube(f"S03_slab_{row}_{col}", (x + rng.uniform(-0.03, 0.03), y + rng.uniform(-0.02, 0.02), 0.02 + rng.uniform(-0.012, 0.012)),
                 (1.02, 0.66, 0.08), m, bevel=0.025, rot=(0, 0, rng.uniform(-0.015, 0.015)))
    # puddles
    puddle_m = mat('wuhou_puddle', '#2a3e45', rough=0.035, metal=0.35, coat=0.8)
    for i, (px, py, sx, sy) in enumerate([(0.3, -2.2, 1.6, 0.8), (-0.8, 1.8, 1.3, 0.6), (0.8, 6.0, 1.4, 0.7), (0.0, 10.5, 1.7, 0.8)]):
        pd = cyl(f"S03_puddle_{i}", (px, py, 0.075), 1.0, 0.01, puddle_m, vertices=32)
        pd.scale = (sx, sy, 1.0)
    # right red wall (long, receding)
    cube('S03_RightWall', (2.35, 4.0, 1.75), (0.5, 29.0, 3.3), red, bevel=0.04)
    cube('S03_RightWallBase', (2.05, 4.0, 0.22), (0.12, 29.0, 0.44), mat('wuhou_plinth', '#4d4f4c', rough=0.6, noise_bump=0.2))
    # subtle pilaster strips
    for k in range(10):
        y = -9.5 + k * 3.0
        cube(f'S03_wall_pilaster_{k}', (2.085, y, 1.8), (0.04, 0.16, 3.1), red_dark)
    A.chinese_roof('S03_WallRoof', (2.35, 4.0, 3.42), 29.2, 1.35, 0.42, tile, ridge_m, rot_z=math.pi / 2, upturn=0.22, thickness=0.09, ribs=0)
    # left low wall + traditional building behind
    cube('S03_LeftLowWall', (-3.15, 3.5, 0.95), (0.36, 27.0, 1.9), white, bevel=0.04)
    cube('S03_LeftLowWallCap', (-3.15, 3.5, 1.95), (0.62, 27.2, 0.14), tile, bevel=0.04)
    cube('S03_HallBody', (-7.6, 7.0, 2.1), (5.2, 15.0, 4.2), white, bevel=0.05)
    cube('S03_HallBeam', (-4.95, 7.0, 3.95), (0.16, 15.2, 0.35), wood, bevel=0.03)
    for k in range(7):
        cyl(f'S03_HallColumn_{k}', (-4.9, 0.2 + k * 2.25, 1.9), 0.12, 3.8, wood, vertices=14, bevel=0.02)
    A.chinese_roof('S03_HallRoof', (-6.3, 7.0, 4.25), 16.2, 5.4, 1.55, tile, ridge_m, rot_z=math.pi / 2, upturn=0.85, thickness=0.12, ribs=6)
    # gate at far end with lanterns
    cube('S03_GateWallL', (-2.65, 15.6, 1.8), (2.7, 0.55, 3.6), red, bevel=0.04)
    cube('S03_GateWallR', (2.65, 15.6, 1.8), (2.7, 0.55, 3.6), red, bevel=0.04)
    cube('S03_GateLintel', (0, 15.6, 3.2), (2.8, 0.55, 0.8), red_dark, bevel=0.04)
    A.chinese_roof('S03_GateRoof', (0, 15.6, 3.62), 5.8, 1.55, 0.85, tile, ridge_m, rot_z=0.0, upturn=0.7, thickness=0.11, ribs=6)
    # gate columns + glowing garden beyond gate
    for sx in (-1.32, 1.32):
        cyl(f'S03_GateColumn_{sx}', (sx, 15.0, 1.55), 0.16, 3.1, wood, vertices=16, bevel=0.03)
        cube(f'S03_GateColumnBase_{sx}', (sx, 15.0, 0.18), (0.46, 0.46, 0.36), mat('wuhou_plinth', '#4d4f4c', rough=0.6), bevel=0.05)
    plane('S03_BeyondGlow', (0, 19.0, 1.5), 3.6, 4.0, emission_mat('beyond_glow', '#ffb45c', 1.05), rot=(math.pi / 2, 0, 0))
    # moon gate silhouette and bamboo in the sunlit garden beyond
    gtree = mat('wuhou_garden_tree', '#1f4a36', rough=0.7, emission='#163a2a', emit_strength=0.25)
    torus('S03_MoonGate', (0.1, 17.4, 1.55), 1.12, 0.13, mat('moon_gate_stone', '#2b3b3c', rough=0.6), rot=(math.pi / 2, 0, 0), major_segments=48, minor_segments=10)
    torus('S03_MoonGateInner', (0.1, 17.3, 1.55), 1.02, 0.035, mat('moon_gate_rim', '#b78b4e', rough=0.45, metal=0.4), rot=(math.pi / 2, 0, 0), major_segments=48, minor_segments=8)
    for i, (bx, by, bh, sd) in enumerate([(-1.15, 17.0, 4.2, 81), (1.25, 17.2, 4.6, 82)]):
        A.bamboo_stalk(f'S03_garden_bamboo{i}', (bx, by, 0), height=bh, radius=0.045, seed=sd, mat_stalk=mat('garden_stalk', '#3e6a35', rough=0.5), mat_leaf=gtree, nodes=False, clusters=3, lean=0.25)
    # lanterns
    lantern_glow = mat('S03_lantern_glow', '#b81812', rough=0.35, emission='#d81a0c', emit_strength=0.45, coat=0.3, unique=True)
    l1 = A.lantern('S03_LanternL', (-1.0, 15.0, 2.45), radius=0.30, emit=1.8, light_energy=0, body_mat=lantern_glow)
    l2 = A.lantern('S03_LanternR', (1.0, 15.0, 2.45), radius=0.30, emit=1.8, light_energy=0, body_mat=lantern_glow)
    for l in (l1, l2):
        l.rotation_euler = (0, 0, 0)
    pl1 = point_light('S03_GateLightL', (-1.0, 14.4, 2.35), 20, '#ff5a2a', radius=0.35)
    pl2 = point_light('S03_GateLightR', (1.0, 14.4, 2.35), 20, '#ff5a2a', radius=0.35)
    for ob, vals in ((pl1.data, [(0, 3), (60, 5), (82, 55), (90, 45), (95, 50)]), (pl2.data, [(0, 3), (60, 5), (82, 55), (90, 45), (95, 50)])):
        for lf, en in vals:
            ob.energy = en; ob.keyframe_insert('energy', frame=sf(lf))
    m = lantern_glow
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    for lf, st in [(0, 0.35), (60, 0.45), (82, 1.9), (90, 1.6), (95, 1.75)]:
        bsdf.inputs['Emission Strength'].default_value = st
        bsdf.inputs['Emission Strength'].keyframe_insert('default_value', frame=sf(lf))
    # frontal plaque 武侯祠 above gate
    cube('S03_PlaqueBoard', (0, 15.26, 3.15), (2.55, 0.10, 0.72), wood, bevel=0.05)
    for zz in (2.82, 3.48):
        cube(f'S03_PlaqueBorderH_{zz}', (0, 15.20, zz), (2.62, 0.05, 0.055), gold, bevel=0.018)
    for xx in (-1.28, 1.28):
        cube(f'S03_PlaqueBorderV_{xx}', (xx, 15.20, 3.15), (0.055, 0.05, 0.72), gold, bevel=0.018)
    text3d('S03_PlaqueText', '武侯祠', (0, 15.185, 3.15), 0.47, mat('plaque_gold', '#f0bf5e', rough=0.3, metal=0.75, emission='#d99a36', emit_strength=0.45), font=L.FONT_SERIF_BLACK, extrude=0.02, align='CENTER', valign='CENTER', rot=(math.pi / 2, 0, 0), spacing=1.22)
    L.mist_card('S03_GateMist', (0, 16.6, 1.4), 3.2, 3.4, '#ffe2c2', opacity=0.30, emit=1.2, noise_scale=2.4, axis='Y')
    # bamboo left + some behind wall
    stalk_m = mat('wuhou_bamboo_stalk', '#6f9a3d', rough=0.4, coat=0.2)
    leaf_m = mat('wuhou_bamboo_leaf', '#3f8038', rough=0.5, sss=0.15)
    leaf_m2 = mat('wuhou_bamboo_leaf2', '#6a9c3e', rough=0.5, sss=0.15)
    for k in range(16):
        x = rng.uniform(-4.6, -2.4); y = rng.uniform(-5.5, 14.5)
        h = rng.uniform(6.0, 8.8)
        A.bamboo_stalk(f'S03_bamboo_{k}', (x, y, 0), height=h, radius=rng.uniform(0.055, 0.08), seed=300 + k,
                       mat_stalk=stalk_m, mat_leaf=leaf_m if k % 2 == 0 else leaf_m2, nodes=True, clusters=5, lean=rng.uniform(0.1, 0.7), rot_z=rng.uniform(0, TAU))
    # overhanging leaves between sun and red wall to cast gobo shadows
    for k in range(10):
        y = rng.uniform(-2, 12); x = rng.uniform(-2.6, -0.6); z = rng.uniform(3.4, 5.6)
        A.leaf_cluster(f'S03_overhang_{k}', (x, y, z), n=9, length=0.62, width=0.12, mat_leaf=leaf_m if k % 2 else leaf_m2, seed=700 + k, droop=0.5, rot=(rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(0, TAU)))
    # fallen leaves
    for k in range(22):
        x = rng.uniform(-2.6, 1.7); y = rng.uniform(-6, 13)
        A.leaf_cluster(f'S03_fallen_{k}', (x, y, 0.085), n=2, length=0.24, width=0.06, mat_leaf=leaf_m2 if k % 3 else mat('wuhou_fallen_leaf', '#b48a3a', rough=0.6), seed=900 + k, droop=0.1, rot=(0, 0, rng.uniform(0, TAU)))
    # dust motes
    dust_m = emission_mat('S03_dust', '#ffe0a8', 4.0)
    for k in range(46):
        x = rng.uniform(-1.5, 1.8); y = rng.uniform(-2, 12); z = rng.uniform(0.7, 3.2)
        sphere(f'S03_mote_{k}', (x, y, z), rng.uniform(0.006, 0.015), dust_m, segments=6, rings=4)
    # mist near gate
    L.mist_card('S03_MistFar', (0, 12.5, 1.4), 8.0, 4.5, '#f2d2b4', opacity=0.28, emit=1.0, noise_scale=1.8, axis='Y')
    L.mist_card('S03_MistNear', (0.2, 6.0, 0.9), 7.0, 2.4, '#e8d0ba', opacity=0.16, emit=0.9, noise_scale=2.2, axis='Y')
    # lights
    sun = sun_light('S03_Sun', (-12, 3.0, 13.0), (2.2, 5.0, 1.6), energy=5.2, color='#ffd196', angle=0.035)
    area_light('S03_FillCool', (3.0, -7.0, 5.0), (0.5, 4, 1.8), energy=260, color='#7fa9c9', size=5, size_y=4, shadow=False)
    area_light('S03_WarmBounce', (0.5, 2.0, 3.0), (1.8, 8, 2.2), energy=120, color='#ffb678', size=2.0, shadow=False)
    # camera
    cam = add_camera('S03_Cam', lens=35, dof=True, fstop=2.8)
    tgt = empty('S03_Target', (0.7, 9.5, 1.75))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (0.0, -6.9, 1.12), (0.65, 9.5, 1.72), 35),
        (10, (0.08, -6.4, 1.15), (0.65, 9.5, 1.75), 35),
        (58, (0.32, -0.9, 1.22), (0.72, 10.5, 1.82), 35),
        (86, (0.44, 3.2, 1.27), (0.75, 11.5, 1.86), 35),
        (95, (0.47, 3.8, 1.29), (0.76, 11.8, 1.88), 35),
    ], shot['n'])
    C.finalize_scene(shot, preview=preview, exposure=0.15)
    return scene

# ============================================================================= S04 川剧变脸
def build_S04(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#251015'), (0.35, '#121a26'), (1.0, '#05070c')], strength=0.45)
    # materials
    robe = mat('opera_robe_red', '#8f1d20', rough=0.5, noise_bump=0.07, noise_scale=14.0, coat=0.15)
    robe_dark = mat('opera_robe_dark', '#2a1218', rough=0.6)
    gold = mat('opera_gold', '#e7b34a', rough=0.26, metal=0.9, coat=0.25)
    gold_cloth = mat('opera_gold_cloth', '#d99a32', rough=0.45, metal=0.35, emission='#a86a18', emit_strength=0.2)
    black = mat('opera_black', '#111114', rough=0.55)
    white_m = mat('opera_white', '#f1ede2', rough=0.35)
    red_m = mat('opera_red', '#c4211f', rough=0.35)
    teal_m = mat('opera_teal', '#1a7f86', rough=0.4)
    blue_flag = mat('opera_flag_blue', '#1f4f9e', rough=0.55, sss=0.1)
    green_flag = mat('opera_flag_green', '#1d6b4c', rough=0.55, sss=0.1)
    red_flag = mat('opera_flag_red', '#b32224', rough=0.55, sss=0.1)
    # performer root
    perf = empty('S04_Performer', (0, 0, 0))
    # robe body
    A.lathe('S04_Robe', (0, 0, 0), [(0.95, 0.0), (0.86, 0.35), (0.68, 0.85), (0.56, 1.25), (0.42, 1.44), (0.22, 1.5)], robe, segments=32, parent=perf)
    sphere('S04_Shoulders', (0, 0.02, 1.45), 0.6, robe, scale=(1.12, 0.62, 0.42), parent=perf)
    # gold robe trim
    torus('S04_HemTrim', (0, 0, 0.06), 0.92, 0.05, gold_cloth, major_segments=40, minor_segments=8, parent=perf, scale=(1, 1, 0.8))
    # cloud collar
    torus('S04_Collar', (0, -0.04, 1.40), 0.42, 0.065, gold_cloth, major_segments=36, minor_segments=8, parent=perf, scale=(1.06, 0.62, 0.40))
    for k in range(8):
        a = TAU * k / 8
        cx, cy, cz = math.cos(a) * 0.46, -0.05 + math.sin(a) * 0.28, 1.42
        sphere(f'S04_collar_orn_{k}', (cx, cy, cz), 0.052, teal_m if k % 2 else gold_cloth, scale=(1.25, 0.55, 0.8), rot=(0, 0, a), parent=perf, segments=14, rings=10)
        sphere(f'S04_collar_bead_{k}', (cx * 1.1, cy * 1.05, cz - 0.09), 0.03, red_m, parent=perf, segments=10, rings=8)
    # yunjian (cloud collar) petals over the shoulders
    for k in range(10):
        a = TAU * k / 10 + math.pi / 10
        px, py = math.cos(a) * 0.46, 0.02 + math.sin(a) * 0.40
        sphere(f'S04_yunjian_{k}', (px, py, 1.57), 0.2, (teal_m if k % 2 else red_m), scale=(0.95, 0.46, 0.11), rot=(0.30 * math.sin(a), -0.30 * math.cos(a), a), parent=perf, segments=20, rings=12)
        sphere(f'S04_yunjian_trim_{k}', (math.cos(a) * 0.46, 0.02 + math.sin(a) * 0.40, 1.62), 0.135, gold_cloth, scale=(0.95, 0.42, 0.08), rot=(0.30 * math.sin(a), -0.30 * math.cos(a), a), parent=perf, segments=18, rings=10)
        sphere(f'S04_yunjian_bead_{k}', (math.cos(a) * 0.66, 0.02 + math.sin(a) * 0.56, 1.48), 0.032, gold_cloth, parent=perf, segments=12, rings=8)
    # draped sleeves with hanging cuffs
    for s in (-1, 1):
        tube(f'S04_sleeve_{s}', [(s * 0.42, 0.0, 1.42), (s * 0.72, -0.04, 1.26), (s * 0.86, -0.12, 1.02), (s * 0.9, -0.2, 0.8)], 0.15, robe, bevel_res=3, radii=[1.2, 1.15, 1.05, 0.85], parent=perf)
        cone(f'S04_cuff_{s}', (s * 0.9, -0.22, 0.64), 0.27, 0.34, robe, vertices=20, rot=(0.22, 0, 0), parent=perf)
        torus(f'S04_sleeve_trim_{s}', (s * 0.9, -0.27, 0.49), 0.26, 0.03, gold_cloth, rot=(math.pi / 2 + 0.22, 0, 0), parent=perf, major_segments=28, minor_segments=6)
    # neck
    cyl('S04_Neck', (0, 0, 1.56), 0.17, 0.24, mat('opera_neck', '#2a1a17', rough=0.7), vertices=18, parent=perf)
    # head root
    head = empty('S04_HeadRoot', (0, -0.02, 1.6), parent=perf)
    head.rotation_euler = (0, 0, 0)
    # base dark head behind masks
    sphere('S04_HeadBase', (0, 0.08, 0.18), 0.29, black, scale=(0.95, 0.75, 1.1), parent=head)
    # masks definitions
    mask_defs = [
        ('blue', 0, 21, '#1f4f9c', '#ffd36a', '#f2efe6', '#d42a22', '#0e1420'),
        ('black', 22, 43, '#191920', '#ffcf5e', '#e8c04a', '#c9201e', '#0b0b0f'),
        ('gold', 44, 63, '#c6922e', '#1a1410', '#f6e6b8', '#b51f1c', '#3a2410'),
        ('green', 64, 77, '#1c6a4b', '#ffd36a', '#f2efe6', '#c9201e', '#0d1f18'),
        ('red', 78, 95, '#c2201e', '#ffd15c', '#f5ead4', '#6e1010', '#5a0f10'),
    ]
    Rx, Rz, Ry = 0.300, 0.382, 0.172
    def _g(x, z, cx, cz, sx, sz):
        return math.exp(-(((x - cx) / sx) ** 2 + ((z - cz) / sz) ** 2))
    def mask_sculpt(x, z):
        d = 0.0
        for s in (-1, 1):
            d -= 0.024 * _g(x, z, s * 0.13, 0.132, 0.105, 0.034)   # brow ridge
            d -= 0.016 * _g(x, z, s * 0.19, -0.028, 0.070, 0.050)   # cheekbone
            d += 0.015 * _g(x, z, s * 0.115, 0.045, 0.070, 0.032)   # eye socket
            d += 0.008 * _g(x, z, s * 0.20, -0.155, 0.048, 0.055)   # cheek hollow
            d -= 0.016 * _g(x, z, s * 0.048, -0.060, 0.030, 0.028)  # nostril wing
        d -= 0.030 * _g(x, z, 0.0, 0.060, 0.034, 0.080)             # nose bridge
        d -= 0.042 * _g(x, z, 0.0, -0.040, 0.042, 0.038)            # nose tip
        d -= 0.014 * _g(x, z, 0.0, -0.300, 0.085, 0.042)            # chin
        d += 0.008 * _g(x, z, 0.0, -0.243, 0.085, 0.016)            # under-lip groove
        d -= 0.009 * _g(x, z, 0.0, -0.186, 0.110, 0.028)            # mouth mound
        d += 0.006 * _g(x, z, 0.0, 0.285, 0.10, 0.035)              # forehead flatten
        return d
    def mask_pt(x, z, off=0.0):
        val = max(0.03, 1.0 - (x / Rx) ** 2 - (z / Rz) ** 2)
        return -Ry * math.sqrt(val) - 0.014 + mask_sculpt(x, z) - off
    def make_mask_plate(nm, base_m, root):
        seg, rings = 44, 30
        verts, faces = [], []
        for j in range(rings + 1):
            phi = math.pi * j / rings
            for i in range(seg):
                th = TAU * i / seg
                x = Rx * math.sin(phi) * math.cos(th)
                y = Ry * math.cos(phi)
                z = Rz * math.sin(phi) * math.sin(th)
                if phi > math.pi * 0.5 + 0.02:
                    fr = min(1.0, max(0.0, (-y) / Ry))
                    y += mask_sculpt(x, z) * fr
                    if z < 0:
                        x *= 1.0 - 0.10 * min(1.0, (-z / Rz) ** 1.2)
                    else:
                        y *= 1.0 - 0.05 * min(1.0, z / Rz)
                verts.append((x, y, z))
        for j in range(rings):
            for i in range(seg):
                ni = (i + 1) % seg
                a = j * seg + i; b = j * seg + ni; c = (j + 1) * seg + ni; d = (j + 1) * seg + i
                faces.append((a, b, c, d))
        return mesh_obj(f'S04_mask_{nm}_plate', verts, faces, base_m, smooth_shade=True, parent=root)
    def opera_lacquer_mat(nm, base_hex, rough=0.21, coat=0.62, coat_rough=0.045):
        m = mat(nm, base_hex, rough=rough, coat=coat, coat_rough=coat_rough, unique=True)
        nt = m.node_tree; bsdf = nt.nodes.get('Principled BSDF')
        lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.15; ramp.color_ramp.elements[0].color = L.col(L.mixc(base_hex, '#ffffff', 0.10))
        ramp.color_ramp.elements[1].position = 0.85; ramp.color_ramp.elements[1].color = L.col(L.mixc(base_hex, '#000000', 0.42))
        nt.links.new(lw.outputs['Facing'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 42.0; n.inputs['Detail'].default_value = 2.0
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.05; b.inputs['Distance'].default_value = 0.04
        nt.links.new(n.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], bsdf.inputs['Normal'])
        return m
    masks = []
    for (nm, a, b, base_c, acc1, acc2, lip_c, dark_c) in mask_defs:
        root = empty(f'S04_mask_{nm}', (0, -0.22, 0.2), parent=head)
        base_m = opera_lacquer_mat(f'mask_{nm}_base', base_c)
        acc1_m = mat(f'mask_{nm}_acc1', acc1, rough=0.20, metal=0.82 if nm in ('blue', 'black', 'green', 'red') else 0.55, coat=0.35, coat_rough=0.08)
        acc2_m = mat(f'mask_{nm}_acc2', acc2, rough=0.32, coat=0.35)
        lip_m = mat(f'mask_{nm}_lip', lip_c, rough=0.2, coat=0.55, coat_rough=0.06)
        dark_m = mat(f'mask_{nm}_dark', dark_c, rough=0.42)
        iris_m = mat(f'mask_{nm}_iris', L.mixc(acc1, '#3a2008', 0.35), rough=0.18, coat=0.5, metal=0.25)
        make_mask_plate(nm, base_m, root)
        # raised gold rim + studs around the mask edge
        rim_pts = [(Rx * 0.975 * math.cos(TAU * i / 48), -0.020, Rz * 0.975 * math.sin(TAU * i / 48)) for i in range(49)]
        tube(f'S04_mask_{nm}_rim', rim_pts, 0.013, acc1_m, bevel_res=2, parent=root)
        for k in range(9):
            t = math.pi * (1.10 + 0.80 * k / 8)
            sphere(f'S04_mask_{nm}_stud_{k}', (Rx * 0.925 * math.cos(t), -0.030, Rz * 0.925 * math.sin(t)), 0.013, acc1_m, parent=root, segments=10, rings=8)
        def mcurve(suffix, pts, rad, material, radii=None):
            p3 = [(x, mask_pt(x, z, 0.010), z) for x, z in pts]
            return tube(f'S04_mask_{nm}_{suffix}', p3, rad, material, bevel_res=3, radii=radii, parent=root)
        # eyes: recessed socket, almond white, iris, pupil, glint, lids and gold eyeliner
        for s in (-1, 1):
            ex, ez = s * 0.118, 0.048
            ey = mask_pt(ex, ez, 0.004)
            sphere(f'S04_mask_{nm}_socket_{s}', (ex, ey, ez), 1.0, dark_m, scale=(0.098, 0.022, 0.050), rot=(0, s * 0.40, 0), parent=root, segments=22, rings=12)
            sphere(f'S04_mask_{nm}_eyewhite_{s}', (ex - s * 0.004, ey - 0.016, ez + 0.001), 1.0, acc2_m, scale=(0.066, 0.014, 0.023), rot=(0, s * 0.40, 0), parent=root, segments=20, rings=12)
            sphere(f'S04_mask_{nm}_iris_{s}', (ex - s * 0.010, ey - 0.028, ez + 0.001), 0.019, iris_m, scale=(1.0, 0.55, 1.0), parent=root, segments=14, rings=10)
            sphere(f'S04_mask_{nm}_pupil_{s}', (ex - s * 0.010, ey - 0.037, ez + 0.001), 0.0105, black, scale=(1.0, 0.55, 1.0), parent=root, segments=12, rings=8)
            sphere(f'S04_mask_{nm}_glint_{s}', (ex - s * 0.019, ey - 0.043, ez + 0.012), 0.0045, white_m, parent=root, segments=8, rings=6)
            mcurve(f'upperlid_{s}', [(s * 0.035, 0.090), (s * 0.075, 0.110), (s * 0.125, 0.114), (s * 0.175, 0.094), (s * 0.205, 0.068)], 0.011, dark_m, radii=[0.4, 0.9, 1.0, 0.85, 0.35])
            mcurve(f'lowerlid_{s}', [(s * 0.055, 0.022), (s * 0.115, 0.008), (s * 0.175, 0.022)], 0.008, acc2_m, radii=[0.4, 0.9, 0.4])
            mcurve(f'eyeliner_{s}', [(s * 0.030, 0.094), (s * 0.075, 0.118), (s * 0.130, 0.123), (s * 0.185, 0.102), (s * 0.226, 0.076)], 0.007, acc1_m, radii=[0.35, 0.85, 1.0, 0.8, 0.3])
            # bold opera brow sweeping upward + fine accent line
            mcurve(f'brow_{s}', [(s * 0.026, 0.146), (s * 0.072, 0.188), (s * 0.142, 0.222), (s * 0.222, 0.238), (s * 0.282, 0.204)], 0.020, acc1_m, radii=[0.5, 1.05, 1.0, 0.78, 0.28])
            mcurve(f'browline_{s}', [(s * 0.050, 0.170), (s * 0.110, 0.206), (s * 0.190, 0.234), (s * 0.262, 0.226)], 0.007, acc2_m, radii=[0.4, 0.9, 0.9, 0.35])
            # cheek cloud swirls + gold dots
            mcurve(f'cheek1_{s}', [(s * 0.155, 0.005), (s * 0.225, -0.030), (s * 0.248, -0.095), (s * 0.205, -0.132), (s * 0.165, -0.092)], 0.017, acc1_m, radii=[0.5, 1.0, 1.0, 0.8, 0.4])
            mcurve(f'cheek2_{s}', [(s * 0.180, -0.055), (s * 0.212, -0.078), (s * 0.222, -0.112)], 0.012, acc2_m, radii=[0.8, 0.9, 0.4])
            mcurve(f'side_{s}', [(s * 0.258, 0.125), (s * 0.284, 0.062), (s * 0.276, -0.010), (s * 0.250, -0.070)], 0.014, acc2_m, radii=[0.4, 0.9, 0.9, 0.4])
            sphere(f'S04_mask_{nm}_dot_{s}', (s * 0.105, mask_pt(s * 0.105, -0.108, 0.016), -0.108), 0.018, acc1_m, scale=(1.0, 0.5, 1.0), parent=root, segments=12, rings=8)
        # forehead flame motif + huadian jewel
        mcurve('fore1', [(-0.072, 0.238), (-0.096, 0.296), (-0.050, 0.345), (0.0, 0.276), (0.050, 0.345), (0.096, 0.296), (0.072, 0.238)], 0.020, acc1_m, radii=[0.45, 0.9, 1.0, 0.85, 1.0, 0.9, 0.45])
        mcurve('fore2', [(-0.030, 0.256), (0.0, 0.316), (0.030, 0.256)], 0.014, acc2_m, radii=[0.5, 1.0, 0.5])
        sphere(f'S04_mask_{nm}_jewel', (0, mask_pt(0, 0.305, 0.016), 0.305), 0.030, acc1_m, scale=(0.82, 0.55, 1.25), parent=root, segments=16, rings=10)
        sphere(f'S04_mask_{nm}_gem', (0, mask_pt(0, 0.305, 0.040), 0.305), 0.016, mat(f'mask_{nm}_gem', lip_c if nm != 'red' else '#e8b64a', rough=0.12, coat=0.6, emission=lip_c if nm != 'red' else '#e8b64a', emit_strength=0.25), scale=(1.0, 0.55, 1.35), parent=root, segments=12, rings=8)
        # nose bridge accent, nostrils, philtrum
        mcurve('nosebridge', [(0, 0.090), (0, 0.020), (0, -0.030)], 0.011, acc2_m, radii=[0.5, 0.8, 1.0])
        for s in (-1, 1):
            sphere(f'S04_mask_{nm}_nostril_{s}', (s * 0.034, mask_pt(s * 0.034, -0.078, 0.012), -0.078), 1.0, dark_m, scale=(0.024, 0.012, 0.013), rot=(0, s * -0.3, 0), parent=root, segments=14, rings=8)
            mcurve(f'nostrilwing_{s}', [(s * 0.026, -0.058), (s * 0.052, -0.070), (s * 0.060, -0.086)], 0.010, acc2_m, radii=[0.5, 0.9, 0.4])
        mcurve('philtrum', [(0, -0.096), (0, -0.150)], 0.007, dark_m, radii=[0.6, 0.5])
        # sculpted lips
        mcurve('mouthline', [(-0.100, -0.168), (-0.050, -0.190), (0.0, -0.180), (0.050, -0.190), (0.100, -0.168)], 0.009, dark_m, radii=[0.4, 0.9, 0.8, 0.9, 0.4])
        mcurve('uplip', [(-0.065, -0.192), (-0.030, -0.202), (0.0, -0.196), (0.030, -0.202), (0.065, -0.192)], 0.016, lip_m, radii=[0.35, 0.9, 0.75, 0.9, 0.35])
        mcurve('lowlip', [(-0.055, -0.214), (0.0, -0.228), (0.055, -0.214)], 0.018, lip_m, radii=[0.35, 1.0, 0.35])
        mcurve('lipgold', [(-0.060, -0.232), (0.0, -0.246), (0.060, -0.232)], 0.006, acc1_m, radii=[0.35, 0.9, 0.35])
        # chin cloud curl
        mcurve('chin', [(-0.050, -0.288), (-0.020, -0.305), (0.0, -0.296), (0.020, -0.305), (0.050, -0.288)], 0.012, acc1_m, radii=[0.4, 0.9, 0.8, 0.9, 0.4])
        # visibility via scale keys
        for lf, sc in [(-HANDLE, 0.001), (max(-HANDLE, a - 1), 0.001), (a, 0.92), (a + 1, 1.04), (a + 3, 1.0), (b, 1.0), (b + 1, 0.001), (shot['n'] + HANDLE - 1, 0.001)]:
            if lf < -HANDLE or lf > shot['n'] + HANDLE - 1:
                continue
            root.scale = (sc, sc, sc); root.keyframe_insert('scale', frame=sf(lf))
        for fc in L.iter_fcurves(root):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT' if kp.co[0] in (sf(a), sf(b + 1)) else 'LINEAR'
        masks.append((root, nm, a, b))
    # headdress crown & feathers parented to head
    crown = empty('S04_Crown', (0, 0.02, 0.58), parent=head)
    cyl('S04_CrownBand', (0, 0, 0.0), 0.34, 0.16, gold, vertices=28, parent=crown, bevel=0.04)
    cyl('S04_CrownTop', (0, 0, 0.14), 0.28, 0.18, gold_cloth, vertices=24, radius2=0.18, parent=crown, bevel=0.04)
    sphere('S04_CrownJewel', (0, -0.02, 0.28), 0.12, red_m, scale=(1.0, 0.9, 0.9), parent=crown)
    torus('S04_CrownJewelRim', (0, -0.02, 0.28), 0.13, 0.025, gold, parent=crown, major_segments=24, minor_segments=6)
    # pearl band around crown
    for k in range(16):
        a = TAU * k / 16
        sphere(f'S04_pearl_{k}', (math.cos(a) * 0.348, math.sin(a) * 0.348, 0.0), 0.028, white_m, parent=crown, segments=10, rings=8)
    for k, (px, py, pz, cc, rr) in enumerate([(-0.32, 0.02, 0.14, red_m, 0.075), (0.32, 0.02, 0.14, red_m, 0.075), (-0.24, -0.03, 0.30, teal_m, 0.065), (0.24, -0.03, 0.30, teal_m, 0.065), (-0.12, -0.06, 0.40, red_m, 0.06), (0.12, -0.06, 0.40, red_m, 0.06), (0.0, -0.08, 0.47, gold_cloth, 0.08)]):
        sphere(f'S04_pom_{k}', (px, py, pz), rr, cc, parent=crown, segments=18, rings=12)
    # gold filigree arcs + hanging tassel strings on the crown
    for s in (-1, 1):
        tube(f'S04_filigree_{s}', [(0.0, -0.2, 0.2), (s * 0.12, -0.19, 0.34), (s * 0.22, -0.14, 0.38), (s * 0.3, -0.06, 0.3)], 0.018, gold, radii=[0.6, 1.0, 0.9, 0.5], parent=crown)
        for j in range(3):
            tube(f'S04_tassel_{s}_{j}', [(s * (0.33 + j * 0.015), -0.05, 0.0), (s * (0.35 + j * 0.02), -0.08, -0.18 - j * 0.04)], 0.012, gold_cloth, spline='POLY', bevel_res=1, parent=crown)
            sphere(f'S04_tassel_bead_{s}_{j}', (s * (0.35 + j * 0.02), -0.08, -0.2 - j * 0.04), 0.028, teal_m if j % 2 else red_m, parent=crown, segments=10, rings=8)
    # long pheasant feathers
    for s in (-1, 1):
        pts = [(s * 0.12, 0.05, 0.34), (s * 0.35, 0.12, 0.95), (s * 0.72, 0.22, 1.55), (s * 1.12, 0.32, 1.95), (s * 1.42, 0.42, 2.05)]
        tube(f'S04_feather_{s}', pts, 0.035, gold_cloth, bevel_res=3, radii=[1.0, 1.0, 0.9, 0.7, 0.3], parent=crown)
        for j, (p, rr) in enumerate(zip(pts[1:4], (0.045, 0.04, 0.032))):
            sphere(f'S04_feather_band_{s}_{j}', p, rr, black, scale=(1, 1, 0.6), parent=crown, segments=10, rings=6)
        sphere(f'S04_feather_tip_{s}', pts[-1], 0.055, black, parent=crown, segments=12, rings=8)
    # flags (靠旗) behind shoulders
    flag_root = empty('S04_FlagRoot', (0, 0.34, 1.35), parent=perf)
    flag_cols = [blue_flag, red_flag, green_flag, gold_cloth]
    for s in (-1, 1):
        for lv in range(2):
            base = Vector((s * (0.22 + 0.12 * lv), 0.08 + 0.16 * lv, 0.0))
            tip = base + Vector((s * (0.55 + 0.42 * lv), 0.38 + 0.25 * lv, 1.35 + 0.42 * lv))
            piv = empty(f'S04_flag_piv_{s}_{lv}', base, parent=flag_root)
            # pole (in pivot local coords)
            d = tip - base
            tube(f'S04_flagpole_{s}_{lv}', [(0, 0, 0), tuple(d * 0.5 + Vector((s * 0.08, 0, 0.02))), tuple(d)], 0.026, gold_cloth, bevel_res=2, parent=piv)
            # triangular flag hanging from pole near tip
            p_top = d * 0.92
            p_low = d * 0.55
            p_out = d * 0.72 + Vector((s * 0.52, 0.12, 0.18))
            p_mid = d * 0.73 + Vector((s * 0.12, 0.04, 0.08))
            verts = [tuple(p_top), tuple(p_low), tuple(p_out), tuple(p_mid)]
            fmesh = mesh_obj(f'S04_flagcloth_{s}_{lv}', verts, [(0, 1, 3), (1, 2, 3), (0, 3, 2)], flag_cols[(lv + (0 if s < 0 else 2)) % 4], parent=piv)
            # gold border
            for e, (a, b) in enumerate([(0, 1), (1, 2), (2, 0)]):
                tube(f'S04_flagtrim_{s}_{lv}_{e}', [verts[a], verts[b]], 0.018, gold_cloth, spline='POLY', bevel_res=1, parent=piv)
            # subtle sway
            for k in range(5):
                lf = -HANDLE + (k / 4.0) * (shot['n'] - 1 + 2 * HANDLE)
                ang = 0.035 * math.sin(k * 1.3 + lv * 1.1 + s)
                piv.rotation_euler = (ang * 0.6, s * ang, 0)
                piv.keyframe_insert('rotation_euler', frame=sf(lf))
            set_interp(piv, 'BEZIER', 'AUTO_CLAMPED')
    # head slight turn
    for lf, rz, rx in [(-HANDLE, -0.05, 0.02), (0, -0.05, 0.02), (10, -0.045, 0.02), (45, 0.0, 0.0), (82, 0.05, -0.02), (95, 0.04, -0.02), (shot['n'] + HANDLE - 1, 0.04, -0.02)]:
        head.rotation_euler = (rx, 0, rz); head.keyframe_insert('rotation_euler', frame=sf(lf))
    set_interp(head, 'BEZIER', 'AUTO_CLAMPED')
    # stage halo ring and drapes
    halo_m = emission_mat('S04_halo_gold', '#ffc36a', 3.2)
    torus('S04_HaloRing', (0, 4.4, 2.15), 1.55, 0.045, halo_m, rot=(math.pi / 2, 0, 0), major_segments=64, minor_segments=8)
    torus('S04_HaloRing2', (0, 4.5, 2.15), 1.72, 0.022, halo_m, rot=(math.pi / 2, 0, 0), major_segments=64, minor_segments=6)
    L.mist_card('S04_HaloGlow', (0, 4.8, 2.15), 4.2, 4.2, '#ff9a4a', opacity=0.35, emit=1.8, noise_scale=1.6, axis='Y')
    # dark red stage drapes left/right
    drape_m = mat('S04_drape', '#3a0d12', rough=0.8, noise_bump=0.25, noise_scale=3.0)
    for sgn in (-1, 1):
        for k in range(4):
            dr = cyl(f'S04_drape_{sgn}_{k}', (sgn * (2.9 + k * 0.35), 3.6, 2.2), 0.26, 5.2, drape_m, vertices=18)
            dr.scale = (1.0, 0.5, 1.0)
    # background glow cards
    L.mist_card('S04_GlowWarm', (2.2, 4.6, 2.3), 6.5, 5.5, '#ff4b24', opacity=0.42, emit=2.2, noise_scale=1.2, axis='Y')
    L.mist_card('S04_GlowTeal', (-3.2, 5.2, 2.4), 7.0, 5.5, '#147f96', opacity=0.38, emit=1.8, noise_scale=1.2, axis='Y')
    L.mist_card('S04_GlowGold', (0.0, 5.8, 3.0), 5.0, 4.0, '#ffb050', opacity=0.25, emit=1.8, noise_scale=1.5, axis='Y')
    # stage smoke
    smoke_m = L.soft_alpha_mat('S04_smoke', '#c9d6de', opacity=0.32, emit=0.85, noise_scale=1.7, axis='Y')
    for i, (x, y, z, sx, sy) in enumerate([(-2.2, 1.8, 0.9, 3.6, 1.7), (2.0, 2.0, 1.0, 3.8, 1.9), (0.0, 2.6, 0.7, 4.5, 1.6), (-1.2, 3.4, 1.7, 4.0, 2.2), (1.6, 3.2, 2.2, 3.2, 1.8)]):
        L.mist_card(f'S04_Smoke_{i}', (x, y, z), sx, sy, '#cdd8de', opacity=0.30, emit=0.9, noise_scale=1.7, axis='Y')
    # floating embers / dust
    rng = random.Random(44)
    em_m = emission_mat('S04_ember', '#ffb45a', 7.0)
    for i in range(38):
        x = rng.uniform(-2.2, 2.2); y = rng.uniform(-1.5, 3.2); z = rng.uniform(0.5, 3.6)
        sphere(f'S04_ember_{i}', (x, y, z), rng.uniform(0.006, 0.018), em_m, segments=6, rings=4)
    # lights
    key = spot_light('S04_Key', (-2.6, -4.8, 3.6), (0, -0.3, 1.8), energy=900, color='#ffd8a8', size=34, blend=0.5, radius=0.25)
    rim_r = area_light('S04_RimRed', (2.8, 1.8, 2.8), (0, 0, 1.8), energy=650, color='#ff4d2a', size=2.5, shadow=False)
    rim_b = area_light('S04_RimBlue', (-2.8, 1.6, 2.6), (0, 0, 1.8), energy=650, color='#2aa8ff', size=2.5, shadow=False)
    fill = area_light('S04_Fill', (2.0, -4.0, 1.2), (0, -0.3, 1.7), energy=110, color='#7a8fb5', size=3.0, shadow=False)
    # camera
    cam = add_camera('S04_Cam', lens=85, dof=True, fstop=2.8)
    tgt = empty('S04_Target', (0, -0.25, 1.82))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (-1.25, -7.4, 1.66), (0.0, -0.25, 1.84), 85),
        (10, (-1.15, -7.05, 1.68), (0.0, -0.25, 1.84), 85),
        (50, (-0.25, -5.6, 1.74), (0.0, -0.25, 1.83), 85),
        (82, (0.62, -4.65, 1.78), (0.0, -0.25, 1.82), 85),
        (95, (0.7, -4.5, 1.78), (0.0, -0.25, 1.82), 85),
    ], shot['n'])
    C.finalize_scene(shot, preview=preview, exposure=0.35)
    return scene

# ============================================================================= S05 鹤鸣茶社
def build_S05(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#f2cfa4'), (0.22, '#b7b6a4'), (0.5, '#6e94a4'), (1.0, '#2f5670')], strength=0.75)
    rng = random.Random(55)
    wood = mat('tea_wood', '#6b3b24', rough=0.48, noise_bump=0.16, noise_scale=10.0, coat=0.12)
    wood_d = mat('tea_wood_dark', '#3e2318', rough=0.55, noise_bump=0.15, noise_scale=12.0)
    bamboo_m = mat('tea_bamboo_furniture', '#b28a4a', rough=0.5, noise_bump=0.15, noise_scale=12.0, coat=0.15)
    tile = mat('tea_roof_tile', '#2c4248', rough=0.6, noise_bump=0.18, noise_scale=10.0, coat=0.2)
    ridge = mat('tea_roof_ridge', '#445b60', rough=0.5, metal=0.15)
    stone = mat('tea_stone', '#5a6466', rough=0.32, noise_bump=0.3, noise_scale=6.0, coat=0.2)
    gold = mat('tea_sign_gold', '#f0bf5e', rough=0.3, metal=0.75, emission='#d99a36', emit_strength=0.35)
    # ground
    plane('S05_Ground', (0, 2, 0), 26, 26, stone)
    # subtle paving joints (dark strips)
    for k in range(14):
        y = -6 + k * 1.4
        cube(f'S05_joint_y_{k}', (0, y, 0.004), (16, 0.025, 0.008), mat('tea_joint', '#3f484a', rough=0.7))
    for k in range(9):
        x = -6.4 + k * 1.6
        cube(f'S05_joint_x_{k}', (x, 2, 0.004), (0.025, 14, 0.008), mat('tea_joint', '#3f484a', rough=0.7))
    puddle_m = mat('tea_puddle', '#4b5f66', rough=0.04, metal=0.35, coat=0.8)
    for i, (px, py, sx, sy) in enumerate([(-2.2, -2.2, 1.5, 0.7), (1.0, -1.6, 1.2, 0.5), (2.8, 2.4, 1.4, 0.6)]):
        pd = cyl(f'S05_puddle_{i}', (px, py, 0.012), 1.0, 0.008, puddle_m, vertices=28); pd.scale = (sx, sy, 1)
    # ---------- hero tea table
    tx, ty = 0.0, 0.0
    cube('S05_HeroTableTop', (tx, ty, 0.79), (1.55, 1.35, 0.085), wood, bevel=0.04)
    for sx in (-0.62, 0.62):
        for sy in (-0.52, 0.52):
            cube(f'S05_HeroTableLeg_{sx}_{sy}', (tx + sx, ty + sy, 0.38), (0.095, 0.095, 0.76), wood_d, bevel=0.02)
    cube('S05_HeroTableApron', (tx, ty, 0.69), (1.32, 1.12, 0.12), wood_d, bevel=0.02)
    # bamboo chairs around hero table
    def bamboo_chair(name, loc, rot_z=0.0, scale=1.0):
        r = A.bamboo_chair(name, loc, rot_z=rot_z, mat_bamboo=bamboo_m, mat_seat=wood)
        r.scale = (scale,) * 3
        return r
    bamboo_chair('S05_ChairR', (1.05, 0.05, 0), rot_z=-math.pi / 2, scale=1.05)
    bamboo_chair('S05_ChairBack', (0.15, 0.95, 0), rot_z=0.0, scale=1.05)
    bamboo_chair('S05_ChairL', (-1.0, 0.1, 0), rot_z=math.pi / 2, scale=1.05)
    bamboo_chair('S05_ChairFG', (-2.35, -2.9, 0), rot_z=0.5, scale=1.1)
    # gaiwan hero + second cup
    gw1, lid1 = A.gaiwan('S05_GaiwanHero', (-0.28, -0.18, 0.835), scale=0.34, lid_tilt=26.0)
    gw2, lid2 = A.gaiwan('S05_Gaiwan2', (0.34, 0.16, 0.835), scale=0.25, lid_tilt=0.0)
    # animate lid lift a little
    for lf, dz, ang in [(0, 0.0, 26), (35, 0.035, 34), (60, 0.06, 40), (90, 0.04, 36), (119, 0.05, 38)]:
        lid1.location = (0, 0, 0.43 + dz); lid1.rotation_euler = (math.radians(ang), 0, 0)
        lid1.keyframe_insert('location', frame=sf(lf)); lid1.keyframe_insert('rotation_euler', frame=sf(lf))
    set_interp(lid1, 'BEZIER', 'AUTO_CLAMPED')
    # waiter + long-spout kettle
    waiter_m = mat('tea_waiter_shirt', '#e3ded0', rough=0.75)
    apron_m = mat('tea_waiter_apron', '#2f526a', rough=0.7)
    skin_m = mat('tea_skin', '#c99774', rough=0.7)
    waiter = A.stylized_person('S05_Waiter', (-1.12, 0.66, 0), height=1.74, body_mat=waiter_m, head_mat=skin_m, accent_mat=apron_m, pose='stand', arm_raise=0.58, cap=True, apron=True, long_hair=False)
    kettle = A.long_spout_kettle('S05_Kettle', (-0.72, 0.26, 1.22), scale=0.42, rot_z=0.16)
    # water stream + droplets
    stream_m = mat('tea_stream', '#d8f2f6', rough=0.05, emission='#bfe8f0', emit_strength=0.4, alpha=0.72, coat=0.5)
    tube('S05_WaterStream', [(-0.24, -0.14, 1.63), (-0.255, -0.155, 1.36), (-0.27, -0.17, 1.08), (-0.28, -0.18, 0.97)], 0.012, stream_m, bevel_res=3, radii=[1.1, 1.0, 0.9, 0.7])
    for k in range(7):
        a = TAU * k / 7
        sphere(f'S05_splash_{k}', (-0.28 + math.cos(a) * 0.11, -0.18 + math.sin(a) * 0.11, 1.0 + (k % 3) * 0.035), 0.018, stream_m, segments=8, rings=6)
    # steam cards rising from gaiwan
    steam_specs = [(-0.30, -0.22, 1.12, 0.55, 0.75, 0.0, 0.55), (-0.18, -0.10, 1.35, 0.75, 0.95, 1.3, 0.7), (-0.38, -0.12, 1.55, 0.95, 1.1, 2.4, 0.8)]
    for i, (x, y, z, sx, sy, ph, rise) in enumerate(steam_specs):
        c = L.mist_card(f'S05_Steam_{i}', (x, y, z), sx, sy, '#fff4e6', opacity=0.42, emit=1.25, noise_scale=3.2, axis='Y')
        for k in range(5):
            t = k / 4.0
            lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            c.location = (x + 0.12 * math.sin(t * 5.5 + ph), y, z + rise * t)
            c.scale = (1.0 + 0.35 * t, 1.0 + 0.25 * t, 1.0)
            c.keyframe_insert('location', frame=sf(lf)); c.keyframe_insert('scale', frame=sf(lf))
        set_interp(c, 'BEZIER', 'AUTO_CLAMPED')
    # ---------- mahjong table
    mx, my = 1.95, 1.35
    cube('S05_MJTop', (mx, my, 0.78), (1.3, 1.3, 0.08), wood, bevel=0.035)
    for sx in (-0.5, 0.5):
        for sy in (-0.5, 0.5):
            cube(f'S05_MJLeg_{sx}_{sy}', (mx + sx, my + sy, 0.38), (0.09, 0.09, 0.76), wood_d, bevel=0.02)
    tile_ivory = mat('mj_ivory', '#ece5d4', rough=0.28, coat=0.35)
    tile_green = mat('mj_green', '#2f7a55', rough=0.35, coat=0.2)
    tile_red = mat('mj_red', '#b82a24', rough=0.35)
    tile_blue = mat('mj_blue', '#2a4f8a', rough=0.35)
    # tile wall (stacked) at center
    for side in range(2):
        for ix in range(7):
            for iz in range(2):
                for iy in range(2):
                    px = mx - 0.42 + ix * 0.11 + side * 0.55
                    py = my - 0.16 + iy * 0.075
                    pz = 0.835 + iz * 0.04
                    cube(f'S05_mjwall_{side}_{ix}_{iz}_{iy}', (px, py, pz), (0.085, 0.055, 0.032), tile_ivory, bevel=0.008)
    # scattered tiles on table (flat, some with colored marks)
    marks = [tile_red, tile_green, tile_blue]
    for k in range(20):
        px = mx + rng.uniform(-0.55, 0.55); py = my + rng.uniform(-0.52, 0.48)
        if abs(px - mx) < 0.25 and abs(py - my) < 0.2:
            continue
        rot = rng.uniform(-0.5, 0.5)
        cube(f'S05_mjtile_{k}', (px, py, 0.832 + (k % 3) * 0.033), (0.085, 0.055, 0.032), tile_ivory, rot=(0, 0, rot), bevel=0.008)
        if k % 2 == 0:
            cyl(f'S05_mjdot_{k}', (px, py, 0.852 + (k % 3) * 0.033), 0.016, 0.008, marks[k % 3], vertices=10)
    # animated discard tile
    disc = cube('S05_MJDiscard', (mx - 0.05, my - 0.38, 0.845), (0.085, 0.055, 0.032), tile_ivory, bevel=0.008)
    for lf, loc, rot in [(0, (mx - 0.05, my - 0.38, 0.845), (0, 0, 0.2)), (74, (mx - 0.05, my - 0.38, 0.845), (0, 0, 0.2)), (80, (mx - 0.25, my - 0.42, 0.9), (0.5, 0.3, 1.2)), (86, (mx - 0.3, my - 0.45, 0.838), (0, 0, 1.45)), (119, (mx - 0.3, my - 0.45, 0.838), (0, 0, 1.45))]:
        key_loc(disc, lf, loc); key_rot(disc, lf, rot)
    # four seated players (front one omitted for clear view of tiles)
    jackets = [mat('tea_jacket_blue', '#33495a', rough=0.78), mat('tea_jacket_brown', '#5c3b2a', rough=0.78), mat('tea_jacket_green', '#40533f', rough=0.78), mat('tea_jacket_grey', '#5b5d66', rough=0.78)]
    skin2 = mat('tea_skin2', '#c99a78', rough=0.7)
    players = [('R', (mx + 0.98, my, 0), -math.pi / 2, 0.0, 0), ('B', (mx, my + 0.98, 0), 0.0, 0.25, 1), ('L', (mx - 0.98, my, 0), math.pi / 2, 0.0, 2), ('B2', (mx + 0.55, my + 1.25, 0), -0.3, 0.45, 3)]
    for nm, loc, rz, ar, ci in players:
        A.stylized_person(f'S05_Player{nm}', loc, height=rng.uniform(1.6, 1.68), body_mat=jackets[ci], head_mat=skin2, accent_mat=mat(f'tea_cap_{ci}', '#2c2c30', rough=0.7), pose='sit', rot_z=rz, arm_raise=ar, cap=True)
        # stool
        cyl(f'S05_Stool{nm}', (loc[0], loc[1], 0.24), 0.24, 0.48, wood_d, vertices=18, bevel=0.03)
    # ---------- teahouse pavilion background
    pz = 0.35
    cube('S05_PavilionBase', (0, 6.9, pz / 2), (13.5, 6.2, pz), stone, bevel=0.08)
    cols_x = [-5.2, -2.6, 0.0, 2.6, 5.2]
    for cx in cols_x:
        for cy in (4.6, 9.1):
            cyl(f'S05_PavCol_{cx}_{cy}', (cx, cy, pz + 1.75), 0.16, 3.5, wood_d, vertices=16, bevel=0.03)
            cyl(f'S05_PavColBase_{cx}_{cy}', (cx, cy, pz + 0.12), 0.25, 0.24, stone, vertices=16, bevel=0.03)
    cube('S05_PavFrontBeam', (0, 4.6, 3.95), (11.2, 0.24, 0.34), wood_d, bevel=0.04)
    cube('S05_PavBackBeam', (0, 9.1, 3.95), (11.2, 0.24, 0.34), wood_d, bevel=0.04)
    # back wall with warm lattice panels
    cube('S05_PavBackWall', (0, 9.25, pz + 1.65), (10.8, 0.2, 3.3), wood, bevel=0.04)
    warm_panel = emission_mat('tea_panel_warm', '#ffbf72', 1.6)
    for cx in cols_x[:-1]:
        x0 = cx + 0.55
        cube(f'S05_PavPanel_{cx}', (x0, 9.13, pz + 1.85), (1.45, 0.04, 1.7), warm_panel)
        for k in range(4):
            cube(f'S05_PavLatticeV_{cx}_{k}', (x0 - 0.55 + k * 0.37, 9.09, pz + 1.85), (0.045, 0.05, 1.78), wood_d)
        for k in range(4):
            cube(f'S05_PavLatticeH_{cx}_{k}', (x0, 9.08, pz + 1.15 + k * 0.47), (1.5, 0.05, 0.045), wood_d)
    # pavilion roof
    A.chinese_roof('S05_PavRoof', (0, 6.9, 4.25), 13.8, 6.4, 1.75, tile, ridge, rot_z=0.0, upturn=0.95, thickness=0.14, ribs=8)
    # plaque 鹤鸣茶社
    cube('S05_SignBoard', (0, 4.42, 3.66), (2.9, 0.1, 0.72), wood_d, bevel=0.05)
    for zz in (3.33, 3.99):
        cube(f'S05_SignBorderH_{zz}', (0, 4.36, zz), (2.98, 0.05, 0.055), gold, bevel=0.015)
    for xx in (-1.45, 1.45):
        cube(f'S05_SignBorderV_{xx}', (xx, 4.36, 3.66), (0.055, 0.05, 0.72), gold, bevel=0.015)
    text3d('S05_SignText', '鹤鸣茶社', (0, 4.345, 3.66), 0.50, gold, font=L.FONT_SERIF_BLACK, extrude=0.02, align='CENTER', valign='CENTER', rot=(math.pi / 2, 0, 0), spacing=1.16)
    # warm lanterns under eave
    lant_m = mat('tea_lantern_warm', '#ffb24a', rough=0.35, emission='#ffb24a', emit_strength=3.2, coat=0.2)
    for i, lx in enumerate((-4.55, -2.55, 2.55, 4.55)):
        A.lantern(f'S05_Lantern_{i}', (lx, 4.45, 3.02), radius=0.22, emit=3.0, light_energy=0, body_mat=lant_m, tassel=True)
        point_light(f'S05_LanternLight_{i}', (lx, 4.2, 2.9), 26, '#ffb45a', radius=0.3)
    # tables inside pavilion + seated silhouettes
    for i, tx2 in enumerate((-3.9, -1.3, 1.3, 3.9)):
        cube(f'S05_InnerTable_{i}', (tx2, 6.6, pz + 0.76), (1.2, 1.0, 0.08), wood, bevel=0.03)
        cube(f'S05_InnerTableLeg_{i}', (tx2, 6.6, pz + 0.38), (0.9, 0.7, 0.74), wood_d, bevel=0.03)
        A.gaiwan(f'S05_InnerGaiwan_{i}', (tx2, 6.55, pz + 0.81), scale=0.22)
        if i in (0, 2):
            A.stylized_person(f'S05_InnerGuest_{i}', (tx2 + 0.2, 7.15, pz), height=1.62, body_mat=jackets[(i + 1) % 4], head_mat=skin2, accent_mat=jackets[(i + 2) % 4], pose='sit', rot_z=0.0, cap=False)
    # extra props: bamboo steamers, tea cups, menu boards, potted plants
    steam_m = mat('tea_steamer', '#c99b5c', rough=0.55, noise_bump=0.18, noise_scale=14)
    for i, tx2 in enumerate((-3.9, 1.3)):
        A.steamer(f'S05_InnerSteamer_{i}', (tx2 - 0.32, 6.72, pz + 0.80), tiers=2, radius=0.24)
        A.steamer(f'S05_InnerSteamerB_{i}', (tx2 + 0.36, 6.42, pz + 0.80), tiers=1, radius=0.20)
    cup_m = mat('tea_cup', '#e8e2d2', rough=0.2, coat=0.5)
    for i in range(10):
        cxx = rng.choice((-3.9, -1.3, 1.3, 3.9)) + rng.uniform(-0.42, 0.42)
        cyl(f'S05_InnerCup_{i}', (cxx, 6.45 + rng.uniform(-0.15, 0.25), pz + 0.84), 0.05, 0.085, cup_m, vertices=14, radius2=0.062)
    # hanging wooden menu boards with red tassels
    for i, (bx, bz) in enumerate(((-3.1, 3.15), (3.15, 3.15))):
        cube(f'S05_MenuBoard_{i}', (bx, 4.95, bz), (0.62, 0.05, 0.9), wood_d, bevel=0.03)
        cube(f'S05_MenuBoardInner_{i}', (bx, 4.92, bz), (0.5, 0.03, 0.78), mat('tea_menu_paper', '#e6d6b4', rough=0.7))
        for k in range(5):
            cube(f'S05_MenuLine_{i}_{k}', (bx, 4.90, bz + 0.28 - k * 0.14), (0.34 - (k % 2) * 0.08, 0.012, 0.035), mat('tea_menu_ink', '#3a2a22', rough=0.7))
        tube(f'S05_MenuCord_{i}', [(bx, 4.95, bz + 0.45), (bx, 4.95, 4.05)], 0.012, wood_d, spline='POLY', bevel_res=1)
        sphere(f'S05_MenuTassel_{i}', (bx, 4.93, bz - 0.52), 0.05, mat('tea_tassel', '#b22a22', rough=0.7), segments=10, rings=8)
    # potted plants at pavilion base corners
    pot_m = mat('tea_pot', '#7a4a34', rough=0.6, noise_bump=0.15, noise_scale=10)
    plant_m = mat('tea_plant', '#3e6f44', rough=0.55, sss=0.1)
    for i, (px, py) in enumerate(((-4.6, 4.25), (4.6, 4.25), (-2.3, 4.3), (2.3, 4.3))):
        cyl(f'S05_Pot_{i}', (px, py, 0.42), 0.26, 0.5, pot_m, vertices=18, radius2=0.33, bevel=0.02)
        for k in range(4):
            a = TAU * k / 4 + i
            A.leaf_cluster(f'S05_PotLeaves_{i}_{k}', (px + 0.08 * math.cos(a), py + 0.08 * math.sin(a), 0.72), n=8, length=0.55, width=0.14, mat_leaf=plant_m, seed=560 + i * 5 + k, droop=0.45, rot=(0.15 * math.cos(a), 0.15 * math.sin(a), a))
    # trees & bamboo around
    A.simple_tree('S05_TreeL', (-7.2, 6.0, 0), height=8.5, canopy_radius=3.4, mat_leaf=mat('tea_tree_leaf', '#3c6b3e', rough=0.65, sss=0.1), seed=51, canopy_n=8)
    A.simple_tree('S05_TreeR', (7.6, 7.5, 0), height=9.5, canopy_radius=3.8, mat_leaf=mat('tea_tree_leaf2', '#315d3a', rough=0.65, sss=0.1), seed=52, canopy_n=8)
    leaf_m = mat('tea_bamboo_leaf', '#3f7d3d', rough=0.55, sss=0.12)
    for i, (bx, by, bh) in enumerate([(-5.6, 3.2, 7.5), (-6.3, 2.2, 8.4), (5.9, 4.0, 8.0), (6.4, 2.8, 7.2), (-4.4, 9.6, 8.8), (4.6, 9.8, 8.2)]):
        A.bamboo_stalk(f'S05_Bamboo_{i}', (bx, by, 0), height=bh, radius=0.075, seed=500 + i, mat_leaf=leaf_m, clusters=5, lean=rng.uniform(0.1, 0.6), rot_z=rng.uniform(0, TAU))
    # warm sun shafts / mist
    L.mist_card('S05_MistBack', (0, 11.5, 3.4), 22, 7, '#ffe3c4', opacity=0.30, emit=1.1, noise_scale=1.3, axis='Y')
    L.mist_card('S05_MistMid', (-2, 8.0, 2.2), 12, 4.5, '#ffdcb8', opacity=0.18, emit=1.0, noise_scale=1.8, axis='Y')
    # lights
    sun = sun_light('S05_Sun', (-9, 9, 12), (0, 1, 1), energy=4.8, color='#ffd39a', angle=0.035)
    area_light('S05_FillCool', (4, -7, 4), (0.5, 0, 1.2), energy=280, color='#8ab6d0', size=5, size_y=4, shadow=False)
    area_light('S05_FoodKey', (0.8, -2.2, 3.4), (-0.2, 0, 1.0), energy=180, color='#ffe0b0', size=1.8, shadow=False)
    area_light('S05_SignLight', (0, 1.5, 4.5), (0, 4.4, 3.4), energy=120, color='#ffe2b0', size=2.0, shadow=False)
    # camera
    cam = add_camera('S05_Cam', lens=35, dof=True, fstop=2.8)
    tgt = empty('S05_Target', (-0.1, -0.1, 1.12))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (-4.95, -6.85, 0.97), (-0.35, -0.15, 1.10), 35),
        (10, (-4.62, -6.85, 0.98), (-0.25, -0.15, 1.11), 35),
        (60, (-1.1, -6.65, 1.02), (0.35, -0.05, 1.14), 35),
        (110, (2.2, -6.5, 1.04), (1.15, 0.25, 1.18), 35),
        (119, (2.42, -6.48, 1.05), (1.25, 0.28, 1.18), 35),
    ], shot['n'])
    C.finalize_scene(shot, preview=preview, exposure=0.2)
    return scene

# ============================================================================= S06 宽窄巷子 · 担担面
def build_S06(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#ffd3a2'), (0.2, '#d9b79e'), (0.48, '#7ea1b0'), (1.0, '#345c76')], strength=0.8)
    rng = random.Random(66)
    brick_xz = A.brick_mat('kz_brick_xz', '#737f83', '#626e73', '#3f4a4e', orient='xz', scale=2.5, rough=0.8, bump=0.42)
    brick_yz = A.brick_mat('kz_brick_yz', '#6a767b', '#59656a', '#3a4549', orient='yz', scale=2.5, rough=0.8, bump=0.42)
    tile = mat('kz_tile', '#263b42', rough=0.62, noise_bump=0.2, noise_scale=10.0, coat=0.22)
    ridge = mat('kz_ridge', '#41585e', rough=0.5, metal=0.15)
    wood = mat('kz_wood', '#5b3020', rough=0.5, noise_bump=0.16, noise_scale=9.0, coat=0.15)
    wood_d = mat('kz_wood_dark', '#3a1f16', rough=0.55, noise_bump=0.16, noise_scale=10.0)
    door_red = mat('kz_door_red', '#7c2b20', rough=0.48, noise_bump=0.18, noise_scale=8.0, coat=0.18)
    gold = mat('kz_gold', '#e9b550', rough=0.3, metal=0.85, emission='#c88a2a', emit_strength=0.2)
    stone = mat('kz_stone', '#515b5e', rough=0.26, noise_bump=0.32, noise_scale=6.0, coat=0.3)
    stone2 = mat('kz_stone_court', '#5e6460', rough=0.32, noise_bump=0.3, noise_scale=6.0, coat=0.2)
    # ground
    plane('S06_AlleyGround', (0, -5.6, 0), 9.0, 11.6, stone)
    plane('S06_CourtGround', (0, 6.5, 0.01), 14, 13.0, stone2)
    puddle_m = mat('kz_puddle', '#44565c', rough=0.035, metal=0.35, coat=0.85)
    for i, (px, py, sx, sy) in enumerate([(0.8, -4.6, 1.3, 0.6), (-0.9, -2.0, 1.1, 0.5), (0.2, 2.0, 1.5, 0.7), (0.4, 8.2, 1.2, 0.5)]):
        pd = cyl(f'S06_puddle_{i}', (px, py, 0.02), 1.0, 0.01, puddle_m, vertices=28); pd.scale = (sx, sy, 1)
    # stone slab joints on the courtyard & alley floor
    joint_m = mat('kz_joint', '#3c4346', rough=0.7)
    for k in range(9):
        cube(f'S06_CourtJointX_{k}', (0, 0.6 + k * 1.45, 0.012), (13.6, 0.03, 0.008), joint_m)
    for k in range(7):
        cube(f'S06_CourtJointY_{k}', (-6.2 + k * 2.05, 6.5, 0.012), (0.03, 12.6, 0.008), joint_m)
    for k in range(3):
        cube(f'S06_AlleyJointX_{k}', (0, -9.6 + k * 3.0, 0.012), (5.6, 0.03, 0.008), joint_m)
    cube('S06_AlleyJointY0', (0, -5.6, 0.012), (0.03, 11.0, 0.008), joint_m)
    # side walls along alley
    for s in (-1, 1):
        cube(f'S06_SideWall_{s}', (s * 3.2, -5.6, 2.0), (0.46, 11.4, 4.0), brick_yz, bevel=0.04)
        cube(f'S06_SideWallBase_{s}', (s * 2.95, -5.6, 0.22), (0.12, 11.4, 0.44), mat('kz_plinth', '#4a4f4d', rough=0.6, noise_bump=0.2))
        A.chinese_roof(f'S06_SideWallRoof_{s}', (s * 3.2, -5.6, 4.08), 11.8, 1.05, 0.32, tile, ridge, rot_z=math.pi / 2, upturn=0.12, thickness=0.08, ribs=0)
        # brick pilasters
        for k in range(4):
            cube(f'S06_SidePilaster_{s}_{k}', (s * 2.93, -9.5 + k * 2.8, 2.0), (0.1, 0.28, 4.0), brick_yz)
    # gate wall (at y=0) with opening x in [-1.2,1.2]
    cube('S06_GateWallL', (-3.3, 0, 1.72), (4.2, 0.56, 3.44), brick_xz, bevel=0.04)
    cube('S06_GateWallR', (3.3, 0, 1.72), (4.2, 0.56, 3.44), brick_xz, bevel=0.04)
    cube('S06_GatePlinthL', (-3.3, -0.02, 0.24), (4.24, 0.62, 0.48), mat('kz_plinth2', '#4a4f4d', rough=0.62, noise_bump=0.2), bevel=0.05)
    cube('S06_GatePlinthR', (3.3, -0.02, 0.24), (4.24, 0.62, 0.48), mat('kz_plinth2', '#4a4f4d', rough=0.62, noise_bump=0.2), bevel=0.05)
    cube('S06_GateWallCapL', (-3.3, 0, 3.52), (4.4, 0.86, 0.16), mat('kz_wallcap', '#39474c', rough=0.55, noise_bump=0.15), bevel=0.04)
    cube('S06_GateWallCapR', (3.3, 0, 3.52), (4.4, 0.86, 0.16), mat('kz_wallcap', '#39474c', rough=0.55, noise_bump=0.15), bevel=0.04)
    cube('S06_GateLintel', (0, 0, 3.1), (2.9, 0.62, 0.66), wood_d, bevel=0.04)
    for sx in (-1.3, 1.3):
        cube(f'S06_GatePost_{sx}', (sx, -0.08, 1.45), (0.26, 0.34, 2.9), wood_d, bevel=0.04)
        cube(f'S06_GatePostBase_{sx}', (sx, -0.08, 0.2), (0.46, 0.5, 0.4), stone, bevel=0.06)
    cube('S06_GateBeam', (0, -0.08, 2.82), (3.1, 0.3, 0.24), wood, bevel=0.04)
    A.chinese_roof('S06_GateRoof', (0, 0, 3.48), 4.9, 1.85, 0.9, tile, ridge, rot_z=0.0, upturn=0.7, thickness=0.11, ribs=5)
    # open door leaves
    for s, ang in ((-1, math.radians(106)), (1, math.radians(-106))):
        hinge = empty(f'S06_DoorHinge_{s}', (s * 1.17, 0.05, 0), parent=None)
        hinge.rotation_euler = (0, 0, ang)
        cube(f'S06_DoorPanel_{s}', (s * -0.47, 0, 1.28), (0.94, 0.08, 2.52), door_red, bevel=0.03, parent=hinge)
        for r in range(5):
            for c in range(4):
                sphere(f'S06_DoorStud_{s}_{r}_{c}', (s * -(0.14 + c * 0.22), -0.055, 0.3 + r * 0.5), 0.035, gold, scale=(1, 0.6, 1), parent=hinge, segments=10, rings=6)
        torus(f'S06_DoorRing_{s}', (s * -0.72, -0.07, 1.2), 0.085, 0.022, gold, rot=(math.pi / 2, 0, 0), parent=hinge, major_segments=20, minor_segments=6)
    # gate plaque 宽窄巷子
    cube('S06_PlaqueBoard', (0, -0.36, 3.08), (2.72, 0.09, 0.66), wood_d, bevel=0.05)
    for zz in (2.78, 3.38):
        cube(f'S06_PlaqueBorderH_{zz}', (0, -0.42, zz), (2.8, 0.05, 0.05), gold, bevel=0.015)
    for xx in (-1.38, 1.38):
        cube(f'S06_PlaqueBorderV_{xx}', (xx, -0.42, 3.08), (0.05, 0.05, 0.66), gold, bevel=0.015)
    text3d('S06_PlaqueText', '宽窄巷子', (0, -0.425, 3.08), 0.44, mat('kz_plaque_gold', '#f2c364', rough=0.3, metal=0.75, emission='#d69a3a', emit_strength=0.45), font=L.FONT_SERIF_BLACK, extrude=0.02, align='CENTER', valign='CENTER', rot=(math.pi / 2, 0, 0), spacing=1.16)
    # red lanterns along alley + gate
    lantern_m = mat('kz_lantern_red', '#c21f17', rough=0.35, emission='#e22512', emit_strength=0.8, coat=0.3)
    for i, (lx, ly, lz) in enumerate([(-2.78, -7.0, 2.85), (2.78, -7.0, 2.85), (-2.78, -4.3, 2.9), (2.78, -4.3, 2.9), (-2.78, -1.7, 2.95), (2.78, -1.7, 2.95), (-1.55, -0.42, 2.62), (1.55, -0.42, 2.62)]):
        A.lantern(f'S06_Lantern_{i}', (lx, ly, lz), radius=0.24, emit=0.9, light_energy=0, body_mat=lantern_m)
        if i >= 6:
            point_light(f'S06_LanternLight_{i}', (lx, ly - 0.1, lz - 0.05), 22, '#ff5a2e', radius=0.3)
    # persimmon trees
    A.persimmon_tree('S06_Persimmon1', (-3.1, 2.8, 0), height=3.3, seed=61, scale=1.32)
    A.persimmon_tree('S06_Persimmon2', (-3.5, -5.0, 0), height=3.3, seed=62, scale=1.12)
    A.persimmon_tree('S06_Persimmon3', (3.6, 3.8, 0), height=3.3, seed=63, scale=1.15)
    # bicycle by right wall
    bike_m = mat('kz_bike', '#23525a', rough=0.35, metal=0.7, coat=0.3)
    for wy in (-4.0, -3.1):
        torus(f'S06_BikeWheel_{wy}', (2.45, wy, 0.36), 0.33, 0.028, mat('kz_tire', '#151515', rough=0.8), rot=(0, math.pi / 2, 0), major_segments=28, minor_segments=6)
        torus(f'S06_BikeRim_{wy}', (2.45, wy, 0.36), 0.29, 0.012, bike_m, rot=(0, math.pi / 2, 0), major_segments=28, minor_segments=4)
    tube('S06_BikeFrame1', [(2.45, -4.0, 0.36), (2.45, -3.6, 0.82), (2.45, -3.15, 0.86), (2.45, -3.1, 0.36)], 0.026, bike_m, spline='POLY', bevel_res=2)
    tube('S06_BikeFrame2', [(2.45, -3.6, 0.82), (2.45, -3.6, 0.36), (2.45, -4.0, 0.36)], 0.026, bike_m, spline='POLY', bevel_res=2)
    cube('S06_BikeSeat', (2.45, -3.62, 0.93), (0.12, 0.24, 0.05), wood_d, bevel=0.03)
    tube('S06_BikeHandle', [(2.3, -3.08, 1.02), (2.45, -3.1, 0.98), (2.6, -3.08, 1.02)], 0.022, bike_m, bevel_res=2)
    # courtyard breakfast stall
    counter_y = 11.3
    cube('S06_CounterFront', (0, 11.0, 0.5), (3.0, 0.62, 1.0), wood, bevel=0.04)
    for k in range(7):
        cube(f'S06_CounterSlat_{k}', (-1.25 + k * 0.415, 10.67, 0.5), (0.035, 0.03, 0.88), wood_d)
    cube('S06_CounterTop', (0, 11.15, 1.03), (3.25, 1.15, 0.08), wood_d, bevel=0.04)
    # hero dandan noodle bowl (scale 0.42)
    bowl_root = A.noodle_bowl('S06_NoodleHero', (0.0, 11.05, 1.075), scale=0.48)
    A.noodle_bowl('S06_Noodle2', (0.86, 11.3, 1.075), scale=0.30)
    # foreground chili jar + bokeh bulbs behind bowl
    cyl('S06_ChiliJar', (-0.5, 11.42, 1.2), 0.085, 0.24, mat('kz_chili_jar', '#3a1c12', rough=0.25, coat=0.5), vertices=20, bevel=0.025)
    cyl('S06_ChiliJarLid', (-0.5, 11.42, 1.33), 0.075, 0.035, mat('kz_chili_jar_lid', '#a5261a', rough=0.35), vertices=20, bevel=0.012)
    for i, (bx, by, bz, br) in enumerate([(-0.48, 12.1, 1.52, 0.045), (0.56, 12.2, 1.64, 0.055), (-0.12, 12.0, 1.82, 0.05), (0.3, 12.25, 1.46, 0.04)]):
        sphere(f'S06_BokehBulb_{i}', (bx, by, bz), br, emission_mat('kz_bokeh_bulb', '#ffc06a', 9.0), segments=12, rings=8)
    # steamer stack
    A.steamer('S06_Steamer', (-1.05, 11.2, 1.075), tiers=3, radius=0.40)
    # jars & bottles
    jar_m = mat('kz_jar', '#3a2418', rough=0.3, coat=0.4)
    for i, (jx, jy, jr, jh) in enumerate([(-1.48, 10.95, 0.13, 0.34), (1.38, 10.9, 0.11, 0.28), (1.2, 11.25, 0.09, 0.22)]):
        cyl(f'S06_Jar_{i}', (jx, jy, 1.075 + jh / 2), jr, jh, jar_m, vertices=20, bevel=0.03)
        cyl(f'S06_JarLid_{i}', (jx, jy, 1.075 + jh + 0.02), jr * 0.9, 0.04, mat('kz_jar_lid', '#8a2a1f', rough=0.4), vertices=20, bevel=0.015)
    # back wall and stall roof
    cube('S06_BackWall', (0, 13.0, 1.9), (8.5, 0.5, 3.8), brick_xz, bevel=0.04)
    warm_panel = emission_mat('kz_warm_panel', '#ffb45c', 1.4)
    for i, px in enumerate((-1.35, 1.35)):
        cube(f'S06_BackPanel_{i}', (px, 12.72, 1.95), (1.4, 0.05, 1.5), warm_panel)
        for k in range(4):
            cube(f'S06_BackLatticeV_{i}_{k}', (px - 0.5 + k * 0.33, 12.67, 1.95), (0.05, 0.06, 1.6), wood_d)
            cube(f'S06_BackLatticeH_{i}_{k}', (px, 12.66, 1.3 + k * 0.44), (1.45, 0.06, 0.05), wood_d)
    # vertical banner 担担面
    cube('S06_Banner', (1.0, 12.6, 2.35), (0.52, 0.07, 1.55), mat('kz_banner_red', '#8f1e1a', rough=0.6, emission='#5e1210', emit_strength=0.25), bevel=0.03)
    text3d('S06_BannerText', '担\n担\n面', (0.99, 12.55, 2.35), 0.38, mat('kz_banner_gold', '#f4d08a', rough=0.4, emission='#f4d08a', emit_strength=0.35), font=L.FONT_SERIF_BLACK, extrude=0.015, align='CENTER', valign='CENTER', rot=(math.pi / 2, 0, 0), spacing=1.0, line_spacing=1.02)
    # horizontal 担担面 board between panels
    cube('S06_SignH', (0, 12.68, 1.95), (1.14, 0.07, 0.44), wood_d, bevel=0.03)
    text3d('S06_SignHText', '担担面', (0, 12.63, 1.95), 0.27, mat('kz_signh_gold', '#f4d08a', rough=0.35, metal=0.5, emission='#f4d08a', emit_strength=0.4), font=L.FONT_SERIF_BLACK, extrude=0.012, align='CENTER', valign='CENTER', rot=(math.pi / 2, 0, 0), spacing=1.12)
    # stall posts + roof
    for sx in (-1.7, 1.7):
        for sy in (10.45, 12.55):
            cyl(f'S06_StallPost_{sx}_{sy}', (sx, sy, 1.55), 0.085, 2.95, wood_d, vertices=14, bevel=0.02)
    A.chinese_roof('S06_StallRoof', (0, 11.5, 3.02), 4.2, 2.5, 0.75, tile, ridge, rot_z=0.0, upturn=0.45, thickness=0.09, ribs=4)
    # hanging bulbs
    bulb_m = emission_mat('kz_bulb', '#ffd28a', 8.0)
    for i, (bx, by, bz) in enumerate([(-0.55, 10.85, 2.25), (0.55, 10.95, 2.3), (0.0, 11.6, 2.5)]):
        tube(f'S06_BulbCord_{i}', [(bx, by, 2.95), (bx, by, bz + 0.08)], 0.012, wood_d, spline='POLY', bevel_res=1)
        sphere(f'S06_Bulb_{i}', (bx, by, bz), 0.09, bulb_m, segments=14, rings=10)
        point_light(f'S06_BulbLight_{i}', (bx, by, bz - 0.05), 35, '#ffc27a', radius=0.25)
    # steam cards: steamer & bowl
    def steam(name, x, y, z, sx, sy, op, rise, ph, ns=3.0):
        c = L.mist_card(name, (x, y, z), sx, sy, '#fff1de', opacity=op, emit=1.2, noise_scale=ns, axis='Y')
        for k in range(5):
            t = k / 4.0
            lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            c.location = (x + 0.16 * math.sin(t * 5.2 + ph), y, z + rise * t)
            c.scale = (1.0 + 0.4 * t, 1.0 + 0.25 * t, 1.0)
            c.keyframe_insert('location', frame=sf(lf)); c.keyframe_insert('scale', frame=sf(lf))
        set_interp(c, 'BEZIER', 'AUTO_CLAMPED')
    steam('S06_SteamSteamer1', -1.05, 11.1, 1.75, 1.15, 1.35, 0.46, 0.9, 0.0, 2.8)
    steam('S06_SteamSteamer2', -0.85, 11.0, 2.15, 1.3, 1.5, 0.36, 0.8, 1.7, 2.4)
    steam('S06_SteamBowl1', 0.0, 11.0, 1.32, 0.62, 0.7, 0.34, 0.55, 0.8, 3.5)
    steam('S06_SteamBowl2', 0.15, 10.95, 1.6, 0.8, 0.85, 0.26, 0.6, 2.6, 3.2)
    steam('S06_SteamBowlClose', 0.06, 10.84, 1.44, 0.6, 0.62, 0.36, 0.3, 1.1, 3.8)
    # distant mist in alley
    L.mist_card('S06_AlleyMist', (0, -2.5, 1.7), 7.5, 3.0, '#ffe1c2', opacity=0.16, emit=1.05, noise_scale=1.8, axis='Y')
    # --- extra set dressing: stools, bowl stacks, chili strings, potted plants, hanging signs
    stool_m = mat('kz_stool_wood', '#6b4428', rough=0.5, noise_bump=0.15, noise_scale=12)
    for i, (sx, sy) in enumerate(((-1.6, 10.0), (1.55, 10.15), (0.4, 9.7))):
        cyl(f'S06_Stool_{i}', (sx, sy, 0.24), 0.17, 0.46, stool_m, vertices=18, radius2=0.15, bevel=0.03)
        cyl(f'S06_StoolSeat_{i}', (sx, sy, 0.48), 0.19, 0.045, wood_d, vertices=18, bevel=0.02)
    bowl_m = mat('kz_bowl_stack', '#e6e0d2', rough=0.2, coat=0.5)
    for i in range(4):
        cyl(f'S06_BowlStack_{i}', (-0.86, 11.42, 1.085 + i * 0.045), 0.095 - i * 0.004, 0.038, bowl_m, vertices=20, radius2=0.075)
    for i in range(3):
        cyl(f'S06_BowlStackB_{i}', (1.12, 11.45, 1.085 + i * 0.045), 0.085 - i * 0.004, 0.038, bowl_m, vertices=20, radius2=0.068)
    # chopstick holder
    cyl('S06_ChopPot', (0.52, 11.44, 1.16), 0.065, 0.17, mat('kz_chop_pot', '#3a2a20', rough=0.5), vertices=16, bevel=0.02)
    for k in range(5):
        a = TAU * k / 5
        cyl(f'S06_Chop_{k}', (0.52 + 0.025 * math.cos(a), 11.44 + 0.025 * math.sin(a), 1.33), 0.008, 0.26, mat('kz_chop', '#6a4a2a', rough=0.4), vertices=8, rot=(0.12 * math.cos(a), 0.12 * math.sin(a), 0))
    # strings of dried chili & corn hanging beside the stall
    chili_m = mat('kz_dried_chili', '#a8201a', rough=0.45, coat=0.15)
    corn_m = mat('kz_corn', '#e0a52e', rough=0.5)
    for k, (cx, cy) in enumerate(((1.38, 12.55), (-1.42, 12.55))):
        tube(f'S06_ChiliString_{k}', [(cx, cy, 2.9), (cx, cy, 2.05)], 0.014, mat('kz_string', '#c9a36a', rough=0.7), spline='POLY', bevel_res=1)
        for j in range(9):
            a = j * 2.4
            sphere(f'S06_Chili_{k}_{j}', (cx + 0.06 * math.cos(a), cy - 0.05, 2.82 - j * 0.085), 0.035, chili_m, scale=(0.7, 0.7, 2.1), rot=(0.3 * math.cos(a), 0.3 * math.sin(a), a), segments=10, rings=6)
        for j in range(2):
            sphere(f'S06_Corn_{k}_{j}', (cx + (0.12 if j else -0.12), cy - 0.04, 2.16 - j * 0.02), 0.055, corn_m, scale=(0.9, 0.9, 2.3), segments=12, rings=8)
    # potted plants at the gate and courtyard
    pot_m = mat('kz_pot', '#7a4a34', rough=0.6, noise_bump=0.15, noise_scale=10)
    plant_m = mat('kz_plant', '#3e6f44', rough=0.55, sss=0.1)
    for i, (px, py) in enumerate(((-1.95, -0.35), (1.95, -0.35), (-2.2, 10.4), (2.25, 10.5))):
        cyl(f'S06_Pot_{i}', (px, py, 0.26), 0.2, 0.5, pot_m, vertices=18, radius2=0.26, bevel=0.02)
        for k in range(4):
            a = TAU * k / 4 + i * 0.7
            A.leaf_cluster(f'S06_PotLeaves_{i}_{k}', (px + 0.06 * math.cos(a), py + 0.06 * math.sin(a), 0.52), n=8, length=0.5, width=0.13, mat_leaf=plant_m, seed=660 + i * 5 + k, droop=0.45, rot=(0.15 * math.cos(a), 0.15 * math.sin(a), a))
    # hanging wooden shop signs along the alley walls
    for k, (sx, sy, label) in enumerate(((-2.93, -8.3, '盖碗茶'), (-2.93, -3.0, '钟水饺'), (2.93, -5.6, '龙抄手'))):
        cube(f'S06_AlleySign_{k}', (sx, sy, 2.55), (0.06, 0.72, 0.42), wood_d, bevel=0.02)
        text3d(f'S06_AlleySignText_{k}', label, (sx + (0.04 if sx < 0 else -0.04), sy, 2.55), 0.2, mat(f'kz_alley_sign_gold_{k}', '#f0c878', rough=0.35, metal=0.5, emission='#f0c878', emit_strength=0.4), font=L.FONT_SERIF_BLACK, extrude=0.008, align='CENTER', valign='CENTER', rot=(math.pi / 2, 0, math.pi / 2 if sx < 0 else -math.pi / 2), spacing=1.1)
    # lights
    sun = sun_light('S06_Sun', (-8, -4, 11), (0, 2.5, 0.8), energy=5.0, color='#ffd39c', angle=0.04)
    area_light('S06_Fill', (3.5, -6, 4), (0, 1, 1.6), energy=240, color='#8ab4d0', size=5, shadow=False)
    area_light('S06_GateLight', (0, -2.2, 3.9), (0, -0.3, 3.0), energy=70, color='#ffe2b4', size=1.8, shadow=False)
    area_light('S06_StallKey', (0.2, 10.1, 2.7), (0.0, 11.1, 1.2), energy=220, color='#ffd09a', size=1.6, shadow=False)
    area_light('S06_BowlRim', (0.9, 11.9, 2.3), (0.0, 11.05, 1.25), energy=110, color='#ffb56a', size=1.0, shadow=False)
    # camera with continuous push, zoom and DOF ramp
    cam = add_camera('S06_Cam', lens=35, dof=True, fstop=6.3)
    tgt = empty('S06_Target', (0, -0.2, 1.82))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (0.12, -9.4, 1.62), (0, -0.2, 1.82), 35),
        (10, (0.10, -8.95, 1.62), (0, -0.2, 1.82), 35),
        (40, (0.03, -4.3, 1.62), (0, 0.6, 1.78), 42),
        (66, (0.0, -0.35, 1.62), (0, 5.8, 1.5), 50),
        (88, (0.0, 4.6, 1.58), (0, 10.5, 1.33), 62),
        (110, (0.0, 7.95, 1.57), (0, 11.05, 1.35), 74),
        (119, (0.0, 8.15, 1.56), (0, 11.05, 1.35), 76),
    ], shot['n'])
    for lf, fs in [(0, 6.3), (40, 5.6), (88, 4.0), (119, 2.8)]:
        cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert('aperture_fstop', frame=sf(lf))
    set_interp(cam.data, 'BEZIER', 'AUTO_CLAMPED')
    C.finalize_scene(shot, preview=preview, exposure=0.2)
    return scene

# ============================================================================= S07 安顺廊桥
def build_S07(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#f09a6a'), (0.10, '#b96a7a'), (0.28, '#534f88'), (0.55, '#1f3768'), (1.0, '#0a1736')], strength=0.75)
    rng = random.Random(77)
    water = water_mat('anshun_water', deep='#092c44', foam='#ffc98a', rough=0.06, bump=0.42, scale=0.25)
    plane('S07_River', (0, -6, 0), 190, 150, water)
    # materials
    stone = mat('bridge_stone', '#6f7a82', rough=0.55, noise_bump=0.25, noise_scale=5.0, coat=0.15)
    stone_d = mat('bridge_stone_dark', '#4a555e', rough=0.6, noise_bump=0.25, noise_scale=5.0)
    wood = mat('bridge_wood', '#7a3024', rough=0.48, noise_bump=0.18, noise_scale=9.0, coat=0.15)
    wood_d = mat('bridge_wood_dark', '#3f1d16', rough=0.55)
    tile = mat('bridge_tile', '#1f3a44', rough=0.45, noise_bump=0.16, noise_scale=12.0, coat=0.3)
    ridge = mat('bridge_ridge', '#c99a4a', rough=0.32, metal=0.7, emission='#c88a30', emit_strength=0.25)
    gold = mat('bridge_gold', '#e7b34a', rough=0.28, metal=0.85, emission='#b97f28', emit_strength=0.2)
    warm_glow = emission_mat('bridge_warm_glow', '#ffbe66', 5.0)
    warm_soft = emission_mat('bridge_warm_soft', '#ff9a4e', 1.55)
    lantern_red = mat('bridge_lantern_red', '#c91f17', rough=0.35, emission='#f02a12', emit_strength=1.2, coat=0.3)
    # banks
    bank_m = mat('bank_ground', '#1a2833', rough=0.8)
    cube('S07_BankL', (-55, 5, 0.6), (38, 150, 2.4), bank_m, bevel=0.2)
    cube('S07_BankR', (55, 5, 0.6), (38, 150, 2.4), bank_m, bevel=0.2)
    cube('S07_ApproachL', (-37, 0, 4.9), (6, 8.4, 1.2), stone, bevel=0.15)
    cube('S07_ApproachR', (37, 0, 4.9), (6, 8.4, 1.2), stone, bevel=0.15)
    # ---------- bridge structure
    for i, px in enumerate((-25.5, -8.4, 8.4, 25.5)):
        cube(f'S07_Pier_{i}', (px, 0, 2.45), (4.6, 8.4, 5.0), stone_d, bevel=0.3)
        cube(f'S07_PierCap_{i}', (px, 0, 5.0), (5.4, 8.9, 0.4), stone, bevel=0.2)
        # cutwater nose
        cyl(f'S07_Cutwater_{i}', (px, -4.7, 2.3), 2.0, 4.6, stone_d, vertices=4, radius2=0.4, rot=(math.pi / 2, 0, 0))
    for i, cx in enumerate((-16.95, 0.0, 16.95)):
        for sy in (-3.72, 3.72):
            torus(f'S07_Arch_{i}_{sy}', (cx, sy, -0.72), 6.05, 0.58, stone, rot=(math.pi / 2, 0, 0), major_segments=40, minor_segments=10)
            torus(f'S07_ArchTrim_{i}_{sy}', (cx, sy - 0.45 * (1 if sy < 0 else -1), -0.72), 6.05, 0.13, stone_d, rot=(math.pi / 2, 0, 0), major_segments=40, minor_segments=6)
    cube('S07_Deck', (0, 0, 5.32), (70, 7.8, 0.68), stone, bevel=0.15)
    cube('S07_DeckWood', (0, 0, 5.72), (63, 6.1, 0.14), wood_d, bevel=0.04)
    # balustrades
    for sy in (-3.78, 3.78):
        cube(f'S07_RailTop_{sy}', (0, sy, 6.48), (70, 0.24, 0.2), stone, bevel=0.06)
        cube(f'S07_RailMid_{sy}', (0, sy, 6.05), (70, 0.12, 0.12), stone_d, bevel=0.04)
        for k in range(33):
            x = -34 + k * 2.125
            cube(f'S07_BalPost_{sy}_{k}', (x, sy, 6.18), (0.22, 0.22, 0.86), stone, bevel=0.04)
            if k % 3 == 0:
                sphere(f'S07_BalLamp_{sy}_{k}', (x, sy, 6.75), 0.14, warm_glow, segments=12, rings=8)
    # corridor columns + warm panels
    col_xs = [-30 + i * 3.6 for i in range(17)]
    for cx in col_xs:
        for sy in (-2.9, 2.9):
            cyl(f'S07_Col_{cx}_{sy}', (cx, sy, 7.62), 0.16, 3.8, wood, vertices=14, bevel=0.03)
            cyl(f'S07_ColBase_{cx}_{sy}', (cx, sy, 5.95), 0.24, 0.3, stone, vertices=14, bevel=0.03)
    # beams
    for sy in (-2.9, 2.9):
        cube(f'S07_BeamTop_{sy}', (0, sy, 9.45), (62, 0.24, 0.32), wood_d, bevel=0.05)
        cube(f'S07_BeamLow_{sy}', (0, sy, 8.72), (62, 0.18, 0.18), wood, bevel=0.04)
    # warm lattice window panels on both sides (backlit)
    for i in range(16):
        x = -28.2 + i * 3.6
        for sy in (-2.88, 2.88):
            cube(f'S07_WinPanel_{i}_{sy}', (x, sy, 8.05), (2.9, 0.05, 1.05), warm_soft)
            for k in range(3):
                cube(f'S07_WinV_{i}_{sy}_{k}', (x - 0.8 + k * 0.8, sy - 0.04 * (1 if sy < 0 else -1), 8.05), (0.07, 0.06, 1.12), wood_d)
            cube(f'S07_WinH_{i}_{sy}', (x, sy - 0.045 * (1 if sy < 0 else -1), 8.05), (2.95, 0.06, 0.07), wood_d)
    # central two-tier pavilion
    for cx in (-5.4, -2.0, 2.0, 5.4):
        for sy in (-2.7, 2.7):
            cyl(f'S07_CenterCol_{cx}_{sy}', (cx, sy, 7.7), 0.22, 4.1, wood, vertices=16, bevel=0.04)
    cube('S07_CenterBeamF', (0, -2.75, 9.55), (12.0, 0.3, 0.42), wood_d, bevel=0.05)
    cube('S07_CenterBeamB', (0, 2.75, 9.55), (12.0, 0.3, 0.42), wood_d, bevel=0.05)
    A.pyramid_roof('S07_CenterRoofLow', (0, 0, 9.62), 15.8, 3.15, tile, ridge, upturn=1.15, ribs=4, thickness=0.14, finial=False)
    cube('S07_UpperDrum', (0, 0, 11.85), (5.6, 4.4, 2.3), wood, bevel=0.12)
    cube('S07_UpperDrumGlow', (0, -2.23, 11.95), (4.9, 0.06, 0.95), warm_glow)
    for k in range(6):
        cube(f'S07_UpperDrumLattice_{k}', (-2.05 + k * 0.82, -2.28, 11.95), (0.07, 0.06, 1.05), wood_d)
    A.pyramid_roof('S07_CenterRoofHigh', (0, 0, 12.95), 9.6, 2.75, tile, ridge, upturn=1.05, ribs=4, thickness=0.13, finial=True)
    # side gable roofs
    A.chinese_roof('S07_RoofLeft', (-18.3, 0, 9.1), 18.5, 8.8, 1.85, tile, ridge, rot_z=0.0, upturn=0.9, thickness=0.13, ribs=6)
    A.chinese_roof('S07_RoofRight', (18.3, 0, 9.1), 18.5, 8.8, 1.85, tile, ridge, rot_z=0.0, upturn=0.9, thickness=0.13, ribs=6)
    # end pavilion roofs
    A.pyramid_roof('S07_EndRoofL', (-31.2, 0, 9.25), 9.2, 2.35, tile, ridge, upturn=0.9, ribs=3, thickness=0.12, finial=True)
    A.pyramid_roof('S07_EndRoofR', (31.2, 0, 9.25), 9.2, 2.35, tile, ridge, upturn=0.9, ribs=3, thickness=0.12, finial=True)
    # eave warm strip lights + lanterns
    for sy in (-4.35, 4.35):
        for i in range(26):
            x = -30 + i * 2.4
            sphere(f'S07_EaveBulb_{sy}_{i}', (x, sy * 0.86, 9.28 if abs(x) > 8 else 9.55), 0.12, warm_glow, segments=10, rings=6)
    for i, lx in enumerate((-27, -21, -15, -9, -3.6, 0, 3.6, 9, 15, 21, 27)):
        for sy in (-3.2, 3.2):
            A.lantern(f'S07_Lantern_{i}_{sy}', (lx, sy, 9.05), radius=0.22, emit=1.3, light_energy=0, body_mat=lantern_red, gold_mat=gold)
    # bridge point lights (warm practicals)
    for i, lx in enumerate((-30, -21, -12, -4, 4, 12, 21, 30)):
        point_light(f'S07_BridgeLight_{i}', (lx, -1.5, 8.4), 520 if abs(lx) < 6 else 380, '#ffb45a', radius=1.2)
    point_light('S07_CenterLight', (0, -2.6, 11.2), 600, '#ffc06a', radius=1.0)
    # reflection streaks on water
    refl_cols = ['#ffb45a', '#ff8a3a', '#ffd27a', '#ff6a4a']
    for i in range(24):
        x = -32 + i * 2.8 + rng.uniform(-0.5, 0.5)
        w = rng.uniform(0.7, 1.5); h = rng.uniform(2.2, 4.2)
        c = L.mist_card(f'S07_Refl_{i}', (x, -5.5 - rng.uniform(0, 1.8), 1.25 + rng.uniform(-0.2, 0.2)), w, h, refl_cols[i % 4], opacity=0.42, emit=2.4, noise_scale=2.4, axis='Y')
        for k in range(3):
            t = k / 2.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            c.location = (x + 0.35 * math.sin(t * 4.0 + i), c.location.y, 1.25 + 0.15 * math.sin(t * 5.0 + i * 1.3))
            c.keyframe_insert('location', frame=sf(lf))
        set_interp(c, 'BEZIER', 'AUTO_CLAMPED')
    # tour boat
    boat = empty('S07_Boat', (-27, -9.5, 0.05))
    hull_m = mat('boat_hull', '#3a1f18', rough=0.4, coat=0.35)
    sphere('S07_BoatHull', (0, 0, 0.35), 1.0, hull_m, scale=(4.4, 1.25, 0.55), parent=boat)
    cube('S07_BoatDeck', (0, 0, 0.7), (7.0, 2.1, 0.16), wood, bevel=0.08, parent=boat)
    for sx in (-2.6, -0.9, 0.9, 2.6):
        for sy in (-0.85, 0.85):
            cyl(f'S07_BoatPost_{sx}_{sy}', (sx, sy, 1.45), 0.06, 1.5, wood_d, vertices=10, parent=boat)
    A.chinese_roof('S07_BoatRoof', (0, 0, 2.2), 6.2, 2.4, 0.55, tile, ridge, rot_z=0.0, upturn=0.35, thickness=0.07, ribs=3, parent=boat)
    cube('S07_BoatCabinGlow', (0, 0, 1.35), (4.6, 1.4, 0.75), warm_soft, parent=boat)
    for sx in (-2.4, -0.8, 0.8, 2.4):
        sphere(f'S07_BoatLantern_{sx}', (sx, -1.1, 1.85), 0.14, emission_mat('boat_lantern', '#ff5a2a', 8.0), parent=boat, segments=12, rings=8)
    for i, (sx, sy, colr, op) in enumerate([(0, -1.2, '#ffb45a', 0.45), (-2.0, -1.0, '#ff8a3a', 0.38), (2.0, -1.0, '#ffd27a', 0.38)]):
        c = L.mist_card(f'S07_BoatRefl_{i}', (sx, sy, 0.65), 2.2, 1.7, colr, opacity=op, emit=2.2, noise_scale=2.5, axis='Y', parent=boat)
    bl = point_light('S07_BoatLight', (0, 0, 2.2), 320, '#ffb45a', radius=0.8, shadow=False); bl.parent = boat
    boat.location = (-33.0, -10.0, 0.05); boat.keyframe_insert('location', frame=sf(-HANDLE))
    boat.location = (-32.0, -10.0, 0.05); boat.keyframe_insert('location', frame=sf(0))
    boat.location = (1.0, -9.5, 0.05); boat.keyframe_insert('location', frame=sf(shot['n'] - 1 + HANDLE))
    set_interp(boat, 'BEZIER', 'AUTO_CLAMPED')
    # ---------- background city
    win_lit = emission_mat('s07_win_warm', '#ffc27a', 3.6)
    win_lit2 = emission_mat('s07_win_cool', '#9fd2f0', 2.8)
    win_dark = mat('s07_win_dark', '#0e1a28', rough=0.2, metal=0.4)
    facades = [mat('s07_fac_a', '#1a2a3a', rough=0.25, metal=0.45, coat=0.25), mat('s07_fac_b', '#24384a', rough=0.3, metal=0.35), mat('s07_fac_c', '#2e2a3c', rough=0.4)]
    # riverside low bars on right bank (Jiuyan Bridge)
    neon_m = [emission_mat('s07_neon_m', '#ff3a9a', 5.0), emission_mat('s07_neon_c', '#36c8ff', 5.0), emission_mat('s07_neon_a', '#ffa63a', 5.0)]
    for i in range(9):
        x = 39 + (i % 3) * 4.2; y = -18 + i * 5.4
        b = A.city_building(f'S07_BarR_{i}', (x, y, 1.8), 4.0, 4.6, rng.uniform(6.5, 10.5), facades[i % 3], win_lit if i % 2 else win_lit2, win_dark, cols=2, rows=3, lit_ratio=0.7, seed=700 + i, bevel=0.2, roof_detail=True)
        cube(f'S07_NeonSignR_{i}', (x - 2.05, y, 6.3), (0.08, 2.4, 0.45), neon_m[i % 3], parent=None)
        if i % 2 == 0:
            point_light(f'S07_BarLight_{i}', (x - 3.0, y, 5.5), 160, ['#ff3a9a', '#36c8ff', '#ffa63a'][i % 3], radius=0.5)
    for i in range(7):
        x = -39 - (i % 3) * 4.2; y = -14 + i * 6.2
        A.city_building(f'S07_BarL_{i}', (x, y, 1.8), 4.2, 4.8, rng.uniform(6, 9.5), facades[(i + 1) % 3], win_lit, win_dark, cols=2, rows=3, lit_ratio=0.55, seed=750 + i, bevel=0.2)
        if i % 3 == 0:
            cube(f'S07_NeonSignL_{i}', (x + 2.15, y, 5.9), (0.08, 2.0, 0.4), neon_m[(i + 1) % 3])
    # far skyline behind bridge
    for i in range(30):
        x = rng.uniform(-78, 78); y = rng.uniform(44, 105)
        if abs(x) < 12 and y < 62:
            y += 22
        w = rng.uniform(7, 12); d = rng.uniform(7, 11); h = rng.uniform(14, 34) * (1.2 if abs(x) > 25 else 0.75)
        A.city_building(f'S07_City_{i}', (x, y, 0.5), w, d, h, facades[i % 3], win_lit if i % 3 else win_lit2, win_dark, cols=int(w / 2.2), rows=int(h / 2.6), lit_ratio=rng.uniform(0.3, 0.55), seed=800 + i, bevel=0.2)
    # stars
    star_m = emission_mat('s07_star', '#cfe4ff', 3.0)
    for i in range(55):
        x = rng.uniform(-120, 120); z = rng.uniform(55, 120); y = rng.uniform(150, 210)
        sphere(f'S07_star_{i}', (x, y, z), rng.uniform(0.15, 0.35), star_m, segments=6, rings=4)
    # low mist over water
    L.mist_card('S07_MistFar', (0, 34, 7), 150, 16, '#6f86b8', opacity=0.30, emit=0.7, noise_scale=0.9, axis='Y')
    L.mist_card('S07_MistWater', (0, -3, 1.0), 90, 4.5, '#9fb6d8', opacity=0.16, emit=0.8, noise_scale=1.4, axis='Y')
    L.mist_card('S07_MistSide', (36, 8, 4.0), 40, 12, '#5a6fa8', opacity=0.20, emit=0.7, noise_scale=1.1, axis='Y')
    L.mist_card('S07_MistCity', (0, 52, 14), 150, 26, '#6d7fb0', opacity=0.26, emit=0.7, noise_scale=0.8, axis='Y')
    # lights
    moon = sun_light('S07_Moon', (30, 50, 60), (0, 0, 4), energy=1.2, color='#8fb8ff', angle=0.08)
    area_light('S07_SkyFill', (-20, -30, 22), (0, 0, 6), energy=9000, color='#5f84c8', size=30, size_y=20, shadow=False)
    area_light('S07_WarmWash', (0, -12, 12), (0, 0, 7), energy=6500, color='#ffb066', size=30, size_y=6, shadow=False)
    # camera
    cam = add_camera('S07_Cam', lens=24, dof=True, fstop=2.8)
    tgt = empty('S07_Target', (-1, 0, 6.4))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (-25, -29.5, 4.1), (-1, 0, 6.3), 24),
        (10, (-23.4, -29.0, 3.98), (-1, 0, 6.3), 24),
        (60, (-7.2, -27.5, 3.35), (0, 0, 6.4), 24),
        (110, (7.4, -26.7, 3.05), (0, 0, 6.35), 24),
        (119, (8.9, -26.3, 3.0), (0, 0, 6.35), 24),
    ], shot['n'])
    C.finalize_scene(shot, preview=preview, exposure=0.35)
    return scene

# ============================================================================= S08 熊猫竹林
def build_S08(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#eef0dc'), (0.22, '#c6dccb'), (0.5, '#7ba9a2'), (1.0, '#2f5d65')], strength=0.9)
    rng = random.Random(88)
    moss = mat('panda_moss', '#3d522c', rough=0.9, noise_bump=0.45, noise_scale=5.0)
    moss2 = mat('panda_moss_light', '#58723a', rough=0.85, noise_bump=0.4, noise_scale=6.0)
    rock_m = mat('panda_rock', '#4a5148', rough=0.8, noise_bump=0.4, noise_scale=5.0)
    stalk_m = mat('panda_bamboo_stalk', '#7aa442', rough=0.4, coat=0.2, noise_bump=0.1, noise_scale=20.0)
    leaf_m = mat('panda_bamboo_leaf', '#3f8a3f', rough=0.5, sss=0.16)
    leaf_m2 = mat('panda_bamboo_leaf2', '#6aa544', rough=0.5, sss=0.16)
    fern_m = mat('panda_fern', '#4f8a3a', rough=0.55, sss=0.12)
    # ground
    plane('S08_Ground', (0, 3, 0), 44, 44, moss)
    # moss mounds / rocks
    for i, (mx, my, mr, mh) in enumerate([(0.6, 0.5, 1.3, 0.28), (-1.2, -0.6, 1.0, 0.22), (1.8, -1.0, 0.9, 0.18), (-2.5, 1.5, 1.4, 0.3)]):
        ico(f'S08_mossmound_{i}', (mx, my, 0.02), mr, moss2 if i % 2 else moss, subdiv=2, scale=(1.0, 0.85, mh))
    for i, (rx, ry, rr) in enumerate([(2.4, 1.8, 0.45), (-2.8, 0.8, 0.38), (2.0, -1.8, 0.3), (-1.9, 2.5, 0.5)]):
        ico(f'S08_rock_{i}', (rx, ry, 0.15), rr, rock_m, subdiv=1, scale=(1.1, 0.9, 0.7))
    # pandas
    adult, parts = A.panda_adult('S08_Adult', (0.55, 0.2, 0.05), scale=1.08, rot_z=-0.14, seed=8)
    cub = A.panda_cub('S08_Cub', (-1.28, -0.55, 0.04), scale=0.98, rot_z=0.22)
    # animate adult gentle bob + head nod
    for lf, dz, nod in [(-HANDLE, 0.0, 0.0), (0, 0.0, 0.0), (30, 0.025, 0.05), (58, 0.0, 0.09), (88, 0.02, 0.03), (119, 0.01, 0.07), (shot['n'] + HANDLE - 1, 0.01, 0.07)]:
        adult.location = (0.55, 0.2, 0.05 + dz); adult.keyframe_insert('location', frame=sf(lf))
        parts['head'].rotation_euler = (nod, 0, -0.05 + nod * 0.4); parts['head'].keyframe_insert('rotation_euler', frame=sf(lf))
    set_interp(adult, 'BEZIER', 'AUTO_CLAMPED'); set_interp(parts['head'], 'BEZIER', 'AUTO_CLAMPED')
    # animate cub rolling / tumbling on moss
    for lf, x, z, ry, rz in [(-HANDLE, -1.28, 0.04, -0.35, 0.22), (0, -1.28, 0.04, -0.35, 0.22), (26, -1.20, 0.16, 0.22, 0.35), (50, -1.05, 0.06, 0.62, 0.15), (76, -1.16, 0.13, 0.15, 0.05), (100, -1.24, 0.05, -0.25, 0.18), (119, -1.22, 0.06, -0.12, 0.2), (shot['n'] + HANDLE - 1, -1.22, 0.06, -0.12, 0.2)]:
        cub.location = (x, -0.55, z); cub.rotation_euler = (0.12, ry, rz)
        cub.keyframe_insert('location', frame=sf(lf)); cub.keyframe_insert('rotation_euler', frame=sf(lf))
    set_interp(cub, 'BEZIER', 'AUTO_CLAMPED')
    # ---------- bamboo scatter via Geometry Nodes
    coll = bpy.data.collections.new('S08_BambooColl'); scene.collection.children.link(coll)
    def move_tree(root):
        for o in [root] + list(root.children_recursive):
            for c in list(o.users_collection):
                c.objects.unlink(o)
            coll.objects.link(o)
    for i in range(3):
        r = A.bamboo_instance(f'S08_bvar_{i}', (0, 0, 0), height=9.2 + i * 0.9, seed=880 + i, mat_stalk=stalk_m, mat_leaf=leaf_m if i % 2 == 0 else leaf_m2, mat_leaf2=leaf_m2, lean=0.45)
        move_tree(r)
    scatter = L.make_scatter_plane('S08_BambooScatter', (0, 12.6, 0.03), 36, 19, 0.15, 'S08_BambooColl', seed=88, scale_min=0.8, scale_max=1.35, rot_max_z=6.283)
    # hero bamboo near pandas
    for i, (bx, by, bh, sd) in enumerate([(-3.5, 0.9, 8.6, 81), (-3.0, 2.5, 9.8, 82), (3.5, 1.2, 9.2, 83), (3.9, 3.0, 10.2, 84), (-4.3, 4.0, 9.4, 85), (2.8, 3.8, 8.8, 86), (-4.7, -0.8, 8.2, 87), (4.5, -0.2, 9.0, 88)]):
        A.bamboo_stalk(f'S08_HeroBamboo_{i}', (bx, by, 0), height=bh, radius=0.075, seed=sd, mat_stalk=stalk_m, mat_leaf=leaf_m if i % 2 else leaf_m2, nodes=True, clusters=5, lean=rng.uniform(0.15, 0.55), rot_z=rng.uniform(0, TAU))
    # overhead foreground leaves (frame top-left / top-right)
    for i, (lx, ly, lz, rot) in enumerate([(-2.6, -2.4, 3.9, 0.3), (-3.2, -1.4, 4.5, 1.2), (2.9, -1.6, 4.4, 2.0), (-1.8, -3.0, 3.5, 0.8)]):
        A.leaf_cluster(f'S08_ForegroundLeaves_{i}', (lx, ly, lz), n=9, length=0.62, width=0.12, mat_leaf=leaf_m if i % 2 else leaf_m2, seed=810 + i, droop=0.45, rot=(rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rot))
    # ferns and grass
    for i in range(34):
        x = rng.uniform(-4.5, 4.5); y = rng.uniform(-2.5, 5.5)
        if (x - 0.55) ** 2 + (y - 0.2) ** 2 < 1.6 ** 2 or (x + 1.28) ** 2 + (y + 0.55) ** 2 < 0.85 ** 2:
            continue
        A.leaf_cluster(f'S08_Fern_{i}', (x, y, 0.04), n=7, length=rng.uniform(0.28, 0.46), width=0.085, mat_leaf=fern_m if i % 3 else leaf_m2, seed=850 + i, droop=0.25, rot=(rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), rng.uniform(0, TAU)))
    # ---------- Tyndall light beams (soft emissive cones)
    beam_m = L.soft_alpha_mat('S08_beam', '#ffe6b4', opacity=0.22, emit=1.55, noise_scale=1.6, axis='Z')
    def beam(name, p0, p1, r0, r1):
        p0 = Vector(p0); p1 = Vector(p1); v = p1 - p0; length = v.length; mid = (p0 + p1) / 2
        ob = cyl(name, tuple(mid), r0, length, beam_m, vertices=28, radius2=r1, caps=False)
        ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = v.to_track_quat('Z', 'Y')
        return ob
    for i, (p0, p1, r0, r1) in enumerate([((-6.0, 5.2, 9.8), (-2.9, 2.4, 0.5), 0.30, 1.3), ((-4.2, 6.2, 10.2), (0.6, 3.0, 0.4), 0.26, 1.2), ((-7.4, 4.6, 9.2), (-4.4, 2.4, 0.4), 0.28, 1.15), ((2.8, 6.6, 10.0), (3.0, 2.8, 0.5), 0.24, 1.0)]):
        beam(f'S08_Beam_{i}', p0, p1, r0, r1)
    # mist layers
    mist_specs = [(0, 11.5, 3.8, 32, 11, '#e6f0e2', 0.46, 1.0), (-2, 6.5, 2.3, 20, 6.5, '#e2eedf', 0.30, 1.4), (0, -3.4, 0.6, 12, 2.2, '#eaf2e6', 0.22, 1.8), (3.5, 9, 5.5, 18, 8, '#e8f1e4', 0.36, 1.1)]
    for i, (x, y, z, sx, sy, colr, op, ns) in enumerate(mist_specs):
        c = L.mist_card(f'S08_Mist_{i}', (x, y, z), sx, sy, colr, opacity=op, emit=1.15, noise_scale=ns, axis='Y')
        for k in range(3):
            t = k / 2.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            c.location = (x + 0.7 * math.sin(t * 3.0 + i * 1.2), y, z)
            c.keyframe_insert('location', frame=sf(lf))
        set_interp(c, 'BEZIER', 'AUTO_CLAMPED')
    # floating dust motes in light
    dust_m = emission_mat('S08_dust', '#fff0c8', 4.5)
    for i in range(36):
        x = rng.uniform(-2.5, 2.0); y = rng.uniform(-1.5, 3.0); z = rng.uniform(0.8, 3.6)
        sphere(f'S08_mote_{i}', (x, y, z), rng.uniform(0.008, 0.018), dust_m, segments=6, rings=4)
    # lights
    sun = sun_light('S08_Sun', (-8, 6.5, 12), (0, 0.2, 1.0), energy=4.6, color='#ffe2aa', angle=0.035)
    area_light('S08_Fill', (3.5, -8, 4.5), (0, 0, 1.3), energy=320, color='#c4e8dc', size=6, shadow=False)
    area_light('S08_Rim', (4.5, 5.5, 4.2), (0.3, 0.2, 1.5), energy=360, color='#ffd08a', size=4, shadow=False)
    spot_light('S08_BackRim', (1.5, 3.0, 5.0), (0.3, 0.1, 1.5), energy=420, color='#fff0c0', size=40, blend=0.6, radius=0.5)
    # camera
    cam = add_camera('S08_Cam', lens=55, dof=True, fstop=2.8)
    tgt = empty('S08_Target', (0.0, 0.15, 1.36))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (-3.6, -10.5, 1.62), (0.0, 0.15, 1.4), 55),
        (10, (-3.46, -10.1, 1.6), (0.0, 0.15, 1.4), 56),
        (60, (-2.62, -9.2, 1.5), (0.02, 0.15, 1.46), 64),
        (110, (-2.0, -8.65, 1.44), (0.05, 0.15, 1.54), 70),
        (119, (-1.92, -8.55, 1.42), (0.05, 0.15, 1.54), 72),
    ], shot['n'])
    C.finalize_scene(shot, preview=preview, exposure=0.28)
    return scene
