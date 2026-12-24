# -*- coding: utf-8 -*-
"""Scene builders S09–S16 for 《成都 · 烟火与雪山》."""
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

# ============================================================================= S09 青城天下幽
def build_S09(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#ffd9a8'), (0.18, '#f4b98e'), (0.40, '#a8b3b6'), (0.68, '#57798e'), (1.0, '#22445f')], strength=0.95)
    sphere('S09_SunDisc', (-48, 165, 52), 11, emission_mat('s09_sun', '#ffd18a', 16.0), segments=24, rings=12)
    sun = sun_light('S09_Sun', (-50, 70, 70), (0, 6, 12), energy=5.0, color='#ffcf96', angle=0.035)
    area_light('S09_Fill', (30, -25, 34), (0, 6, 12), energy=16000, color='#8fb9d8', size=35, size_y=25, shadow=False)
    area_light('S09_WarmSide', (-30, -18, 26), (0, 6, 13), energy=14000, color='#ffd2a0', size=22, size_y=18, shadow=False)
    rng = random.Random(99)
    rock_d = C.strata_rock_mat('qc_rock_dark', ['#1d3732', '#26463d', '#2b5148', '#365e50', '#25433a'], freq=3.6, warp=5.2, rough=0.9, bump=0.4, noise_scale=1.8, strata_mix=0.62, base_col='#27483e')
    rock_m = C.strata_rock_mat('qc_rock_mid', ['#2c4f42', '#385e4e', '#416b5a', '#4c7662', '#335749'], freq=3.4, warp=5.0, rough=0.9, bump=0.4, noise_scale=1.6, strata_mix=0.58, base_col='#3a5f50')
    rock_l = C.strata_rock_mat('qc_rock_light', ['#44664f', '#52755c', '#5d8269', '#6a8f72', '#4c6e55'], freq=3.2, warp=4.8, rough=0.88, bump=0.38, noise_scale=1.4, strata_mix=0.55, base_col='#4f7460')
    # mountains: [x, y, radius, height, mat, scale, seed, jag]
    peaks = [
        (-8.5, 7.0, 9.5, 23.0, rock_m, (1.0, 0.85, 1.0), 91, 0.2),     # waterfall cliff
        (2.5, 10.5, 15.5, 27.5, rock_d, (1.0, 0.9, 1.0), 92, 0.24),     # temple peak
        (-24, 28, 20, 34, rock_m, (1.25, 0.8, 1.0), 93, 0.22),
        (25, 31, 21, 31, rock_d, (1.3, 0.8, 1.0), 94, 0.22),
        (-44, 52, 26, 36, rock_l, (1.3, 0.8, 1.0), 95, 0.2),
        (46, 55, 25, 33, rock_m, (1.3, 0.8, 1.0), 96, 0.2),
        (5, 48, 24, 38, rock_l, (1.4, 0.8, 1.0), 97, 0.22),
        (-15, -1.5, 7.5, 10.5, rock_m, (1.1, 0.9, 1.0), 98, 0.22),
        (15, 0.5, 8.0, 12.0, rock_d, (1.1, 0.9, 1.0), 99, 0.22),
    ]
    for i, (mx, my, mr, mh, mm, sc, sd, jg) in enumerate(peaks):
        C.mountain_peak(f'S09_mtn_{i}', (mx, my, -1), mr, mh, mm, seed=sd, scale=sc, jag=max(jg, 0.42) + 0.06 * (i % 3), levels=14, segments=36, peak_shift=0.16 + 0.04 * (i % 4))
    # secondary summits & shoulder ridges for multi-peak silhouettes
    sub_specs = [(-19, 24, 11, 22, rock_m, 191), (14, 24, 10, 19, rock_d, 192), (-34, 44, 14, 24, rock_l, 193),
                 (35, 46, 13, 22, rock_m, 194), (-4, 40, 12, 25, rock_d, 195), (-50, 44, 13, 20, rock_l, 196), (52, 48, 12, 19, rock_m, 197)]
    for i, (mx, my, mr, mh, mm, sd) in enumerate(sub_specs):
        C.mountain_peak(f'S09_submtn_{i}', (mx, my, -1.5), mr, mh, mm, seed=sd, scale=(1.15, 0.85, 1.0), jag=0.5, levels=12, segments=32, peak_shift=0.22)
    # forest clusters on slopes
    tree_mats = [mat('qc_tree_d', '#1e4436', rough=0.85), mat('qc_tree_m', '#2c5a44', rough=0.85), mat('qc_tree_l', '#3f7050', rough=0.85)]
    for i, (mx, my, mr, mh, mm, sc, sd, jg) in enumerate(peaks):
        if i == 0: continue
        near_temple = (i == 1)
        C.trees_on_peak(f'S09_trees_{i}', (mx, my, -1), mr, mh, 14 if near_temple else (30 if mh > 24 else 14), tree_mats, seed=910 + i, scale=(sc[0], sc[1]), tree_h=(0.9, 1.9) if near_temple else (1.7, 3.3), spread=0.60 if near_temple else 0.86, zmin=0.12 if near_temple else 0.16, mtn_seed=sd, jag=max(jg, 0.42) + 0.06 * (i % 3), peak_shift=0.16 + 0.04 * (i % 4))
    # clouds sea
    cloud_a = C.soft_cloud_mat('qc_cloud_warm', '#f4e3d2', emit=0.45)
    cloud_b = C.soft_cloud_mat('qc_cloud_cool', '#d3e0e4', emit=0.4)
    C.cloud_bank('S09_cloud_front', (0, 2.5, 1.6), 66, 16, 4.6, 38, cloud_a, seed=31, puff_r=(1.8, 4.2))
    C.cloud_bank('S09_cloud_mid', (-8, 18, 2.6), 104, 19, 5.4, 36, cloud_b, seed=32, puff_r=(2.4, 5.4))
    C.cloud_bank('S09_cloud_back', (10, 36, 3.4), 124, 20, 5.8, 32, cloud_a, seed=33, puff_r=(2.6, 5.8))
    C.cloud_bank('S09_cloud_right', (26, 6, 1.8), 28, 12, 3.8, 16, cloud_b, seed=34, puff_r=(1.8, 3.8))
    # temple on center peak (z ~ 25.2)
    tx, ty, tz = 2.8, 10.0, 25.0
    stone_m = mat('qc_temple_stone', '#cfc8b8', rough=0.7, noise_bump=0.15)
    red_m = mat('qc_temple_red', '#a62b22', rough=0.5, noise_bump=0.1)
    roof_m = mat('qc_temple_tile', '#25424a', rough=0.45, coat=0.25)
    ridge_m = mat('qc_temple_ridge', '#d9a64a', rough=0.3, metal=0.75, emission='#b8842e', emit_strength=0.2)
    win_m = emission_mat('qc_temple_window', '#ffc978', 3.4)
    cube('S09_TempleBase', (tx, ty, tz + 0.3), (6.0, 4.2, 0.6), stone_m, bevel=0.12)
    cube('S09_TempleHall1', (tx, ty, tz + 1.55), (4.4, 3.0, 2.0), red_m, bevel=0.08)
    cube('S09_TempleHall1White', (tx, ty - 1.52, tz + 1.1), (3.6, 0.08, 1.1), stone_m)
    cube('S09_TempleWin1', (tx, ty - 1.57, tz + 1.65), (2.6, 0.06, 0.65), win_m)
    for k in range(4):
        cube(f'S09_TempleLattice1_{k}', (tx - 0.9 + k * 0.6, ty - 1.61, tz + 1.65), (0.07, 0.05, 0.72), red_m)
    A.pyramid_roof('S09_TempleRoof1', (tx, ty, tz + 2.55), 7.2, 1.9, roof_m, ridge_m, upturn=0.95, ribs=4, thickness=0.1, finial=False)
    cube('S09_TempleHall2', (tx, ty, tz + 4.05), (2.8, 2.0, 1.6), red_m, bevel=0.06)
    cube('S09_TempleWin2', (tx, ty - 1.03, tz + 4.1), (1.7, 0.05, 0.55), win_m)
    A.pyramid_roof('S09_TempleRoof2', (tx, ty, tz + 4.85), 4.6, 1.55, roof_m, ridge_m, upturn=0.8, ribs=4, thickness=0.09, finial=True)
    # side pavilion
    cube('S09_TempleSide', (tx + 4.4, ty + 0.8, tz + 1.3), (2.0, 1.8, 2.2), red_m, bevel=0.06)
    cube('S09_TempleSideWin', (tx + 4.4, ty - 0.12, tz + 1.45), (1.2, 0.05, 0.6), win_m)
    A.pyramid_roof('S09_TempleSideRoof', (tx + 4.4, ty + 0.8, tz + 2.4), 3.4, 1.35, roof_m, ridge_m, upturn=0.7, ribs=3, thickness=0.08, finial=True)
    # stone steps from temple
    for k in range(6):
        cube(f'S09_TempleStep_{k}', (tx - 0.5, ty - 2.4 - k * 0.35, tz - 0.05 - k * 0.18), (1.8, 0.38, 0.16), stone_m, bevel=0.04)
    # dark wet rock cliff behind the waterfall
    cliff_m = C.strata_rock_mat('qc_wf_cliff', ['#1c3330', '#274442', '#335450', '#2b4a45', '#213b37'], freq=4.0, warp=4.6, rough=0.78, bump=0.42, noise_scale=1.6, strata_mix=0.8, base_col='#2a4643')
    # waterfall cliff as a compact heightfield rock buttress (jagged, layered) in front of the main peak
    C.mountain_peak('S09_WFCliff', (-9.4, 4.7, -0.6), 3.7, 15.8, cliff_m, seed=955, scale=(1.28, 0.86, 1.0), jag=0.52, levels=12, segments=30, peak_shift=0.18)
    for k, (cx, cy, cz, cw, cd, ch) in enumerate(((-11.2, 1.4, 1.6, 1.5, 1.2, 1.4), (-7.6, 1.3, 1.2, 1.3, 1.1, 1.1), (-9.5, 0.8, 1.0, 1.6, 1.2, 0.9))):
        ico(f'S09_WFCliffBase_{k}', (cx, cy, cz), 1.0, cliff_m, subdiv=2, scale=(cw, cd, ch))
    for k in range(5):
        ico(f'S09_WFRock_{k}', (-10.4 + k * 0.55 + rng.uniform(-0.2, 0.2), 0.6 + rng.uniform(-0.3, 0.3), 5.3 + rng.uniform(-0.3, 0.3)), rng.uniform(0.5, 0.9), mat('qc_wf_rock', '#3a4a46', rough=0.75, noise_bump=0.4, noise_scale=2.0), subdiv=1, scale=(1.2, 0.9, 0.7))
    # waterfall ribbon on left cliff
    wf_m = mat('qc_waterfall', '#bcdcea', rough=0.08, emission='#b6dcee', emit_strength=0.6, coat=0.55, noise_bump=0.5, noise_scale=4.0)
    wf_x0, wf_y0 = -9.3, 1.2
    verts, faces = [], []
    nseg = 14
    for i in range(nseg + 1):
        t = i / nseg
        z = 14.7 - 9.3 * t
        x = wf_x0 + 0.5 * math.sin(t * 3.4) - 0.18 * t
        y = wf_y0 - 0.42 * t
        w = 0.24 + 0.42 * t
        verts.extend([(x - w, y, z), (x + w, y, z)])
    for i in range(nseg):
        a = i * 2
        faces.append((a, a + 1, a + 3, a + 2))
    wf = mesh_obj('S09_Waterfall', verts, faces, wf_m, smooth_shade=True)
    # foam mist at waterfall base
    for i, (fx, fy, fz, fsx, fsy, op) in enumerate([(-10.2, 1.0, 5.3, 3.6, 3.6, 0.55), (-9.0, 0.5, 6.0, 4.6, 4.2, 0.46), (-11.2, 0.7, 6.8, 3.2, 3.2, 0.4), (-9.8, 0.3, 8.0, 2.8, 2.6, 0.28)]):
        c = L.mist_card(f'S09_WaterfallMist_{i}', (fx, fy, fz), fsx, fsy, '#f2f7fa', opacity=op, emit=1.1, noise_scale=2.4, axis='Y')
    # waterfall streak tubes
    for k in range(7):
        off = (k - 3) * 0.17
        pts = [(-9.3 + 0.5 * math.sin(t * 3.4) - 0.18 * t + off * (0.6 + 0.5 * t), 1.02 - 0.42 * t, 14.6 - 9.2 * t) for t in [0, 0.2, 0.4, 0.6, 0.8, 1.0]]
        tube(f'S09_WaterStreak_{k}', pts, 0.024, emission_mat('qc_wf_streak', '#eefaff', 2.2), bevel_res=2, radii=[0.5, 0.85, 1.0, 0.9, 0.8, 0.45])
    # pine foreground branch (top-left)
    # pines on slopes near temple
    pine_m = mat('qc_pine_small', '#24493c', rough=0.7)
    for i in range(18):
        px = tx + rng.uniform(-9, 8); py = ty + rng.uniform(-4.5, 3.5)
        pz = tz - 3.5 - rng.uniform(0, 9)
        h = rng.uniform(1.2, 2.6)
        cone(f'S09_pine_{i}', (px, py, pz), h * 0.32, h, pine_m, vertices=8)
    # mist cards between peaks
    mist_specs = [(-16, 11, 12, 34, 11, '#f2dcc6', 0.36, 1.0), (18, 16, 13, 38, 12, '#e4e6e2', 0.34, 1.0), (0, 24, 14, 70, 14, '#f6e2cc', 0.38, 0.8), (-4, 3.5, 8, 26, 7, '#e9eef0', 0.26, 1.3)]
    for i, (x, y, z, sx, sy, colr, op, ns) in enumerate(mist_specs):
        c = L.mist_card(f'S09_Mist_{i}', (x, y, z), sx, sy, colr, opacity=op, emit=1.15, noise_scale=ns, axis='Y')
        for k in range(3):
            t = k / 2.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            c.location = (x + 1.4 * math.sin(t * 3.0 + i * 1.4), y, z)
            c.keyframe_insert('location', frame=sf(lf))
        set_interp(c, 'BEZIER', 'AUTO_CLAMPED')
    # birds
    bird_m = mat('qc_bird', '#1e2a2e', rough=0.8)
    for i in range(5):
        bx = -18 + i * 5 + rng.uniform(-2, 2); bz = 23 + rng.uniform(-3, 4); by = 14 + rng.uniform(-2, 3)
        r = empty(f'S09_bird_{i}', (bx, by, bz))
        verts = [(-0.2, 0, 0.08), (0, 0, 0), (0.2, 0, 0.08), (0, 0, 0.02)]
        mesh_obj(f'S09_birdmesh_{i}', verts, [(0, 1, 3), (1, 2, 3)], bird_m, parent=r)
        for k in range(3):
            t = k / 2.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            r.location = (bx + 8 * (t - 0.5), by, bz + 1.5 * math.sin(t * 4 + i))
            r.keyframe_insert('location', frame=sf(lf))
        set_interp(r, 'BEZIER', 'AUTO_CLAMPED')
    # sun glow card
    L.mist_card('S09_SunGlow', (-46, 150, 50), 42, 34, '#ffc27a', opacity=0.35, emit=2.0, noise_scale=0.8, axis='Y')
    # camera
    cam = add_camera('S09_Cam', lens=24, dof=True, fstop=5.6)
    tgt = empty('S09_Target', (-1, 6, 14.6))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (-19.5, -42.0, 15.4), (-1, 6, 14.6), 24),
        (10, (-18.0, -41.2, 15.5), (-1, 6, 14.6), 24),
        (50, (-7.2, -37.5, 15.6), (0, 6, 14.7), 24),
        (86, (3.8, -34.2, 15.8), (1, 7, 14.9), 24),
        (95, (5.0, -33.2, 15.9), (1, 7, 15.0), 24),
    ], shot['n'])
    C.finalize_scene(shot, preview=preview, exposure=0.2)
    return scene

# ============================================================================= S10 都江堰
def build_S10(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#f7e7c8'), (0.2, '#cfe6e8'), (0.5, '#8dc4dd'), (1.0, '#3a7eb0')], strength=1.0)
    rng = random.Random(1010)
    sun = sun_light('S10_Sun', (-28, -34, 46), (0, 2, 2), energy=4.3, color='#fff0d2', angle=0.045)
    area_light('S10_Fill', (26, -8, 26), (0, 2, 2), energy=12000, color='#9fd4f0', size=30, shadow=False)
    # river with animated bump mapping
    wm = water_mat('minjiang', deep='#0a6470', foam='#b4eeee', rough=0.05, bump=0.62, scale=0.17)
    plane('S10_River', (0, 5, 0), 110, 130, wm)
    for node in wm.node_tree.nodes:
        if node.type == 'MAPPING':
            node.inputs['Location'].default_value = (0, 0, 0); node.inputs['Location'].keyframe_insert('default_value', frame=sf(-HANDLE))
            node.inputs['Location'].default_value = (0, 5.0, 0); node.inputs['Location'].keyframe_insert('default_value', frame=sf(shot['n'] + HANDLE - 1))
            for fc in L.iter_fcurves(wm.node_tree):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
    # banks
    bank_m = mat('dj_bank_green', '#47754d', rough=0.85, noise_bump=0.3, noise_scale=1.0)
    bank_rock = mat('dj_bank_rock', '#5a6e6a', rough=0.8, noise_bump=0.3, noise_scale=2.0)
    cube('S10_BankL', (-56, 10, 0.8), (36, 130, 2.6), bank_m, bevel=0.5)
    cube('S10_BankR', (56, 10, 0.8), (36, 130, 2.6), bank_m, bevel=0.5)
    cube('S10_BankLedgeL', (-38.2, 10, 0.5), (1.8, 130, 2.2), bank_rock, bevel=0.3)
    cube('S10_BankLedgeR', (38.2, 10, 0.5), (1.8, 130, 2.2), bank_rock, bevel=0.3)
    # ---------- Yuzui levee (tip at y=3, widening downstream to -30)
    stone = mat('dj_levee_stone', '#b8b2a2', rough=0.65, noise_bump=0.3, noise_scale=2.0)
    stone_d = mat('dj_levee_stone_d', '#8e8c82', rough=0.7, noise_bump=0.3, noise_scale=2.5)
    grass_m = mat('dj_levee_grass', '#4f7d47', rough=0.85, noise_bump=0.3, noise_scale=3.0)
    ys = [3.0 - i * 1.1 for i in range(31)]  # 3.0 down to -30
    def halfw(y):
        t = max(0.0, min(1.0, (3.0 - y) / 33.0))
        return 0.14 + 4.4 * (t ** 1.35)
    verts, faces = [], []
    for y in ys:
        w = halfw(y)
        verts.extend([(-w, y, 0.0), (-w * 0.62, y, 2.15), (w * 0.62, y, 2.15), (w, y, 0.0)])
    for i in range(len(ys) - 1):
        a = i * 4; b = (i + 1) * 4
        faces.append((a, a + 1, b + 1, b))
        faces.append((a + 1, a + 2, b + 2, b + 1))
        faces.append((a +2, a + 3, b + 3, b + 2))
    levee = mesh_obj('S10_YuzuiLevee', verts, faces, stone, smooth_shade=False)
    # top grass strip + stone rim
    verts2, faces2 = [], []
    for y in ys:
        w = halfw(y)
        verts2.extend([(-w * 0.46, y, 2.18), (w * 0.46, y, 2.18)])
    for i in range(len(ys) - 1):
        a = i * 2; b = (i + 1) * 2
        faces2.append((a, a + 1, b + 1, b))
    mesh_obj('S10_YuzuiGrass', verts2, faces2, grass_m)
    # stone edge strips
    for s in (-1, 1):
        tube(f'S10_LeveeEdge_{s}', [(s * halfw(y) * 0.62, y, 2.2) for y in ys[::2]], 0.22, stone_d, spline='POLY', bevel_res=2)
    # riprap stone blocks along both waterlines of the levee
    rip_m = mat('dj_riprap', '#8f8a7c', rough=0.72, noise_bump=0.35, noise_scale=3.0)
    for s in (-1, 1):
        for k in range(34):
            y = 2.6 - k * 0.95
            w = halfw(y)
            if w < 0.2:
                continue
            for row in range(2):
                rr = 0.34 + 0.1 * ((k + row) % 3)
                cube(f'S10_Riprap_{s}_{k}_{row}', (s * (w - 0.05 - row * 0.22 + rng.uniform(-0.06, 0.06)), y + rng.uniform(-0.2, 0.2), 0.18 + row * 0.32), (rr * 1.5, rr * 1.25, rr), rip_m, rot=(rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), rng.uniform(0, 1.5)), bevel=0.06)
    # walking path & small lamps on the levee top
    path_m = mat('dj_path', '#a9a08a', rough=0.75, noise_bump=0.25, noise_scale=4.0)
    for k in range(16):
        y = 0.8 - k * 1.7
        w = halfw(y)
        cube(f'S10_LeveePath_{k}', (0, y, 2.19), (max(0.2, w * 0.62), 1.2, 0.04), path_m)
    lamp_m = emission_mat('dj_lamp', '#ffd08a', 6.0)
    for k in range(6):
        y = 0.2 - k * 3.6
        w = halfw(y)
        if w < 0.6:
            continue
        for s in (-1, 1):
            cyl(f'S10_LeveeLampPost_{s}_{k}', (s * w * 0.42, y, 2.75), 0.035, 1.15, stone_d, vertices=8)
            sphere(f'S10_LeveeLamp_{s}_{k}', (s * w * 0.42, y, 3.36), 0.11, lamp_m, segments=10, rings=8)
    # small pavilion at tip
    cube('S10_TipBase', (0, 0.2, 2.45), (2.2, 2.6, 0.5), stone_d, bevel=0.1)
    for sx in (-0.7, 0.7):
        for sy in (-0.8, 0.8):
            cyl(f'S10_TipCol_{sx}_{sy}', (sx, 0.2 + sy, 3.35), 0.1, 1.4, mat('dj_tip_red', '#a72d24', rough=0.5), vertices=12)
    A.pyramid_roof('S10_TipRoof', (0, 0.2, 4.0), 3.2, 1.3, mat('dj_tip_tile', '#25444b', rough=0.5), mat('dj_tip_ridge', '#d9a64a', rough=0.3, metal=0.7), upturn=0.7, ribs=3, thickness=0.08, finial=True)
    cube('S10_TipPlaque', (0, -1.12, 3.2), (1.25, 0.08, 0.42), mat('dj_plaque', '#3a1f16', rough=0.5), bevel=0.03)
    text3d('S10_TipText', '鱼嘴', (0, -1.17, 3.2), 0.27, mat('dj_plaque_gold', '#f4cf7a', rough=0.3, metal=0.7, emission='#d9a23a', emit_strength=0.4), font=L.FONT_SERIF_BLACK, extrude=0.015, rot=(math.pi / 2, 0, 0), spacing=1.12)
    # foam wakes along both sides of levee + around tip (thinner, more broken lines)
    foam_m = emission_mat('dj_foam', '#e9fdff', 2.4)
    foam_m2 = mat('dj_foam_soft', '#e8fbff', rough=0.3, emission='#dff8ff', emit_strength=1.3, coat=0.3)
    for s in (-1, 1):
        for j in range(4):
            off = 0.42 + j * 0.36
            pts = []
            for i in range(26):
                y = 2.0 - i * 1.2
                w = halfw(y) + off + 0.22 * math.sin(y * 0.8 + j * 1.3) + 0.12 * math.sin(y * 2.1 + j)
                pts.append((s * w, y, 0.05 + 0.02 * j))
            tube(f'S10_Wake_{s}_{j}', pts, 0.075 - 0.012 * j, foam_m if j == 0 else foam_m2, spline='BEZIER', bevel_res=2, radii=[0.2] + [1.0] * (len(pts) - 2) + [0.2])
    # V-shaped bow wake at tip (layered arcs instead of straight ribbons)
    for s in (-1, 1):
        for j in range(3):
            pts = []
            for k in range(7):
                t = k / 6.0
                pts.append((s * (0.3 + (0.9 + j * 0.55) * t + 0.25 * math.sin(t * 5 + j)), 3.2 - (1.6 + j * 0.8) * t - 0.6 * t * t, 0.07))
            tube(f'S10_BowWave_{s}_{j}', pts, 0.085 - j * 0.018, foam_m if j == 0 else foam_m2, spline='BEZIER', bevel_res=2, radii=[0.3, 0.9, 1.0, 0.85, 0.6, 0.45, 0.25])
    # shoreline foam strips along both banks
    for s in (-1, 1):
        for j in range(2):
            pts = [(s * (37.1 + j * 0.45 + 0.25 * math.sin(y * 0.35 + j)), y, 0.05) for y in range(-18, 50, 4)]
            tube(f'S10_ShoreFoam_{s}_{j}', pts, 0.085, foam_m2, spline='BEZIER', bevel_res=2, radii=[0.3] + [0.9] * (len(pts) - 2) + [0.3])
    # animated splash particles near tip
    for i in range(30):
        a = rng.uniform(-1, 1); px = a * 1.6; py = 2.4 + rng.uniform(-0.8, 0.8)
        r = rng.uniform(0.05, 0.12)
        sp = sphere(f'S10_Splash_{i}', (px, py, 0.2), r, foam_m if i % 2 else foam_m2, segments=8, rings=6)
        base_z = 0.15; amp = rng.uniform(0.25, 0.65); ph = rng.uniform(0, TAU)
        for k in range(4):
            t = k / 3.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            sp.location = (px + 0.25 * math.sin(t * 5 + ph), py, base_z + amp * abs(math.sin(t * 6 + ph)))
            sp.keyframe_insert('location', frame=sf(lf))
        set_interp(sp, 'BEZIER', 'AUTO_CLAMPED')
    # ---------- Anlan suspension bridge at y=11
    by = 11.0; deck_z = 4.4
    wood = mat('anlan_wood', '#8a4a2c', rough=0.55, noise_bump=0.2, noise_scale=8.0)
    red = mat('anlan_red', '#b32a22', rough=0.42, coat=0.2, noise_bump=0.1)
    stone_b = mat('anlan_stone', '#8e8a80', rough=0.65, noise_bump=0.25)
    cube('S10_BridgeDeck', (0, by, deck_z), (68, 2.9, 0.2), wood, bevel=0.05)
    for k in range(46):
        cube(f'S10_BridgePlank_{k}', (-33 + k * 1.47, by, deck_z + 0.11), (0.1, 2.95, 0.06), mat('anlan_plank', '#6b3a22', rough=0.6))
    for sy in (-1.5, 1.5):
        cube(f'S10_BridgeRailTop_{sy}', (0, by + sy, deck_z + 1.25), (68, 0.1, 0.12), red, bevel=0.03)
        cube(f'S10_BridgeRailMid_{sy}', (0, by + sy, deck_z + 0.72), (68, 0.07, 0.08), red, bevel=0.02)
        for k in range(27):
            x = -33 + k * 2.54
            cube(f'S10_BridgePost_{sy}_{k}', (x, by + sy, deck_z + 0.66), (0.1, 0.1, 1.2), red, bevel=0.02)
    # bridgehead towers
    tile_b = mat('anlan_tile', '#27434a', rough=0.5, coat=0.2)
    ridge_b = mat('anlan_ridge', '#d9a64a', rough=0.3, metal=0.75)
    for s, px in ((-1, -33.5), (1, 33.5)):
        cube(f'S10_TowerBase_{s}', (px, by, 2.2), (5.2, 5.4, 4.4), stone_b, bevel=0.2)
        cube(f'S10_TowerHall_{s}', (px, by, 6.3), (4.0, 4.0, 3.4), red, bevel=0.1)
        cube(f'S10_TowerWin_{s}', (px, by - 2.03, 6.4), (2.4, 0.06, 1.3), emission_mat('anlan_win', '#ffc070', 2.6))
        A.pyramid_roof(f'S10_TowerRoof1_{s}', (px, by, 8.0), 6.6, 2.2, tile_b, ridge_b, upturn=0.9, ribs=4, thickness=0.1, finial=False)
        cube(f'S10_TowerUpper_{s}', (px, by, 10.0), (2.5, 2.2, 1.8), red, bevel=0.08)
        A.pyramid_roof(f'S10_TowerRoof2_{s}', (px, by, 10.85), 4.2, 1.7, tile_b, ridge_b, upturn=0.8, ribs=4, thickness=0.09, finial=True)
    # main cables (catenary) + hangers
    cable_m = mat('anlan_cable', '#3a2a22', rough=0.45, metal=0.6)
    for sy in (-1.72, 1.72):
        pts = []
        for k in range(35):
            x = -33 + k * 66 / 34
            z = 5.45 + 5.1 * (abs(x) / 33.0) ** 2.0
            pts.append((x, by + sy, z))
        tube(f'S10_MainCable_{sy}', pts, 0.085, cable_m, spline='BEZIER', bevel_res=3)
        for k in range(1, 34):
            x = -33 + k * 66 / 34
            ztop = 5.45 + 5.1 * (abs(x) / 33.0) ** 2.0
            cyl(f'S10_Hanger_{sy}_{k}', (x, by + sy, (ztop + deck_z + 1.2) / 2), 0.022, max(0.1, ztop - deck_z - 1.2), cable_m, vertices=6)
    # mid pavilions on bridge
    for s, px in ((-1, -14.5), (1, 14.5)):
        for sx in (-1.1, 1.1):
            for sy in (-1.1, 1.1):
                cyl(f'S10_MidPavCol_{s}_{sx}_{sy}', (px + sx, by + sy, deck_z + 1.2), 0.08, 2.0, red, vertices=10)
        A.pyramid_roof(f'S10_MidPavRoof_{s}', (px, by, deck_z + 2.1), 3.8, 1.35, tile_b, ridge_b, upturn=0.7, ribs=3, thickness=0.08, finial=True)
    # ---------- hills, mountains, trees
    tree_m = mat('dj_tree', '#2f5c3e', rough=0.8)
    tree_m2 = mat('dj_tree2', '#3f7048', rough=0.8)
    hill_m = C.strata_rock_mat('dj_hill', ['#2a4f3a', '#356046', '#3f6e50', '#4c7a5a', '#305a42'], freq=3.4, warp=4.8, rough=0.92, bump=0.4, noise_scale=1.8, strata_mix=0.6, base_col='#37624a')
    hill_m2 = C.strata_rock_mat('dj_hill2', ['#3a5c44', '#486c50', '#557f5e', '#638c68', '#3f6449'], freq=3.2, warp=4.6, rough=0.92, bump=0.38, noise_scale=1.6, strata_mix=0.58, base_col='#4a7054')
    for i, (mx, my, mr, mh, mm, sc) in enumerate([(-42, 64, 24, 36, hill_m, (1.3, 0.8, 1.0)), (0, 70, 26, 40, hill_m2, (1.4, 0.8, 1.0)), (44, 66, 24, 34, hill_m, (1.3, 0.8, 1.0)), (-68, 44, 22, 30, hill_m2, (1.2, 0.8, 1.0)), (70, 46, 22, 28, hill_m, (1.2, 0.8, 1.0)), (-32, 38, 12, 16, hill_m2, (1.1, 0.9, 1.0)), (34, 40, 13, 17, hill_m, (1.1, 0.9, 1.0))]):
        C.mountain_peak(f'S10_hill_{i}', (mx, my, -1), mr, mh, mm, seed=110 + i, scale=sc, jag=0.44, levels=12, segments=32, peak_shift=0.2)
        C.trees_on_peak(f'S10_hilltrees_{i}', (mx, my, -1), mr, mh, 22 if mh > 24 else 10, [tree_m, tree_m2], seed=115 + i, scale=(sc[0], sc[1]), tree_h=(1.4, 2.8), spread=0.82, zmin=0.2, mtn_seed=110 + i, jag=0.44, peak_shift=0.2)
    leaf_a = mat('dj_leaf_a', '#2f5c3e', rough=0.72, sss=0.06)
    leaf_b = mat('dj_leaf_b', '#43744c', rough=0.72, sss=0.06)
    for i in range(26):
        side = rng.choice((-1, 1)); px = side * rng.uniform(40.5, 53); py = rng.uniform(-12, 45)
        A.simple_tree(f'S10_banktree_{i}', (px, py, 2.0), height=rng.uniform(4.6, 7.2), canopy_radius=rng.uniform(1.8, 2.6), mat_leaf=(leaf_a if i % 2 else leaf_b), seed=1020 + i, canopy_n=5)
    for i in range(14):
        side = rng.choice((-1, 1)); px = side * rng.uniform(38.6, 40.2); py = rng.uniform(-14, 42)
        ico(f'S10_bush_{i}', (px, py, 2.4), rng.uniform(0.6, 1.1), leaf_a if i % 2 else leaf_b, subdiv=2, scale=(1.1, 1.0, 0.8))
    # small temple on left hill
    cube('S10_Erwang', (-44, 24, 8.0), (5.0, 3.4, 2.6), mat('dj_temple_red', '#9a2a22', rough=0.55), bevel=0.1)
    A.pyramid_roof('S10_ErwangRoof', (-44, 24, 9.3), 6.6, 2.0, tile_b, ridge_b, upturn=0.8, ribs=4, finial=True)
    # clouds & mist
    cm = C.soft_cloud_mat('dj_cloud', '#f4efe2', emit=0.4)
    C.cloud_bank('S10_clouds', (-20, 82, 12), 110, 14, 10, 18, cm, seed=111, puff_r=(4, 8))
    L.mist_card('S10_MistBack', (0, 58, 9), 120, 18, '#eef2e8', opacity=0.34, emit=1.1, noise_scale=0.8, axis='Y')
    L.mist_card('S10_MistMid', (-18, 34, 6), 50, 10, '#e9f2ee', opacity=0.22, emit=1.05, noise_scale=1.2, axis='Y')
    # warm lights on bridge
    for i, lx in enumerate((-30, -18, -7, 7, 18, 30)):
        point_light(f'S10_BridgeLight_{i}', (lx, by - 1.8, deck_z + 2.2), 180, '#ffbf70', radius=0.5, shadow=False)
    # camera
    cam = add_camera('S10_Cam', lens=24, dof=True, fstop=6.3)
    tgt = empty('S10_Target', (0, 2, 3.0))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (-25.0, -28.0, 13.5), (0, 2, 3.0), 24),
        (10, (-23.4, -27.4, 13.1), (0, 2, 3.0), 24),
        (50, (-4.0, -25.5, 10.6), (0, 3, 3.2), 24),
        (86, (17.0, -24.0, 9.2), (0, 3, 3.3), 24),
        (95, (19.0, -23.5, 9.0), (0, 3, 3.3), 24),
    ], shot['n'])
    C.finalize_scene(shot, preview=preview, exposure=0.12)
    return scene

# ============================================================================= S11 太古里 · 爬墙熊猫
def build_S11(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#f29a6a'), (0.10, '#c66a80'), (0.28, '#654c8c'), (0.55, '#243c72'), (1.0, '#0b1a3c')], strength=0.85)
    rng = random.Random(1111)
    stone_wet = mat('taikoo_plaza', '#343c44', rough=0.22, noise_bump=0.25, noise_scale=4.0, coat=0.35, metal=0.15)
    plane('S11_Plaza', (0, -2, 0), 60, 50, stone_wet)
    # paving lines
    for k in range(15):
        cube(f'S11_pave_x_{k}', (-14 + k * 2.0, -2, 0.005), (0.04, 26, 0.01), mat('taikoo_joint', '#20272d', rough=0.5))
    for k in range(12):
        cube(f'S11_pave_y_{k}', (0, -14 + k * 2.0, 0.005), (28, 0.04, 0.01), mat('taikoo_joint', '#20272d', rough=0.5))
    # materials
    glass = mat('taikoo_glass', '#12314a', rough=0.07, metal=0.65, coat=0.5)
    glass_dark = mat('taikoo_glass_dark', '#0b2034', rough=0.08, metal=0.6, coat=0.5)
    bronze = mat('taikoo_bronze', '#b58a4a', rough=0.3, metal=0.8)
    warm_panel = emission_mat('taikoo_warm_panel', '#ffb866', 1.5)
    warm_panel2 = emission_mat('taikoo_warm_panel2', '#ffd0a0', 1.25)
    cool_panel = emission_mat('taikoo_cool_panel', '#9fd8ff', 1.15)
    tile = mat('taikoo_tile', '#223a42', rough=0.55, noise_bump=0.18, noise_scale=10.0, coat=0.2)
    ridge = mat('taikoo_ridge', '#50666c', rough=0.5, metal=0.2)
    white_wall = mat('taikoo_wall', '#d8d2c4', rough=0.72, noise_bump=0.12, noise_scale=5.0)
    wood = mat('taikoo_wood', '#4f2a1c', rough=0.55, noise_bump=0.15, noise_scale=9.0)
    # ---------- IFS-style glass mall with panda on ledge
    mall_x, mall_y = 6.0, 7.0; mall_w, mall_d, mall_h = 17.0, 11.0, 19.5
    cube('S11_Mall', (mall_x, mall_y, mall_h / 2), (mall_w, mall_d, mall_h), glass, bevel=0.45, segments=3)
    # glass facade mullions (front face y = 1.5)
    front_y = mall_y - mall_d / 2
    for k in range(10):
        x = mall_x - mall_w / 2 + 0.5 + k * (mall_w - 1.0) / 9
        cube(f'S11_MallMullionV_{k}', (x, front_y - 0.06, mall_h / 2), (0.14, 0.12, mall_h - 0.6), bronze, bevel=0.02)
    for k in range(7):
        z = 1.2 + k * 2.8
        cube(f'S11_MallMullionH_{k}', (mall_x, front_y - 0.06, z), (mall_w - 0.5, 0.12, 0.14), bronze, bevel=0.02)
    # lit interior display panels on lower floors
    for r in range(4):
        for c in range(6):
            if (r, c) in ((2, 2), (2, 3), (1, 4), (0, 5), (3, 0), (1, 1)):
                continue
            x = mall_x - mall_w / 2 + 1.85 + c * 2.66; z = 2.45 + r * 2.42
            pm = warm_panel if (r * 3 + c) % 4 else (cool_panel if (r + c) % 5 == 0 else warm_panel2)
            cube(f'S11_MallWin_{r}_{c}', (x, front_y - 0.12, z), (1.85, 0.06, 1.55), pm)
            cube(f'S11_MallWinCross_{r}_{c}', (x, front_y - 0.16, z), (0.07, 0.06, 1.55), bronze)
            cube(f'S11_MallWinCrossH_{r}_{c}', (x, front_y - 0.16, z + 0.2), (1.85, 0.06, 0.07), bronze)
    # entrance canopy
    cube('S11_MallCanopy', (mall_x - 1.0, front_y - 1.0, 3.4), (9.0, 2.0, 0.18), bronze, bevel=0.05)
    cube('S11_MallCanopyGlow', (mall_x - 1.0, front_y - 1.0, 3.28), (8.4, 1.7, 0.04), warm_panel2)
    # mall sign
    text3d('S11_MallSign', '太古里', (mall_x - 5.0, front_y - 0.18, 12.9), 1.65, mat('taikoo_sign', '#f4d08a', rough=0.3, metal=0.6, emission='#f4c070', emit_strength=1.2), font=L.FONT_SERIF_BLACK, extrude=0.06, rot=(math.pi / 2, 0, 0), spacing=1.15)
    # ---------- giant climbing panda (original stylized landmark sculpture)
    mw = mat('ifs_panda_white', '#f3f0e8', rough=0.55, noise_bump=0.06, noise_scale=14.0, coat=0.15)
    mb = mat('ifs_panda_black', '#18171a', rough=0.5, noise_bump=0.06, noise_scale=14.0, coat=0.2)
    mp = mat('ifs_panda_pad', '#c98d92', rough=0.55)
    ledge_z = mall_h
    # body behind ledge (mostly hidden)
    sphere('S11_PandaBody', (mall_x + 0.6, mall_y + 0.6, ledge_z + 1.6), 3.0, mw, scale=(1.15, 1.15, 0.92))
    sphere('S11_PandaSaddle', (mall_x + 0.6, mall_y + 0.5, ledge_z + 2.7), 2.7, mb, scale=(1.18, 1.0, 0.42))
    # head root, tilted down toward camera
    head = empty('S11_PandaHeadRoot', (mall_x - 0.4, front_y + 0.1, ledge_z + 2.3))
    head.rotation_euler = (0.42, 0.0, 0.12)
    A._panda_face(head, 0.0, 0.0, 0.0, 2.35, mw, mb, name='S11_Panda')
    # arms draped over ledge + huge paws with pink pads
    for s in (-1, 1):
        pts = [(s * 2.55, mall_y - 1.8, ledge_z + 1.9), (s * 2.95, front_y - 0.3, ledge_z + 0.75), (s * 2.85, front_y - 0.55, ledge_z - 0.65), (s * 2.72, front_y - 0.62, ledge_z - 1.55)]
        tube(f'S11_PandaArm_{s}', pts, 0.72, mb, bevel_res=4, radii=[1.1, 1.0, 0.95, 0.9])
        paw_c = (s * 2.68, front_y - 0.68, ledge_z - 1.9)
        sphere(f'S11_PandaPaw_{s}', paw_c, 0.95, mb, scale=(1.08, 0.82, 1.0))
        # pink pads facing camera (-Y)
        sphere(f'S11_PandaPadBig_{s}', (s * 2.68, front_y - 1.52, ledge_z - 1.95), 0.42, mp, scale=(1.05, 0.25, 1.0))
        for j in (-1.5, -0.5, 0.5, 1.5):
            sphere(f'S11_PandaPadToe_{s}_{j}', (s * 2.68 + j * 0.36, front_y - 1.50, ledge_z - 1.28 - abs(j) * 0.06), 0.21, mp, scale=(1.0, 0.3, 1.0))
    # hind feet on ledge
    for s in (-1, 1):
        sphere(f'S11_PandaFoot_{s}', (mall_x + 0.5 + s * 2.3, front_y + 0.6, ledge_z + 0.45), 0.95, mb, scale=(1.0, 1.25, 0.7))
    # ---------- Taikoo Li low-rise Sichuan roofs (left / foreground)
    def sichuan_block(name, loc, w, d, h, rot_z=0.0, sign=None, sign_color='#ffd28a'):
        root = empty(name, loc); root.rotation_euler = (0, 0, rot_z)
        cube(name + "_body", (0, 0, h / 2), (w, d, h), white_wall, bevel=0.08, parent=root)
        cube(name + "_woodbase", (0, -d / 2 - 0.04, h * 0.38), (w * 0.94, 0.1, h * 0.5), wood, bevel=0.03, parent=root)
        # shop window glow
        cube(name + "_win", (0, -d / 2 - 0.11, h * 0.42), (w * 0.72, 0.05, h * 0.42), warm_panel, parent=root)
        for k in range(5):
            cube(f"{name}_lattice_{k}", (-w * 0.34 + k * w * 0.68 / 4, -d / 2 - 0.15, h * 0.42), (0.07, 0.05, h * 0.44), wood, parent=root)
        cube(name + "_beam", (0, -d / 2 - 0.1, h * 0.72), (w * 1.02, 0.16, 0.24), wood, bevel=0.04, parent=root)
        A.chinese_roof(name + "_roof", (0, 0, h + 0.08), w + 1.3, d + 1.4, h * 0.34 + 0.7, tile, ridge, rot_z=0.0, upturn=0.6, thickness=0.1, ribs=4, parent=root)
        for li, lx in enumerate((-w * 0.34, w * 0.34)):
            A.lantern(f"{name}_lantern_{li}", (lx, -d / 2 - 0.42, h * 0.62), radius=0.2, emit=1.4, light_energy=0, body_mat=mat('taikoo_lantern', '#e8452a', rough=0.35, emission='#ff5a2e', emit_strength=1.3, coat=0.25), parent=root)
        if sign:
            cube(name + "_signboard", (0, -d / 2 - 0.24, h * 0.78), (min(w * 0.62, 3.0), 0.1, 0.62), wood, bevel=0.04, parent=root)
            text3d(name + "_signtext", sign, (0, -d / 2 - 0.30, h * 0.78), 0.36, mat('taikoo_sign_' + sign, sign_color, rough=0.35, metal=0.4, emission=sign_color, emit_strength=0.9), font=L.FONT_SERIF_BLACK, extrude=0.015, rot=(math.pi / 2, 0, 0), spacing=1.1, parent=root)
        return root
    sichuan_block('S11_BlockL1', (-8.2, 2.0, 0), 7.2, 5.4, 5.2, rot_z=0.08, sign='宽巷茶', sign_color='#ffd08a')
    sichuan_block('S11_BlockL2', (-11.5, -3.8, 0), 6.4, 4.8, 4.6, rot_z=0.22, sign='锦城咖啡', sign_color='#ffe0b0')
    sichuan_block('S11_BlockR1', (14.6, -1.5, 0), 6.0, 4.6, 4.8, rot_z=-0.28, sign='蜀风', sign_color='#ff9a6a')
    # string lights + fairy lights trees
    tree_leaf = mat('taikoo_tree_leaf', '#2e5c44', rough=0.65, sss=0.08)
    tree_leaf2 = mat('taikoo_tree_leaf2', '#447a50', rough=0.6, sss=0.1)
    bark_m = mat('taikoo_bark', '#3a2a20', rough=0.8, noise_bump=0.3, noise_scale=8.0)
    def leafy_tree(name, loc, height=5.4, seed=0):
        root = empty(name, loc); r2 = random.Random(seed)
        tube(name + "_trunk", [(0, 0, 0), (0.12, 0.06, height * 0.42), (-0.05, 0.0, height * 0.68)], 0.17, bark_m, radii=[1.25, 0.95, 0.6], parent=root)
        for k in range(11):
            a = r2.uniform(0, TAU); rad = r2.uniform(0.35, 1.55); z = height * r2.uniform(0.72, 0.98)
            cx, cy = math.cos(a) * rad, math.sin(a) * rad
            tube(f"{name}_br_{k}", [(-0.03, 0, height * 0.6), (cx * 0.5, cy * 0.5, z * 0.88), (cx, cy, z)], 0.055, bark_m, radii=[1.0, 0.7, 0.3], parent=root)
            A.leaf_cluster(f"{name}_lc_{k}", (cx, cy, z), n=11, length=0.46, width=0.17, mat_leaf=tree_leaf if k % 2 else tree_leaf2, seed=seed * 7 + k, droop=0.5, parent=root, rot=(r2.uniform(-0.4, 0.4), r2.uniform(-0.4, 0.4), r2.uniform(0, TAU)))
        return root
    leafy_tree('S11_Tree1', (-4.6, -1.0, 0), height=5.2, seed=112)
    leafy_tree('S11_Tree2', (2.6, -0.5, 0), height=5.6, seed=113)
    bulb_m = emission_mat('taikoo_bulb', '#ffd28a', 9.0)
    for ti, (tx0, ty0, th) in enumerate([(-4.6, -1.0, 5.2), (2.6, -0.5, 5.6)]):
        for k in range(16):
            a = rng.uniform(0, TAU); r = rng.uniform(0.6, 1.9); z = th * rng.uniform(0.55, 0.98)
            sphere(f'S11_Fairy_{ti}_{k}', (tx0 + math.cos(a) * r, ty0 + math.sin(a) * r, z), 0.045, bulb_m, segments=8, rings=6)
    # catenary string lights across plaza
    for row, (y, z0, sag) in enumerate([(-4.5, 5.4, 1.1), (-8.5, 5.8, 1.3)]):
        pts = [(-12 + i * 1.5, y, z0 - sag * math.sin(math.pi * i / 16)) for i in range(17)]
        tube(f'S11_StringWire_{row}', pts, 0.015, mat('taikoo_wire', '#151515', rough=0.8), spline='BEZIER', bevel_res=1)
        for i, p in enumerate(pts):
            if i % 1 == 0:
                sphere(f'S11_StringBulb_{row}_{i}', (p[0], p[1], p[2] - 0.12), 0.055, bulb_m, segments=8, rings=6)
    # cafe terrace (left foreground)
    mat_wood = mat('taikoo_cafe_wood', '#7a4a2e', rough=0.5)
    mat_metal = mat('taikoo_cafe_metal', '#2a2d30', rough=0.35, metal=0.7)
    for i, (cx, cy) in enumerate([(-5.2, -3.4), (-8.0, -5.6), (-2.6, -5.8)]):
        A.cafe_table(f'S11_Cafe_{i}', (cx, cy, 0), mat_wood, mat_metal, umbrella=(i != 1))
        cyl(f'S11_CafeCup_{i}', (cx + 0.15, cy - 0.1, 0.80), 0.05, 0.09, mat('cafe_cup', '#e8e2d4', rough=0.25), vertices=12)
    # crowd: stylized pedestrians (some walking)
    jackets = [mat('s11_coat_a', '#2a3a4e', rough=0.8), mat('s11_coat_b', '#5a3a34', rough=0.8), mat('s11_coat_c', '#3c4a3e', rough=0.8), mat('s11_coat_d', '#6a5a4a', rough=0.8), mat('s11_coat_e', '#7a3a4a', rough=0.8)]
    skin = mat('s11_skin', '#c99774', rough=0.7)
    for i in range(15):
        x = rng.uniform(-7.0, 5.0); y = rng.uniform(-8.0, 0.2)
        if abs(x + 2.0) < 1.0 and abs(y + 5.5) < 0.8:
            continue
        if -1.2 < x < 1.2 and -6.5 < y < -3.0:
            x += 2.6
        p = A.stylized_person(f'S11_Person_{i}', (x, y, 0), height=rng.uniform(1.58, 1.78), body_mat=jackets[i % 5], head_mat=skin, accent_mat=jackets[(i + 2) % 5], pose='stand', rot_z=rng.uniform(0, TAU), cap=(i % 3 != 0))
        if i % 4 == 0:
            # walking across plaza
            x0 = x; x1 = x + rng.choice((-3.0, 3.0))
            for k in range(3):
                t = k / 2.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
                p.location = (x0 + (x1 - x0) * t, y, 0); p.keyframe_insert('location', frame=sf(lf))
            set_interp(p, 'BEZIER', 'AUTO_CLAMPED')
        if i < 3:
            # seated at cafe
            p.location = (-5.2 + (i - 1) * 0.6, -3.4 + 0.85, 0); p.rotation_euler = (0, 0, 0.4)
    # distant skyline behind mall
    win_lit = emission_mat('s11_win_warm', '#ffc27a', 3.0)
    win_dark = mat('s11_win_dark', '#0d1a28', rough=0.2, metal=0.4)
    for i in range(14):
        x = rng.uniform(-30, 34); y = rng.uniform(18, 40); h = rng.uniform(14, 34)
        A.city_building(f'S11_Sky_{i}', (x, y, 0), rng.uniform(6, 10), rng.uniform(6, 9), h, glass_dark, win_lit, win_dark, cols=3, rows=max(3, int(h / 2.8)), lit_ratio=0.35, seed=1200 + i, bevel=0.2)
    # extra far towers + stars + city glow
    for i in range(8):
        x = -36 + i * 10 + rng.uniform(-2, 2); y = rng.uniform(34, 58); h = rng.uniform(20, 42)
        A.city_building(f'S11_Sky2_{i}', (x, y, 0), rng.uniform(7, 10), rng.uniform(7, 9), h, glass_dark, win_lit if i % 2 else emission_mat('s11_win_cool', '#9fd2f0', 2.4), win_dark, cols=3, rows=max(4, int(h / 2.8)), lit_ratio=0.4, seed=1300 + i, bevel=0.2)
    star_m = emission_mat('s11_star', '#cfe4ff', 2.6)
    for i in range(50):
        sphere(f'S11_star_{i}', (rng.uniform(-55, 55), rng.uniform(80, 120), rng.uniform(28, 68)), rng.uniform(0.12, 0.28), star_m, segments=6, rings=4)
    L.mist_card('S11_CityGlow', (14, 28, 10), 70, 18, '#ff7a7a', opacity=0.22, emit=1.25, noise_scale=0.8, axis='Y')
    # street lamps
    lamp_m = emission_mat('s11_lamp_glow', '#ffd28a', 8.0)
    for i, (lx, ly) in enumerate([(-7.2, -6.0), (0.6, -3.8), (6.2, -8.5), (-2.5, -10.5)]):
        cyl(f'S11_LampPole_{i}', (lx, ly, 1.6), 0.06, 3.2, mat_metal, vertices=10)
        sphere(f'S11_LampGlobe_{i}', (lx, ly, 3.25), 0.17, lamp_m, segments=14, rings=10)
        point_light(f'S11_LampLight_{i}', (lx, ly, 3.1), 110, '#ffc27a', radius=0.4, shadow=False)
    # mist/glow
    L.mist_card('S11_MistWarm', (-12, 15, 6), 30, 10, '#ffb07a', opacity=0.22, emit=1.2, noise_scale=0.9, axis='Y')
    L.mist_card('S11_MistPanda', (6, 2.0, 18.0), 16, 11, '#ff9a8a', opacity=0.16, emit=1.1, noise_scale=1.2, axis='Y')
    # lights
    moon = sun_light('S11_Moon', (-30, -20, 45), (4, 4, 10), energy=1.1, color='#8fb4ff', angle=0.08)
    area_light('S11_PlazaFill', (0, -10, 12), (0, 0, 3), energy=2200, color='#6f9fe0', size=14, size_y=10, shadow=False)
    # warm storefront wash
    area_light('S11_ShopWarmL', (-8, -4, 5), (-6, 1, 2.5), energy=900, color='#ffb870', size=5, size_y=4, shadow=False)
    area_light('S11_ShopWarmR', (13, -3, 4), (10, 2, 2.5), energy=600, color='#ffb070', size=4, size_y=3, shadow=False)
    # panda lighting: magenta + cyan rims + warm key
    spot_light('S11_PandaKey', (0, -10, 11), (5.6, 2.0, 21.5), energy=3300, color='#ffe2c0', size=44, blend=0.5, radius=1.5)
    area_light('S11_PandaMagenta', (0.5, 0.5, 14.5), (5.5, 2.0, 21.5), energy=1400, color='#ff3aa8', size=6, shadow=False)
    area_light('S11_PandaCyan', (12.5, 1.5, 19.0), (5.8, 2.0, 21.5), energy=1300, color='#36c8ff', size=5, shadow=False)
    # camera
    cam = add_camera('S11_Cam', lens=28, dof=True, fstop=5.0)
    tgt = empty('S11_Target', (-0.5, 1, 4.2))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (-7.6, -18.2, 1.32), (-0.5, 1, 4.8), 28),
        (10, (-7.4, -18.0, 1.34), (-0.3, 1, 5.2), 28),
        (55, (-6.8, -19.6, 1.42), (1.6, 2.8, 12.0), 27),
        (110, (-6.2, -20.8, 1.5), (3.8, 3.2, 16.8), 26),
        (119, (-6.1, -20.9, 1.51), (3.85, 3.2, 16.9), 26),
    ], shot['n'])
    for lf, fs in [(0, 5.6), (55, 5.0), (119, 4.5)]:
        cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert('aperture_fstop', frame=sf(lf))
    set_interp(cam.data, 'BEZIER', 'AUTO_CLAMPED')
    C.finalize_scene(shot, preview=preview, exposure=0.32)
    return scene

# ============================================================================= S12 春熙路 · 天府双塔
def _led_screen_mat():
    m = bpy.data.materials.new('s12_led_screen'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    wave = nt.nodes.new('ShaderNodeTexWave'); wave.wave_type = 'BANDS'; wave.bands_direction = 'DIAGONAL'
    wave.inputs['Scale'].default_value = 1.6; wave.inputs['Distortion'].default_value = 5.0; wave.inputs['Detail'].default_value = 2.0
    nt.links.new(mp.outputs['Vector'], wave.inputs['Vector'])
    noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 2.2; noise.inputs['Detail'].default_value = 3.0
    nt.links.new(mp.outputs['Vector'], noise.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'ADD'; mix.inputs['Fac'].default_value = 0.35
    nt.links.new(wave.outputs['Color'], mix.inputs['Color1']); nt.links.new(noise.outputs['Color'], mix.inputs['Color2'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position = 0.12; els[0].color = L.col('#031a4a')
    els[1].position = 0.92; els[1].color = L.col('#ff9a3a')
    for pos, c in ((0.34, '#0a8ae0'), (0.52, '#e0188a'), (0.72, '#ff5a1a')):
        e = els.new(pos); e.color = L.col(c)
    nt.links.new(mix.outputs['Color'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], em.inputs['Color']); em.inputs['Strength'].default_value = 2.3
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    # animate mapping
    mp.inputs['Location'].default_value = (0, 0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=sf(-HANDLE))
    mp.inputs['Location'].default_value = (0.35, 0.9, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=sf(120 + HANDLE - 1))
    for fc in L.iter_fcurves(nt):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    return m

def build_S12(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#ff8a6a'), (0.08, '#b0507a'), (0.25, '#3a2f6a'), (0.55, '#10234f'), (1.0, '#050e22')], strength=0.72)
    rng = random.Random(1212)
    # moon + stars
    sphere('S12_Moon', (26, 130, 58), 6.0, emission_mat('s12_moon', '#f2e6d0', 4.5), segments=24, rings=12)
    star_m = emission_mat('s12_star', '#cfe4ff', 2.8)
    for i in range(70):
        sphere(f'S12_star_{i}', (rng.uniform(-70, 70), rng.uniform(100, 150), rng.uniform(38, 80)), rng.uniform(0.14, 0.34), star_m, segments=6, rings=4)
    # wet road + sidewalks
    asphalt = mat('chunxi_asphalt', '#141c26', rough=0.2, metal=0.25, coat=0.5, noise_bump=0.15, noise_scale=3.0)
    plane('S12_Road', (0, 30, 0), 16.5, 150, asphalt)
    side_m = mat('chunxi_sidewalk', '#2c343c', rough=0.3, coat=0.25, noise_bump=0.15, noise_scale=5.0)
    cube('S12_SideL', (-10.5, 20, 0.06), (6.0, 130, 0.12), side_m)
    cube('S12_SideR', (10.5, 20, 0.06), (6.0, 130, 0.12), side_m)
    lane_m = emission_mat('chunxi_lane', '#d8d2b8', 0.8)
    for i in range(24):
        cube(f'S12_lane_{i}', (0, -10 + i * 4.0, 0.012), (0.14, 1.8, 0.012), lane_m)
    # building materials
    fac_a = mat('chunxi_fac_a', '#16283a', rough=0.2, metal=0.55, coat=0.3)
    fac_b = mat('chunxi_fac_b', '#1e3144', rough=0.22, metal=0.5, coat=0.3)
    fac_c = mat('chunxi_fac_c', '#2a2a3e', rough=0.3, metal=0.35)
    win_lit = emission_mat('chunxi_win_warm', '#ffc27a', 3.0)
    win_cool = emission_mat('chunxi_win_cool', '#8fd2f2', 2.6)
    win_dark = mat('chunxi_win_dark', '#0c1826', rough=0.2, metal=0.4)
    neon = {
        'pink': emission_mat('chunxi_neon_pink', '#ff2a9a', 6.0),
        'cyan': emission_mat('chunxi_neon_cyan', '#22d4ff', 6.0),
        'amber': emission_mat('chunxi_neon_amber', '#ffa63a', 6.0),
        'red': emission_mat('chunxi_neon_red', '#ff3a2a', 6.0),
        'white': emission_mat('chunxi_neon_white', '#fff0d8', 5.0),
    }
    def blade_sign(name, x, y, z, text, color_key, w=1.6, h=4.2, size=0.58):
        board = mat('chunxi_signboard', '#0b0f18', rough=0.4)
        cube(name + "_board", (x, y, z), (w, 0.22, h), board, bevel=0.06)
        ncol = neon[color_key]
        for zz in (z - h / 2, z + h / 2):
            cube(f"{name}_bh_{zz}", (x, y - 0.13, zz), (w + 0.08, 0.05, 0.07), ncol)
        for xx in (x - w / 2, x + w / 2):
            cube(f"{name}_bv_{xx}", (xx, y - 0.13, z), (0.07, 0.05, h + 0.08), ncol)
        text3d(name + "_text", "\n".join(list(text)), (x, y - 0.16, z), size, mat('neon_text_' + color_key, ['#ff2a9a', '#22d4ff', '#ffa63a', '#ff3a2a', '#fff0d8'][['pink', 'cyan', 'amber', 'red', 'white'].index(color_key)], rough=0.3, emission=['#ff2a9a', '#22d4ff', '#ffa63a', '#ff3a2a', '#fff0d8'][['pink', 'cyan', 'amber', 'red', 'white'].index(color_key)], emit_strength=3.2), font=L.FONT_SERIF_BLACK, extrude=0.02, rot=(math.pi / 2, 0, 0), spacing=1.0, line_spacing=0.98)
        return board
    # canyon buildings
    canyon = [(-11.5, -13.0, 8.0, 12.0, 23.0), (-11.5, -1.0, 8.0, 12.0, 25.0), (-11.5, 10.5, 8.0, 10.0, 18.0),
              (11.5, -12.0, 8.0, 12.0, 22.0), (11.5, 0.0, 8.0, 12.0, 24.0), (11.5, 10.5, 8.0, 10.0, 17.0)]
    for i, (bx, by, bw, bd, bh) in enumerate(canyon):
        A.city_building(f'S12_bld_{i}', (bx, by, 0), bw, bd, bh, fac_a if i % 2 == 0 else fac_b, win_lit if i % 3 else win_cool, win_dark, cols=4, rows=int(bh / 2.7), lit_ratio=0.42, seed=1500 + i, bevel=0.25)
        # shop glow at street level
        sx = bx + (bw / 2 + 0.06) * (1 if bx < 0 else -1)
        cube(f'S12_shop_{i}', (sx, by, 2.2), (0.06, bd * 0.72, 2.2), win_lit if i % 2 else win_cool)
    # blade neon signs facing camera
    blade_sign('S12_SignL1', -6.7, -10.5, 10.8, '春熙里', 'pink', w=1.55, h=4.4, size=0.74)
    blade_sign('S12_SignL2', -6.7, -4.0, 13.6, '蜀风', 'cyan', w=1.55, h=3.6, size=0.86)
    blade_sign('S12_SignL3', -6.7, 3.0, 11.2, '川味集市', 'amber', w=1.6, h=5.0, size=0.66)
    blade_sign('S12_SignR1', 6.7, -9.0, 11.6, '锦城潮玩', 'amber', w=1.6, h=5.0, size=0.66)
    blade_sign('S12_SignR2', 6.7, -2.0, 13.8, '潮流', 'pink', w=1.55, h=3.6, size=0.88)
    blade_sign('S12_SignR3', 6.7, 5.0, 10.8, '成都味道', 'cyan', w=1.6, h=5.0, size=0.66)
    # point lights from signs
    for i, (sx, sy, colr) in enumerate([(-6.0, -10.5, '#ff2a9a'), (-6.0, -4.0, '#22d4ff'), (-6.0, 3.0, '#ffa63a'), (6.0, -9.0, '#ffa63a'), (6.0, -2.0, '#ff2a9a'), (6.0, 5.0, '#22d4ff')]):
        point_light(f'S12_signlight_{i}', (sx, sy - 0.6, 11.5), 280, colr, radius=0.7, shadow=False)
    # ---------- naked-eye 3D LED screen on left
    scr_x, scr_y, scr_z = -4.8, -3.1, 5.9
    cube('S12_ScreenBoard', (scr_x, scr_y, scr_z), (6.0, 0.34, 5.6), mat('s12_screenframe', '#0a0d14', rough=0.35, metal=0.5), bevel=0.1, rot=(0, 0, 0.08))
    scr = plane('S12_Screen', (scr_x, scr_y - 0.2, scr_z), 5.65, 5.25, _led_screen_mat(), rot=(math.pi / 2, 0, 0.08))
    # screen neon frame
    for zz in (scr_z - 2.82, scr_z + 2.82):
        cube(f'S12_ScrFrameH_{zz}', (scr_x, scr_y - 0.24, zz), (6.15, 0.08, 0.11), neon['cyan'], rot=(0, 0, 0.08))
    for xx in (-2.98, 2.98):
        cube(f'S12_ScrFrameV_{xx}', (scr_x + xx * math.cos(0.08), scr_y - 0.24 + xx * math.sin(0.08) * -1, scr_z), (0.11, 0.08, 5.6), neon['pink'], rot=(0, 0, 0.08))
    # 3D text and floating golden gaiwan popping out of screen
    text3d('S12_ScreenText', '成都', (scr_x - 0.05, scr_y - 0.36, scr_z + 1.55), 1.15, emission_mat('s12_screen_text', '#fff2d8', 4.0), font=L.FONT_SERIF_BLACK, extrude=0.12, rot=(math.pi / 2, 0, 0.08), spacing=1.08)
    cup_root, cup_lid = A.gaiwan('S12_3DGaiwan', (scr_x + 0.2, scr_y - 1.0, scr_z - 0.95), scale=1.45, lid_tilt=24.0)
    cup_root.rotation_euler = (0.22, 0.0, 0.15)
    # gold overlay ring on cup rim
    torus('S12_CupRimGold', (scr_x + 0.2, scr_y - 1.0, scr_z - 0.95 + 0.42 * 1.45), 0.685 * 1.45, 0.035 * 1.45, mat('s12_cup_gold', '#ffcf6a', rough=0.25, metal=0.9, emission='#c98a2a', emit_strength=0.3), major_segments=40, minor_segments=8)
    for i in range(3):
        c = L.mist_card(f'S12_CupSteam_{i}', (scr_x + 0.2 + (i - 1) * 0.28, scr_y - 1.3, scr_z - 0.35 + i * 0.4), 1.0, 1.15, '#ffe8cc', opacity=0.28, emit=1.4, noise_scale=2.2, axis='Y')
        for k in range(3):
            t = k / 2.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            c.location = (scr_x + 0.2 + (i - 1) * 0.28 + 0.1 * math.sin(t * 4 + i), scr_y - 1.3, scr_z - 0.35 + i * 0.4 + 0.3 * t)
            c.keyframe_insert('location', frame=sf(lf))
        set_interp(c, 'BEZIER', 'AUTO_CLAMPED')
    # iconic 春熙路 gateway across the street (also hides twin towers at start for a reveal)
    gate_y = 9.5
    for sgn in (-1, 1):
        cube(f'S12_GatePost_{sgn}', (sgn * 7.2, gate_y, 5.2), (0.7, 0.7, 10.4), mat('s12_gate', '#161b28', rough=0.4, metal=0.4), bevel=0.12)
        cube(f'S12_GatePostNeon_{sgn}', (sgn * 6.82, gate_y - 0.38, 5.2), (0.08, 0.06, 9.6), neon['pink'] if sgn < 0 else neon['cyan'])
    cube('S12_GateBeam', (0, gate_y, 10.8), (15.4, 0.8, 2.2), mat('s12_gate', '#161b28', rough=0.4, metal=0.4), bevel=0.14)
    cube('S12_GateBeamNeonT', (0, gate_y - 0.44, 11.86), (14.6, 0.06, 0.09), neon['cyan'])
    cube('S12_GateBeamNeonB', (0, gate_y - 0.44, 9.74), (14.6, 0.06, 0.09), neon['amber'])
    text3d('S12_GateText', '春熙路', (0, gate_y - 0.48, 10.8), 1.35, mat('s12_gatetext', '#ffe0a8', rough=0.3, metal=0.4, emission='#ffd28a', emit_strength=2.6), font=L.FONT_SERIF_BLACK, extrude=0.08, rot=(math.pi / 2, 0, 0), spacing=1.18)
    point_light('S12_GateLight', (0, gate_y - 2.0, 9.0), 900, '#ffb86a', radius=1.0, shadow=False)
    # glow wash from screen
    point_light('S12_ScreenLight', (scr_x, scr_y - 2.2, scr_z), 800, '#3ac8ff', radius=1.5, shadow=False)
    # ---------- crowds on sidewalks
    jackets = [mat('s12_coat_a', '#222c3c', rough=0.8), mat('s12_coat_b', '#4a2e38', rough=0.8), mat('s12_coat_c', '#303c44', rough=0.8), mat('s12_coat_d', '#5a4434', rough=0.8)]
    skin = mat('s12_skin', '#c99774', rough=0.7)
    for i in range(24):
        side = -1 if i % 2 == 0 else 1
        x = side * rng.uniform(5.3, 7.0); y = rng.uniform(-15, 4)
        p = A.stylized_person(f'S12_person_{i}', (x, y, 0.12), height=rng.uniform(1.58, 1.78), body_mat=jackets[i % 4], head_mat=skin, accent_mat=jackets[(i + 1) % 4], pose='stand', rot_z=rng.uniform(0, TAU), cap=(i % 3 == 0))
        if i % 3 == 0:
            y1 = y + rng.choice((-2.6, 2.6))
            for k in range(3):
                t = k / 2.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
                p.location = (x, y + (y1 - y) * t, 0.12); p.keyframe_insert('location', frame=sf(lf))
            set_interp(p, 'BEZIER', 'AUTO_CLAMPED')
    # ---------- cars + light trails
    car_cols = ['#1b2a38', '#5a1f1f', '#d8d2c0', '#23384a', '#2a2a2e']
    for i, (cx, cy0, cy1, rz, colr) in enumerate([(-4.6, -12, 26, 0, car_cols[0]), (-2.4, -6, 38, 0, car_cols[1]), (2.4, 28, -10, math.pi, car_cols[2]), (4.6, 20, -14, math.pi, car_cols[3]), (-1.2, -18, 20, 0, car_cols[4])]):
        car = A.car(f'S12_car_{i}', (cx, cy0, 0.02), color=colr, rot_z=rz, scale=1.0)
        for k in range(3):
            t = k / 2.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            car.location = (cx, cy0 + (cy1 - cy0) * t, 0.02); car.keyframe_insert('location', frame=sf(lf))
        set_interp(car, 'BEZIER', 'AUTO_CLAMPED')
    trail_red = emission_mat('s12_trail_red', '#ff2a18', 6.5)
    trail_warm = emission_mat('s12_trail_warm', '#ffe0b0', 6.5)
    trail_pink = emission_mat('s12_trail_pink', '#ff3a9a', 5.5)
    for i, x0 in enumerate((-5.4, -4.1, -2.8, -1.5)):
        pts = [(x0 + 0.22 * math.sin(y * 0.25 + i), y, 0.28 + 0.03 * (i % 2)) for y in [-16, -8, 0, 8, 16, 26, 38, 52, 66, 84]]
        tube(f'S12_TrailRed_{i}', pts, 0.085 if i < 2 else 0.065, trail_red if i % 2 == 0 else trail_pink, bevel_res=3)
    for i, x0 in enumerate((1.5, 2.8, 4.1, 5.4)):
        pts = [(x0 + 0.22 * math.sin(y * 0.25 + i + 1.5), y, 0.28 + 0.03 * (i % 2)) for y in [-16, -8, 0, 8, 16, 26, 38, 52, 66, 84]]
        tube(f'S12_TrailWarm_{i}', pts, 0.085 if i >= 2 else 0.065, trail_warm, bevel_res=3)
    # side plaza neon buildings
    for i in range(16):
        side = -1 if i % 2 == 0 else 1
        x = side * rng.uniform(16, 42); y = rng.uniform(14, 62); h = rng.uniform(9, 22)
        A.city_building(f'S12_plaza_{i}', (x, y, 0), rng.uniform(7, 11), rng.uniform(7, 10), h, fac_b if i % 2 else fac_c, win_lit if i % 3 else win_cool, win_dark, cols=3, rows=max(3, int(h / 2.7)), lit_ratio=rng.uniform(0.3, 0.55), seed=1600 + i, bevel=0.2)
        if i % 3 == 0:
            colr = ['#ff2a9a', '#22d4ff', '#ffa63a'][i % 3]
            cube(f'S12_plaza_neon_{i}', (side * (x - side * 4.0), y - 5.2, h * 0.62), (0.1, 3.2, 0.55), neon[['pink', 'cyan', 'amber'][i % 3]])
    # far skyline + twin towers
    for i in range(22):
        x = rng.uniform(-55, 55); y = rng.uniform(88, 125); h = rng.uniform(20, 48)
        A.city_building(f'S12_far_{i}', (x, y, 0), rng.uniform(7, 12), rng.uniform(7, 11), h, fac_a if i % 2 else fac_c, win_lit if i % 3 else win_cool, win_dark, cols=4, rows=int(h / 2.8), lit_ratio=0.4, seed=1700 + i, bevel=0.2)
    towers = A.twin_towers('S12_TwinTowers', (0, 78, 0), scale=0.72)
    cube('S12_TowerPodium', (0, 80, 0.55), (24, 8, 1.1), fac_b, bevel=0.25)
    cube('S12_TowerPodiumGlow', (0, 73.4, 1.8), (24, 0.15, 0.6), neon['cyan'])
    point_light('S12_TowerLightC', (0, 72, 22), 4200, '#5ad4ff', radius=5, shadow=False)
    point_light('S12_TowerLightW', (0, 72, 10), 3600, '#ffb45a', radius=5, shadow=False)
    # light-trail reflection streaks on road + glow
    for i, (x, colr) in enumerate([(-4.5, '#ff3a2a'), (-2.5, '#ff7a4a'), (2.5, '#ffe0b0'), (4.5, '#ffd08a')]):
        L.mist_card(f'S12_RoadGlow_{i}', (x, 14, 0.7), 2.2, 9.0, colr, opacity=0.22, emit=1.5, noise_scale=2.0, axis='Y', rot=(math.pi / 2, 0, 0))
    L.mist_card('S12_MistCity', (0, 55, 8), 110, 20, '#4a5a9a', opacity=0.26, emit=0.9, noise_scale=0.8, axis='Y')
    L.mist_card('S12_MistPink', (-10, 30, 6), 40, 12, '#ff4a8a', opacity=0.2, emit=1.2, noise_scale=0.9, axis='Y')
    L.mist_card('S12_MistCyan', (12, 34, 8), 44, 14, '#3ac8ff', opacity=0.18, emit=1.2, noise_scale=0.9, axis='Y')
    # street lamps
    for i, ly in enumerate((-14, -7, 0, 8, 16, 28)):
        for s in (-1, 1):
            cyl(f'S12_lamppost_{i}_{s}', (s * 7.2, ly, 2.4), 0.05, 4.8, mat('s12_pole', '#1a1d22', rough=0.4, metal=0.6), vertices=8)
            sphere(f'S12_lamp_{i}_{s}', (s * 7.2, ly, 4.85), 0.16, emission_mat('s12_lampglow', '#ffd6a0', 8.0), segments=10, rings=6)
            point_light(f'S12_lampLight_{i}_{s}', (s * 6.6, ly, 4.6), 170, '#ffc27a', radius=0.5, shadow=False)
    # lights
    moon_l = sun_light('S12_MoonLight', (-25, 15, 45), (0, 30, 10), energy=1.3, color='#8fb4ff', angle=0.08)
    area_light('S12_StreetFill', (0, -12, 10), (0, 8, 4), energy=1800, color='#6f8fe0', size=14, size_y=8, shadow=False)
    area_light('S12_ScreenWash', (-4, -8, 9), (-4.5, -3, 9), energy=900, color='#3ac8ff', size=5, size_y=5, shadow=False)
    # camera
    cam = add_camera('S12_Cam', lens=35, dof=True, fstop=4.0)
    tgt = empty('S12_Target', (0, 18, 7.5))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (0, -19.5, 1.7), (0, 18, 7.5), 35),
        (10, (0, -19.0, 1.75), (0, 18, 7.5), 35),
        (55, (0, -6.5, 2.6), (0, 28, 11.0), 32),
        (88, (0, 0.5, 9.8), (0, 62, 23.0), 27),
        (110, (0, 4.0, 16.3), (0, 78, 26.5), 24),
        (119, (0, 4.6, 16.9), (0, 78, 26.5), 24),
    ], shot['n'])
    for lf, fs in [(0, 4.0), (55, 4.5), (119, 5.6)]:
        cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert('aperture_fstop', frame=sf(lf))
    set_interp(cam.data, 'BEZIER', 'AUTO_CLAMPED')
    C.finalize_scene(shot, preview=preview, exposure=0.32)
    return scene

# ============================================================================= S13 红油火锅
def build_S13(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#2a0c08'), (0.35, '#160808'), (1.0, '#050304')], strength=0.45)
    rng = random.Random(1313)
    # table + woven mat
    table_m = mat('hotpot_table', '#3b1e14', rough=0.38, noise_bump=0.18, noise_scale=8.0, coat=0.3)
    plane('S13_Table', (0, 0, 0.5), 4000, 4000, table_m)
    mat_m = mat('hotpot_mat', '#6a4528', rough=0.72, noise_bump=0.3, noise_scale=22.0)
    cyl('S13_Mat', (0, 0, 0.515), 1.52, 0.03, mat_m, vertices=48)
    torus('S13_MatRim', (0, 0, 0.535), 1.46, 0.03, mat('hotpot_mat_rim', '#8a5c34', rough=0.6), major_segments=56, minor_segments=8)
    # pot
    metal = mat('hotpot_brass', '#8a6a3a', rough=0.28, metal=0.9, noise_bump=0.1, noise_scale=18.0)
    metal_d = mat('hotpot_iron', '#2e2b2a', rough=0.4, metal=0.7, noise_bump=0.15, noise_scale=18.0)
    A.lathe('S13_Pot', (0, 0, 0.52), [(0.72, 0.0), (0.9, 0.08), (0.99, 0.26), (1.0, 0.45), (0.96, 0.47), (0.93, 0.3), (0.84, 0.12), (0.68, 0.05)], metal_d, segments=48)
    torus('S13_PotRim', (0, 0, 0.985), 1.0, 0.075, metal, major_segments=56, minor_segments=10)
    torus('S13_PotRimInner', (0, 0, 0.978), 0.925, 0.03, metal, major_segments=56, minor_segments=8)
    for s in (-1, 1):
        torus(f'S13_Handle_{s}', (s * 1.09, 0, 0.86), 0.17, 0.045, metal, rot=(math.pi / 2, 0, 0), major_segments=24, minor_segments=8)
    # red oil surface
    oil = mat('hotpot_oil', '#560902', rough=0.12, coat=0.45, coat_rough=0.06, sss=0.1, sss_radius=(0.6, 0.1, 0.03), emission='#2a0300', emit_strength=0.06, noise_bump=0.45, noise_scale=12.0, unique=True)
    cyl('S13_Oil', (0, 0, 0.94), 0.915, 0.035, oil, vertices=64)
    # oil shimmer rings
    ring_m = mat('hotpot_oil_ring', '#9e1e06', rough=0.07, coat=0.6, sss=0.1, emission='#c83208', emit_strength=0.12)
    rings = []
    for i, (rr, ph) in enumerate([(0.24, 0.0), (0.38, 1.2), (0.52, 2.4), (0.66, 3.1), (0.78, 4.0)]):
        rg = torus(f'S13_OilRing_{i}', (rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), 0.958), rr, 0.0075, ring_m, major_segments=48, minor_segments=6)
        rings.append((rg, ph, rr))
    for rg, ph, rr in rings:
        for k in range(5):
            t = k / 4.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            s = 0.92 + 0.1 * math.sin(t * 2.2 * TAU + ph)
            rg.scale = (s, s, 1.0); rg.keyframe_insert('scale', frame=sf(lf))
        set_interp(rg, 'BEZIER', 'AUTO_CLAMPED')
    # bubbles
    bub_m = mat('hotpot_bubble', '#8a1604', rough=0.09, coat=0.55, coat_rough=0.05, sss=0.12, sss_radius=(0.5, 0.1, 0.03), emission='#5a0a02', emit_strength=0.08)
    for i in range(36):
        r = (rng.random() ** 0.6) * 0.82; a = rng.uniform(0, TAU)
        bx, by = math.cos(a) * r, math.sin(a) * r
        br = rng.uniform(0.018, 0.058) * (1.15 - 0.5 * (r / 0.82))
        b = sphere(f'S13_Bubble_{i}', (bx, by, 0.955), br, bub_m, scale=(1, 1, 0.55), segments=16, rings=10)
        ph = rng.uniform(0, TAU); sp = rng.uniform(1.5, 3.2)
        for k in range(5):
            t = k / 4.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            pulse = 0.45 + 0.55 * abs(math.sin(t * sp * TAU * 0.5 + ph))
            b.scale = (pulse, pulse, 0.55 * pulse); b.keyframe_insert('scale', frame=sf(lf))
            b.location = (bx, by, 0.955 + 0.012 * math.sin(t * 8 + ph)); b.keyframe_insert('location', frame=sf(lf))
        set_interp(b, 'BEZIER', 'AUTO_CLAMPED')
    # floating ingredients
    chili_m = mat('hotpot_chili', '#7a1006', rough=0.28, coat=0.5, sss=0.08)
    pep_m = mat('hotpot_peppercorn', '#3a1810', rough=0.3, coat=0.5)
    scall_m = mat('hotpot_scallion', '#3f9a3c', rough=0.45, sss=0.12)
    anise_m = mat('hotpot_anise', '#5a2c18', rough=0.45, coat=0.3)
    garlic_m = mat('hotpot_garlic', '#cfae7a', rough=0.42, sss=0.12)
    mush_m = mat('hotpot_mushroom', '#7a5236', rough=0.42, coat=0.3)
    def rand_pos(rmin=0.0, rmax=0.8, z=0.97):
        rr = rng.uniform(rmin, rmax); aa = rng.uniform(0, TAU)
        return (math.cos(aa) * rr, math.sin(aa) * rr, z)
    for i in range(11):
        a0 = rng.uniform(0, TAU); rad = rng.uniform(0.25, 0.78)
        cx, cy = math.cos(a0) * rad, math.sin(a0) * rad; ang = rng.uniform(0, TAU); ln = rng.uniform(0.22, 0.34)
        dx, dy = math.cos(ang), math.sin(ang)
        pts = [(cx - dx * ln / 2, cy - dy * ln / 2, 0.985), (cx, cy + 0.02 * math.sin(i), 1.0), (cx + dx * ln / 2, cy + dy * ln / 2, 0.985)]
        tube(f'S13_Chili_{i}', pts, 0.05, chili_m, bevel_res=3, radii=[0.55, 1.0, 0.35])
        tube(f'S13_ChiliStem_{i}', [(cx + dx * ln / 2, cy + dy * ln / 2, 0.985), (cx + dx * (ln / 2 + 0.06), cy + dy * (ln / 2 + 0.06), 1.0)], 0.018, mat('hotpot_chili_stem', '#4a5a22', rough=0.6), bevel_res=1)
    for i in range(34):
        px, py, pz = rand_pos(0.05, 0.84, 0.972)
        sphere(f'S13_Peppercorn_{i}', (px, py, pz), rng.uniform(0.018, 0.03), pep_m, scale=(1.1, 1.0, 0.8), segments=10, rings=6)
    for i in range(12):
        px, py, pz = rand_pos(0.08, 0.82, 0.976)
        torus(f'S13_Scallion_{i}', (px, py, pz), rng.uniform(0.035, 0.055), 0.017, scall_m, major_segments=16, minor_segments=6)
    for i in range(3):
        cx, cy, cz = rand_pos(0.2, 0.65, 0.975)
        for k in range(8):
            a = TAU * k / 8
            sphere(f'S13_Anise_{i}_{k}', (cx + math.cos(a) * 0.055, cy + math.sin(a) * 0.055, cz), 0.04, anise_m, scale=(1.0, 0.38, 0.45), rot=(0, 0, a), segments=10, rings=6)
        sphere(f'S13_AniseCore_{i}', (cx, cy, cz + 0.01), 0.03, anise_m, segments=10, rings=6)
    for i in range(3):
        px, py, pz = rand_pos(0.15, 0.75, 0.98)
        sphere(f'S13_Garlic_{i}', (px, py, pz), 0.06, garlic_m, scale=(1.3, 0.8, 0.65), rot=(0, 0, rng.uniform(0, 3)), segments=14, rings=10)
    for i in range(3):
        px, py, pz = rand_pos(0.2, 0.72, 0.975)
        sphere(f'S13_Mushroom_{i}', (px, py, pz), 0.09, mush_m, scale=(1.2, 1.0, 0.32), rot=(0, 0, rng.uniform(0, 3)), segments=16, rings=10)
    # ---------- richer ingredients: lotus root, potato, tofu, greens, meatballs, enoki
    lotus_m = mat('hotpot_lotus', '#e2cfa0', rough=0.45, sss=0.1, coat=0.2)
    hole_m = mat('hotpot_lotus_hole', '#6a4a28', rough=0.6)
    potato_m = mat('hotpot_potato', '#e6c26a', rough=0.4, sss=0.12, coat=0.2)
    tofu_m = mat('hotpot_tofu', '#f0e2bc', rough=0.5, sss=0.15, noise_bump=0.25, noise_scale=30.0)
    meatball_m = mat('hotpot_meatball', '#7a4a34', rough=0.42, coat=0.35, noise_bump=0.3, noise_scale=26.0)
    stem_m = mat('hotpot_stem', '#e9e6d4', rough=0.4, sss=0.1)
    green_m = mat('hotpot_green', '#3f8a3a', rough=0.42, sss=0.15)
    enoki_m = mat('hotpot_enoki', '#efe6cf', rough=0.45, sss=0.1)
    for i, (a0, rad) in enumerate(((0.4, 0.70), (1.9, 0.64), (3.4, 0.72), (4.9, 0.66))):
        cx, cy = math.cos(a0) * rad, math.sin(a0) * rad
        cyl(f'S13_Lotus_{i}', (cx, cy, 0.975), 0.085, 0.022, lotus_m, vertices=20, rot=(rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), 0), bevel=0.006)
        for k in range(7):
            hx = cx + (0.045 * math.cos(TAU * k / 6) if k else 0)
            hy = cy + (0.045 * math.sin(TAU * k / 6) if k else 0)
            cyl(f'S13_LotusHole_{i}_{k}', (hx, hy, 0.987), 0.012, 0.006, hole_m, vertices=10)
    for i, (a0, rad) in enumerate(((0.9, 0.78), (2.6, 0.70), (4.2, 0.76), (5.5, 0.62))):
        cx, cy = math.cos(a0) * rad, math.sin(a0) * rad
        cyl(f'S13_Potato_{i}', (cx, cy, 0.972), rng.uniform(0.075, 0.095), 0.016, potato_m, vertices=18, rot=(rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), rng.uniform(0, 3)), bevel=0.006)
    for i, (a0, rad) in enumerate(((0.1, 0.56), (1.2, 0.50), (2.2, 0.74), (3.1, 0.52), (5.0, 0.55), (5.8, 0.74))):
        cx, cy = math.cos(a0) * rad, math.sin(a0) * rad
        cube(f'S13_Tofu_{i}', (cx, cy, 0.982), (0.095, 0.09, 0.075), tofu_m, rot=(rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), rng.uniform(0, 1.5)), bevel=0.02, parent=None)
    for i, (a0, rad) in enumerate(((1.5, 0.66), (3.8, 0.56), (4.4, 0.74))):
        cx, cy = math.cos(a0) * rad, math.sin(a0) * rad
        for j in range(2):
            tube(f'S13_GreenStem_{i}_{j}', [(cx, cy, 0.95), (cx + 0.03 * (j - 0.5), cy, 1.03), (cx + 0.06 * (j - 0.5), cy + 0.02, 1.10)], 0.022, stem_m, bevel_res=2, radii=[1.2, 1.0, 0.8])
            for k in range(3):
                A.leaf_cluster(f'S13_GreenLeaf_{i}_{j}_{k}', (cx + 0.06 * (j - 0.5), cy + 0.02, 1.09), n=4, length=0.16, width=0.075, mat_leaf=green_m, seed=1300 + i * 9 + j * 3 + k, droop=0.35, rot=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), TAU * k / 3 + i))
    for i in range(6):
        a0 = TAU * i / 6 + 0.5; rad = 0.60 + 0.08 * (i % 2)
        sphere(f'S13_Meatball_{i}', (math.cos(a0) * rad, math.sin(a0) * rad, 0.995), 0.048, meatball_m, scale=(1.05, 1.0, 0.82), segments=16, rings=10)
    for i, (a0, rad) in enumerate(((2.9, 0.78), (5.2, 0.50))):
        cx, cy = math.cos(a0) * rad, math.sin(a0) * rad
        for j in range(9):
            aa = TAU * j / 9 + i; rr = 0.02 + 0.035 * (j % 2)
            tube(f'S13_Enoki_{i}_{j}', [(cx + rr * math.cos(aa), cy + rr * math.sin(aa), 0.95), (cx + (rr + 0.02) * math.cos(aa), cy + (rr + 0.02) * math.sin(aa), 1.06)], 0.008, enoki_m, spline='POLY', bevel_res=1)
            sphere(f'S13_EnokiCap_{i}_{j}', (cx + (rr + 0.02) * math.cos(aa), cy + (rr + 0.02) * math.sin(aa), 1.065), 0.016, enoki_m, scale=(1.0, 1.0, 0.55), segments=8, rings=6)
    # ---------- tripe + chopsticks dipping (七上八下)
    dip = empty('S13_DipRoot', (0.12, 0.12, 1.46))
    tripe_m = mat('hotpot_tripe', '#543428', rough=0.36, coat=0.45, sss=0.08, noise_bump=0.55, noise_scale=28.0)
    nvx, nvy = 15, 11
    verts, faces = [], []
    for j in range(nvy):
        for i in range(nvx):
            u = i / (nvx - 1) - 0.5; v = j / (nvy - 1) - 0.5
            x = u * 0.86; y = v * 0.6
            z = 0.03 * math.sin(x * 17 + 0.5) + 0.028 * math.cos(y * 19) + 0.02 * math.sin((x + y) * 13)
            verts.append((x, y, z))
    for j in range(nvy - 1):
        for i in range(nvx - 1):
            a = j * nvx + i
            faces.append((a, a + 1, a + nvx + 1, a + nvx))
    tripe = mesh_obj('S13_Tripe', verts, faces, tripe_m, smooth_shade=True, parent=dip)
    sol = tripe.modifiers.new('Solidify', 'SOLIDIFY'); sol.thickness = 0.018
    sub = tripe.modifiers.new('Subsurf', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    # tripe texture bumps
    for k in range(46):
        u = rng.uniform(-0.38, 0.38); v = rng.uniform(-0.26, 0.26)
        z = 0.03 * math.sin(u * 17 + 0.5) + 0.028 * math.cos(v * 19) + 0.02 * math.sin((u + v) * 13) + 0.012
        sphere(f'S13_TripeBump_{k}', (u, v, z), rng.uniform(0.010, 0.018), tripe_m, scale=(1, 1, 0.7), parent=dip, segments=8, rings=5)
    # chopsticks
    cs_m = mat('hotpot_chopstick', '#3f2014', rough=0.3, coat=0.3)
    for s, (oy, oz) in enumerate(((-0.02, 0.03), (0.02, 0.02))):
        tube(f'S13_Chopstick_{s}', [(0.26, -0.06 + oy, 0.01 + oz), (0.5, -0.1 + oy, 0.26 + oz), (1.25, -0.22 + oy, 0.9 + oz)], 0.024, cs_m, spline='BEZIER', bevel_res=3, radii=[1.1, 1.0, 0.75], parent=dip)
    dips = [(0, 1.46), (10, 1.43), (18, 1.04), (26, 1.43), (34, 1.04), (42, 1.43), (50, 1.04), (58, 1.43), (66, 1.04), (74, 1.43), (82, 1.04), (90, 1.43), (98, 1.04), (106, 1.42), (113, 1.24), (119, 1.32)]
    for lf, dz in dips:
        dip.location = (0.12, 0.12, dz); dip.keyframe_insert('location', frame=sf(lf))
    set_interp(dip, 'BEZIER', 'AUTO_CLAMPED')
    # steam cards
    for i, (x, y, z, sx, sy, op, rise, ph) in enumerate([(-0.35, -0.2, 1.42, 1.15, 1.35, 0.2, 0.8, 0.0), (0.32, -0.1, 1.5, 1.25, 1.5, 0.18, 0.8, 1.4), (0.0, 0.2, 1.68, 1.45, 1.6, 0.16, 0.75, 2.6), (-0.08, -0.3, 1.32, 0.95, 1.1, 0.2, 0.7, 3.6)]):
        c = L.mist_card(f'S13_Steam_{i}', (x, y, z), sx, sy, '#fff1de', opacity=op, emit=1.25, noise_scale=2.0, axis='Y')
        for k in range(5):
            t = k / 4.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            c.location = (x + 0.22 * math.sin(t * 4.2 + ph), y, z + rise * t)
            c.scale = (1.0 + 0.25 * t, 1.0 + 0.2 * t, 1.0)
            c.keyframe_insert('location', frame=sf(lf)); c.keyframe_insert('scale', frame=sf(lf))
        set_interp(c, 'BEZIER', 'AUTO_CLAMPED')
    # background bokeh + glow
    bok_cols = ['#ffb45a', '#ff7a3a', '#ffd48a', '#ff5a3a']
    for i in range(22):
        x = rng.uniform(-3.0, 3.0); y = rng.uniform(2.8, 5.0); z = rng.uniform(1.2, 3.4)
        sphere(f'S13_Bokeh_{i}', (x, y, z), rng.uniform(0.10, 0.22), emission_mat('s13_bokeh_' + str(i % 4), bok_cols[i % 4], 5.0), segments=14, rings=8)
    L.mist_card('S13_GlowRed', (-3.0, 6.0, 2.2), 12, 7, '#ff4a1a', opacity=0.22, emit=1.5, noise_scale=1.0, axis='Y')
    L.mist_card('S13_GlowGold', (3.2, 6.2, 2.4), 11, 7, '#ffb04a', opacity=0.2, emit=1.5, noise_scale=1.0, axis='Y')
    # lights
    spot_light('S13_Key', (-3.2, -2.8, 5.2), (0, 0, 0.9), energy=760, color='#ff9a58', size=34, blend=0.5, radius=0.3)
    area_light('S13_Rim', (3.2, 3.2, 3.6), (0, 0, 0.95), energy=520, color='#ff6a2a', size=2.8, shadow=False)
    point_light('S13_RedGlow', (0, -0.5, 1.25), 45, '#ff4a14', radius=0.6, shadow=False)
    area_light('S13_Fill', (-2.5, -5.5, 2.6), (0, 0, 1.0), energy=30, color='#7a8fc8', size=3.2, shadow=False)
    # camera
    cam = add_camera('S13_Cam', lens=100, dof=True, fstop=4.0)
    tgt = empty('S13_Target', (0.03, 0, 0.96))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (-1.0, -9.8, 3.65), (0.0, 0, 0.95), 100),
        (10, (-0.95, -9.55, 3.58), (0.0, 0, 0.95), 100),
        (60, (-0.5, -8.8, 3.28), (0.02, 0, 0.95), 100),
        (110, (-0.2, -8.3, 3.08), (0.03, 0, 0.95), 100),
        (119, (-0.18, -8.2, 3.04), (0.03, 0, 0.95), 100),
    ], shot['n'])
    C.finalize_scene(shot, preview=preview, exposure=0.2)
    return scene

# ============================================================================= S14 夜市烧烤
def build_S14(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#2a1620'), (0.3, '#101828'), (1.0, '#04070f')], strength=0.5)
    rng = random.Random(1414)
    counter_m = mat('bbq_counter', '#3a1e14', rough=0.45, noise_bump=0.2, noise_scale=8.0, coat=0.2)
    plane('S14_Counter', (0, 0.4, 0.88), 9, 7, counter_m)
    metal = mat('bbq_metal', '#2a2b2e', rough=0.35, metal=0.75, noise_bump=0.12, noise_scale=18.0)
    metal_l = mat('bbq_metal_light', '#6a6c70', rough=0.28, metal=0.85)
    # grill box
    cube('S14_GrillBody', (0, 0, 1.05), (1.78, 0.74, 0.34), metal, bevel=0.05)
    cube('S14_GrillInner', (0, 0, 1.215), (1.62, 0.6, 0.06), mat('bbq_inner', '#0f0d0c', rough=0.8))
    cube('S14_GrillFront', (0, -0.375, 1.05), (1.62, 0.04, 0.26), mat('bbq_front', '#3a1a12', rough=0.5), bevel=0.03)
    # glowing charcoal
    ember_m = mat('bbq_ember', '#d83c0a', rough=0.65, emission='#ff3c08', emit_strength=0.9, noise_bump=0.5, noise_scale=12.0)
    char_m = mat('bbq_charcoal', '#1a1512', rough=0.85, noise_bump=0.4, noise_scale=10.0)
    ember_m2 = mat('bbq_ember2', '#e05410', rough=0.6, emission='#ff5a10', emit_strength=1.3)
    for i in range(30):
        x = rng.uniform(-0.78, 0.78); y = rng.uniform(-0.25, 0.25)
        r = rng.uniform(0.05, 0.11)
        m = char_m if (y < -0.08 and i % 2 == 0) else (ember_m if i % 3 else ember_m2)
        ico(f'S14_Charcoal_{i}', (x, y, 1.245 + rng.uniform(-0.02, 0.03)), r, m, subdiv=1, scale=(rng.uniform(0.9, 1.4), rng.uniform(0.8, 1.2), rng.uniform(0.55, 0.85)), rot=(rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3)))
    # ember bed glow under the charcoal
    cube('S14_EmberBed', (0, 0, 1.232), (1.56, 0.54, 0.02), emission_mat('bbq_ember_bed', '#a82406', 0.45))
    # grate bars
    for i in range(11):
        x = -0.75 + i * 0.15
        cyl(f'S14_Grate_{i}', (x, 0, 1.29), 0.015, 0.72, metal_l, vertices=8, rot=(math.pi / 2, 0, 0))
    # skewers (5 static + 1 hero turning)
    stick_m = mat('bbq_stick', '#c9a46a', rough=0.55)
    meat_m = mat('bbq_meat', '#96401c', rough=0.46, coat=0.25, coat_rough=0.14, sss=0.08, noise_bump=0.32, noise_scale=20.0)
    meat_m2 = mat('bbq_meat2', '#b05422', rough=0.48, coat=0.22, coat_rough=0.14, sss=0.08, noise_bump=0.32, noise_scale=18.0)
    fat_m = mat('bbq_fat', '#cf9354', rough=0.38, coat=0.45, sss=0.08)
    pep_m = mat('bbq_pepper', '#3f8a3a', rough=0.35, coat=0.4)
    char_m2 = mat('bbq_char_glaze', '#3e1a0c', rough=0.42, coat=0.4)
    chili_flake = mat('bbq_chili_flake', '#d83418', rough=0.45, emission='#8a1c08', emit_strength=0.4)
    def make_skewer(name, y, z=1.33, n=4, parent=None, local=False):
        root = empty(name, (0 if local else 0.05, y, z), parent=parent)
        tube(name + "_stick", [(-1.06, 0, 0), (0.96, 0, 0)], 0.011, stick_m, spline='POLY', bevel_res=2, parent=root)
        cone(name + "_tip", (-1.09, 0, 0), 0.012, 0.07, stick_m, vertices=8, rot=(0, -math.pi / 2, 0), parent=root)
        for k in range(n):
            cx = -0.52 + k * 0.275
            m = meat_m if k % 2 == 0 else meat_m2
            w = rng.uniform(0.145, 0.185); d = rng.uniform(0.125, 0.165); h = rng.uniform(0.095, 0.13)
            # hand-cut meat chunk: irregular rounded lump (ico sphere, random squash & tilt)
            ico(f"{name}_meat_{k}", (cx + rng.uniform(-0.012, 0.012), rng.uniform(-0.01, 0.01), 0.012 + h * 0.35), 0.095, m, subdiv=2,
                scale=(w / 0.19, d / 0.19, h / 0.19), rot=(rng.uniform(-0.35, 0.35), rng.uniform(-0.3, 0.3), rng.uniform(-0.6, 0.6)), parent=root)
            # charred glaze patch on one shoulder of the chunk
            sphere(f"{name}_char_{k}", (cx + rng.uniform(-0.03, 0.03), rng.uniform(-0.025, 0.025), 0.012 + h * 0.7), 0.038, char_m2, scale=(rng.uniform(0.9, 1.5), rng.uniform(0.5, 0.9), 0.13), rot=(0, 0, rng.uniform(0, 3)), parent=root, segments=12, rings=6)
            if k % 2 == 1:
                cube(f"{name}_pep_{k}", (cx + 0.128, 0.0, 0.028), (0.07, 0.1, 0.06), pep_m, rot=(0.15, 0.1, 0.25), bevel=0.024, parent=root)
            if k % 4 == 2:
                cube(f"{name}_fat_{k}", (cx - 0.125, 0.005, 0.022), (0.055, 0.085, 0.045), fat_m, rot=(0.1, -0.1, 0.2), bevel=0.02, parent=root)
            for j in range(6):
                sphere(f"{name}_flake_{k}_{j}", (cx + rng.uniform(-0.07, 0.07), rng.uniform(-0.06, 0.06), 0.012 + h * 0.5 + rng.uniform(0.0, 0.012)), rng.uniform(0.006, 0.011), chili_flake, segments=6, rings=4, parent=root)
        return root
    for i, y in enumerate((-0.31, -0.2, -0.09, 0.25, 0.35)):
        make_skewer(f'S14_Skewer_{i}', y, z=1.335, n=4)
    # hero turning skewer
    hero = empty('S14_HeroSkewerRoot', (0.2, 0.07, 1.36))
    hroot = make_skewer('S14_HeroSkewer', 0, z=0, n=5, parent=hero, local=True)
    for lf, ang in [(0, 0.0), (45, 0.0), (62, 1.3), (78, 2.6), (95, 2.6)]:
        hero.rotation_euler = (ang, 0, 0); hero.keyframe_insert('rotation_euler', frame=sf(lf))
    set_interp(hero, 'BEZIER', 'AUTO_CLAMPED')
    # tongs
    for s, off in enumerate((-0.025, 0.025)):
        tube(f'S14_Tongs_{s}', [(1.05, -0.3 + off, 1.9), (0.65, 0.0 + off, 1.48), (0.5, 0.07 + off, 1.36)], 0.018, metal_l, spline='BEZIER', bevel_res=2)
    # vendor silhouette + arm + shaker
    vendor_m = mat('s14_vendor', '#1c2028', rough=0.8)
    skin_v = mat('s14_skin', '#b98968', rough=0.75)
    A.stylized_person('S14_Vendor', (0.95, 1.7, 0.9), height=1.78, body_mat=vendor_m, head_mat=skin_v, accent_mat=mat('s14_apron', '#5a2a20', rough=0.8), pose='stand', rot_z=0.25, cap=True)
    tube('S14_VendorArm', [(1.35, 1.25, 2.25), (1.05, 0.85, 2.2), (0.72, 0.45, 2.08), (0.45, 0.24, 2.0)], 0.095, vendor_m, radii=[1.2, 1.05, 0.9, 0.75], bevel_res=3)
    sphere('S14_VendorHand', (0.4, 0.2, 1.98), 0.1, skin_v, segments=14, rings=10)
    shaker = empty('S14_ShakerRoot', (0.34, 0.15, 1.94))
    cyl('S14_Shaker', (0, 0, 0), 0.11, 0.26, metal_l, vertices=20, parent=shaker, bevel=0.03)
    cyl('S14_ShakerTop', (0, 0, 0.14), 0.1, 0.05, metal, vertices=20, parent=shaker, bevel=0.02)
    for k in range(7):
        a = TAU * k / 7
        sphere(f'S14_ShakerHole_{k}', (math.cos(a) * 0.055, math.sin(a) * 0.055, 0.165), 0.012, mat('bbq_hole', '#0a0a0a', rough=0.8), parent=shaker, segments=6, rings=4)
    shaker.rotation_euler = (0.95, 0.15, 0.1)
    for lf, dx, dy, dz in [(-HANDLE, 0.0, 0.15, 0.1), (0, 0.0, 0.15, 0.1), (14, 0.12, 0.15, 0.28), (22, -0.1, 0.15, -0.08), (30, 0.12, 0.15, 0.28), (38, -0.1, 0.15, -0.08), (46, 0.12, 0.15, 0.28), (54, -0.08, 0.15, 0.0), (70, 0.08, 0.15, 0.2), (80, -0.05, 0.15, 0.05), (95, 0.0, 0.15, 0.1), (shot['n'] + HANDLE - 1, 0.0, 0.15, 0.1)]:
        shaker.rotation_euler = (0.95, dy, dz); shaker.keyframe_insert('rotation_euler', frame=sf(lf))
    set_interp(shaker, 'BEZIER', 'AUTO_CLAMPED')
    # falling chili powder particles
    for i in range(72):
        top = Vector((0.34 + rng.uniform(-0.11, 0.11), 0.15 + rng.uniform(-0.09, 0.09), 1.86 + rng.uniform(-0.03, 0.03)))
        end = Vector((top.x - rng.uniform(0.12, 0.32), top.y - rng.uniform(0.0, 0.18), 1.40 + rng.uniform(-0.02, 0.04)))
        p = sphere(f'S14_ChiliPowder_{i}', tuple(top), rng.uniform(0.011, 0.022), chili_flake, segments=6, rings=4)
        t0 = rng.uniform(-4, 82); dur = rng.uniform(8, 13)
        for lf, pos, sc in [(max(-HANDLE, t0), tuple(top), 1.0), (min(shot['n'] + HANDLE - 1, t0 + dur), tuple(end), 1.0), (min(shot['n'] + HANDLE - 1, t0 + dur + 1), tuple(end), 0.001)]:
            p.location = pos; p.scale = (sc, sc, sc); p.keyframe_insert('location', frame=sf(lf)); p.keyframe_insert('scale', frame=sf(lf))
    # rising sparks
    spark_m = emission_mat('bbq_spark', '#ffb040', 12.0)
    for i in range(46):
        x0 = rng.uniform(-0.78, 0.78); y0 = rng.uniform(-0.25, 0.25); z0 = 1.3 + rng.uniform(0, 0.1)
        p = sphere(f'S14_Spark_{i}', (x0, y0, z0), rng.uniform(0.007, 0.018), spark_m, segments=6, rings=4)
        t0 = rng.uniform(0, 84); dur = rng.uniform(16, 30)
        dx = rng.uniform(-0.35, 0.35); dy = rng.uniform(-0.2, 0.2); rise = rng.uniform(0.5, 1.25)
        for lf, pos, sc in [(t0, (x0, y0, z0), 0.001), (t0 + 3, (x0 + dx * 0.15, y0 + dy * 0.15, z0 + rise * 0.2), 1.0), (t0 + dur, (x0 + dx, y0 + dy, z0 + rise), 0.6), (min(shot['n'] + HANDLE - 1, t0 + dur + 2), (x0 + dx * 1.1, y0 + dy * 1.1, z0 + rise + 0.08), 0.001)]:
            lf2 = min(shot['n'] + HANDLE - 1, lf); lf2 = max(-HANDLE, lf2)
            p.location = pos; p.scale = (sc, sc, sc); p.keyframe_insert('location', frame=sf(lf2)); p.keyframe_insert('scale', frame=sf(lf2))
    # smoke
    for i, (x, y, z, sx, sy, op, rise, ph) in enumerate([(-0.5, 0.2, 1.5, 1.5, 1.7, 0.18, 0.9, 0.0), (0.2, 0.3, 1.6, 1.8, 2.0, 0.16, 0.85, 1.3), (0.7, 0.25, 1.5, 1.4, 1.7, 0.15, 0.95, 2.5), (-0.1, 0.5, 1.8, 2.2, 2.2, 0.14, 0.8, 3.8)]):
        c = L.mist_card(f'S14_Smoke_{i}', (x, y, z), sx, sy, '#e2d6c8', opacity=op, emit=1.05, noise_scale=2.2, axis='Y')
        for k in range(4):
            t = k / 3.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            c.location = (x + 0.2 * math.sin(t * 4 + ph), y, z + rise * t)
            c.keyframe_insert('location', frame=sf(lf))
        set_interp(c, 'BEZIER', 'AUTO_CLAMPED')
    # background night market bokeh + stalls
    bok_cols = ['#ffc070', '#ff8a4a', '#ffd8a0', '#ff5a3a', '#ffb050']
    for i in range(58):
        x = rng.uniform(-3.4, 3.4); y = rng.uniform(4.0, 6.8); z = rng.uniform(1.7, 4.3)
        if i >= 34:
            x = rng.uniform(-1.2, 3.4); z = rng.uniform(2.0, 3.8)
        sphere(f'S14_Bokeh_{i}', (x, y, z), rng.uniform(0.07, 0.16), emission_mat('s14_bokeh_' + str(i % 5), bok_cols[i % 5], 9.0), segments=12, rings=8)
    # stall silhouettes and glow cards
    cube('S14_StallBack', (0, 7.8, 2.2), (10, 0.4, 4.4), mat('s14_stall_dark', '#12141c', rough=0.8))
    cube('S14_StallAwning', (0, 5.8, 4.0), (11, 4.6, 0.25), mat('s14_awning', '#3a1414', rough=0.7), rot=(-0.18, 0, 0))
    L.mist_card('S14_GlowWarm', (-2.5, 6.2, 2.4), 8, 5, '#ff7a3a', opacity=0.3, emit=1.7, noise_scale=1.0, axis='Y')
    L.mist_card('S14_GlowAmber', (2.6, 6.4, 2.6), 8, 5, '#ffb04a', opacity=0.28, emit=1.7, noise_scale=1.0, axis='Y')
    # string lights curve
    wire_pts = [(-4.5 + i * 0.9, 4.4, 4.2 - 0.45 * math.sin(math.pi * i / 10)) for i in range(11)]
    tube('S14_Wire', wire_pts, 0.012, mat('s14_wire', '#111111', rough=0.8), spline='BEZIER', bevel_res=1)
    for i, p in enumerate(wire_pts):
        sphere(f'S14_WireBulb_{i}', (p[0], p[1], p[2] - 0.12), 0.06, emission_mat('s14_wire_bulb', '#ffd08a', 9.0), segments=8, rings=6)
    # lights
    spot_light('S14_Key', (-3.0, 2.6, 4.8), (0, 0, 1.3), energy=640, color='#ffd0a0', size=36, blend=0.5, radius=0.3)
    point_light('S14_EmberL', (-0.4, 0.0, 1.45), 38, '#ff5a14', radius=0.4, shadow=False)
    point_light('S14_EmberR', (0.45, 0.1, 1.45), 32, '#ff6a1a', radius=0.4, shadow=False)
    area_light('S14_Rim', (2.6, 3.0, 3.2), (0, 0, 1.3), energy=380, color='#ff8a4a', size=2.4, shadow=False)
    area_light('S14_Fill', (2.4, -4.2, 2.8), (0, 0, 1.35), energy=95, color='#5a86c8', size=3.0, shadow=False)
    # camera
    cam = add_camera('S14_Cam', lens=90, dof=True, fstop=2.8)
    tgt = empty('S14_Target', (0.05, 0, 1.34))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (-1.7, -5.9, 2.15), (0.0, 0, 1.34), 90),
        (10, (-1.6, -5.78, 2.1), (0.0, 0, 1.34), 90),
        (50, (-0.4, -5.45, 1.98), (0.1, 0, 1.34), 90),
        (86, (0.8, -5.25, 1.88), (0.2, 0, 1.36), 90),
        (95, (0.95, -5.2, 1.85), (0.22, 0, 1.36), 90),
    ], shot['n'])
    C.finalize_scene(shot, preview=preview, exposure=0.28)
    return scene

# ============================================================================= S15 一桌川菜
def build_S15(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#3a1820'), (0.35, '#141626'), (1.0, '#05060c')], strength=0.5)
    rng = random.Random(1515)
    wood = mat('s15_table_wood', '#5a2f1a', rough=0.35, noise_bump=0.18, noise_scale=7.0, coat=0.3)
    wood_d = mat('s15_wood_dark', '#3a1d12', rough=0.45, noise_bump=0.15, noise_scale=8.0, coat=0.2)
    porcelain = mat('s15_porcelain', '#ece8dc', rough=0.16, coat=0.55, coat_rough=0.05)
    porcelain_b = mat('s15_porcelain_blue', '#274d74', rough=0.18, coat=0.55)
    porcelain_r = mat('s15_porcelain_red', '#7d1f1a', rough=0.2, coat=0.5)
    plate_m = mat('s15_plate', '#e6e0d2', rough=0.16, coat=0.5)
    # table + lazy susan
    cyl('S15_TableTop', (0, 0, 0.82), 1.66, 0.09, wood, vertices=64, bevel=0.05)
    cyl('S15_TablePedestal', (0, 0, 0.4), 0.48, 0.78, wood_d, vertices=32, bevel=0.05)
    cyl('S15_LazySusan', (0, 0, 0.878), 1.34, 0.035, mat('s15_susan', '#4a2617', rough=0.3, coat=0.35, noise_bump=0.12), vertices=64, bevel=0.02)
    torus('S15_SusanRim', (0, 0, 0.898), 1.33, 0.022, mat('s15_susan_rim', '#b8863e', rough=0.3, metal=0.75), major_segments=72, minor_segments=8)
    z0 = 0.90
    # ---------- center: twice-cooked pork (回锅肉)
    A.bowl_mesh('S15_HuiguoPlate', (-0.02, 0.06, z0), 0.5, 0.09, plate_m, rim=0.05, segments=48)
    pork_m = mat('s15_pork', '#6e2814', rough=0.28, coat=0.55, sss=0.1, noise_bump=0.35, noise_scale=26.0)
    leek_m = mat('s15_leek', '#4f8a3a', rough=0.42, sss=0.1)
    for k in range(13):
        a = TAU * k / 13 + rng.uniform(-0.2, 0.2); rr = 0.06 + (k % 3) * 0.08
        sphere(f'S15_pork_{k}', (-0.02 + math.cos(a) * rr, 0.06 + math.sin(a) * rr, z0 + 0.09 + rng.uniform(0.0, 0.035)), 0.095, pork_m, scale=(1.25, 0.85, 0.28), rot=(rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0, 3)), segments=14, rings=8)
    for k in range(16):
        a = rng.uniform(0, TAU); rr = rng.uniform(0.03, 0.3)
        cyl(f'S15_leek_{k}', (-0.02 + math.cos(a) * rr, 0.06 + math.sin(a) * rr, z0 + 0.12 + rng.uniform(0, 0.03)), 0.028, rng.uniform(0.11, 0.17), leek_m, vertices=8, rot=(rng.uniform(0, 3), rng.uniform(0, 3), 0), bevel=0.008)
    for k in range(9):
        a = rng.uniform(0, TAU); rr = rng.uniform(0.05, 0.28)
        cube(f'S15_pepper_{k}', (-0.02 + math.cos(a) * rr, 0.06 + math.sin(a) * rr, z0 + 0.125), (0.07, 0.025, 0.02), mat('s15_red_chili', '#b01f12', rough=0.3, coat=0.4), rot=(0, 0, rng.uniform(0, 3)), bevel=0.008)
    # ---------- mapo tofu (left-front)
    mx, my = -0.82, -0.38
    A.bowl_mesh('S15_MapoBowl', (mx, my, z0), 0.46, 0.23, porcelain_b, rim=0.04, segments=40)
    sauce_m = mat('s15_mapo_sauce', '#641106', rough=0.1, coat=0.65, sss=0.15, noise_bump=0.4, noise_scale=18.0)
    cyl('S15_MapoSauce', (mx, my, z0 + 0.17), 0.405, 0.03, sauce_m, vertices=40)
    tofu_m = mat('s15_tofu', '#efe0bd', rough=0.34, sss=0.2, sss_radius=(0.5, 0.4, 0.25), coat=0.2)
    meat_m = mat('s15_minced', '#3a1a0e', rough=0.45, noise_bump=0.5, noise_scale=30.0)
    scall_m = mat('s15_scallion', '#3d9a3c', rough=0.45, sss=0.12)
    for k in range(16):
        a = rng.uniform(0, TAU); rr = rng.uniform(0.02, 0.3)
        s = rng.uniform(0.085, 0.115)
        cube(f'S15_tofu_{k}', (mx + math.cos(a) * rr, my + math.sin(a) * rr, z0 + 0.19 + rng.uniform(0.0, 0.03)), (s, s, s * 0.85), tofu_m, rot=(rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), rng.uniform(0, 3)), bevel=0.018)
    for k in range(26):
        a = rng.uniform(0, TAU); rr = rng.uniform(0.03, 0.34)
        if k < 16:
            sphere(f'S15_meatbit_{k}', (mx + math.cos(a) * rr, my + math.sin(a) * rr, z0 + 0.195), rng.uniform(0.018, 0.03), meat_m, scale=(1.3, 1.0, 0.6), segments=8, rings=5)
        elif k < 22:
            cyl(f'S15_scall_{k}', (mx + math.cos(a) * rr, my + math.sin(a) * rr, z0 + 0.205), 0.02, 0.014, scall_m, vertices=8)
        else:
            sphere(f'S15_pep_{k}', (mx + math.cos(a) * rr, my + math.sin(a) * rr, z0 + 0.20), 0.016, mat('s15_peppercorn', '#2a120c', rough=0.35, coat=0.4), segments=8, rings=5)
    # ---------- dandan noodles (right-front)
    A.noodle_bowl('S15_Dandan', (0.72, -0.56, z0), scale=0.52, with_chopsticks=False)
    # resting chopsticks on dandan bowl
    cs_m = mat('s15_chopsticks', '#3f2014', rough=0.32, coat=0.3)
    tube('S15_chopstickA', [(0.36, -0.78, z0 + 0.23), (1.02, -0.34, z0 + 0.24)], 0.016, cs_m, spline='POLY', bevel_res=3)
    tube('S15_chopstickB', [(0.38, -0.72, z0 + 0.23), (1.04, -0.28, z0 + 0.24)], 0.016, cs_m, spline='POLY', bevel_res=3)
    # ---------- long chaoshou (wontons in red oil) right-back
    cx, cy = 0.74, 0.42
    A.bowl_mesh('S15_ChaoshouBowl', (cx, cy, z0), 0.45, 0.21, porcelain_r, rim=0.04, segments=40)
    chaoshou_broth = mat('s15_chaoshou_broth', '#6a1005', rough=0.09, coat=0.65, sss=0.15, noise_bump=0.35, noise_scale=16.0)
    cyl('S15_ChaoshouOil', (cx, cy, z0 + 0.15), 0.395, 0.03, chaoshou_broth, vertices=40)
    wonton_m = mat('s15_wonton', '#ecd9ae', rough=0.38, sss=0.18, coat=0.2, noise_bump=0.15, noise_scale=20.0)
    for k in range(9):
        a = TAU * k / 9 + 0.2; rr = 0.24 if k % 2 == 0 else 0.12
        px, py = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        sphere(f'S15_wonton_{k}', (px, py, z0 + 0.18), 0.092, wonton_m, scale=(1.15, 0.85, 0.6), rot=(0.15, 0.1, a), segments=14, rings=10)
        sphere(f'S15_wonton_tail_{k}', (px + math.cos(a) * 0.08, py + math.sin(a) * 0.08, z0 + 0.185), 0.07, wonton_m, scale=(1.25, 0.5, 0.38), rot=(0, 0, a), segments=12, rings=8)
    for k in range(14):
        a = rng.uniform(0, TAU); rr = rng.uniform(0.02, 0.32)
        cyl(f'S15_chaoshou_scall_{k}', (cx + math.cos(a) * rr, cy + math.sin(a) * rr, z0 + 0.195), 0.02, 0.014, scall_m, vertices=8)
    # chili oil drizzle over wontons
    tube('S15_chiliDrizzle', [(cx - 0.22, cy - 0.1, z0 + 0.21), (cx - 0.05, cy + 0.12, z0 + 0.225), (cx + 0.15, cy - 0.05, z0 + 0.22), (cx + 0.24, cy + 0.14, z0 + 0.21)], 0.018, mat('s15_drizzle', '#c22a0a', rough=0.12, coat=0.5, sss=0.2), bevel_res=2)
    # ---------- tangyou guozi (left-back)
    tx, ty = -0.72, 0.62
    A.bowl_mesh('S15_TangyouPlate', (tx, ty, z0), 0.4, 0.08, plate_m, rim=0.05, segments=40)
    tangyou_m = mat('s15_tangyou', '#b56018', rough=0.14, coat=0.75, coat_rough=0.04, emission='#6e3408', emit_strength=0.25, noise_bump=0.25, noise_scale=22.0)
    sesame_m = mat('s15_sesame', '#f0e2b8', rough=0.4)
    for s in range(5):
        ang = -0.7 + s * 0.35
        dx, dy = math.cos(ang + 1.2), math.sin(ang + 1.2)
        sx, sy = tx + (s - 2) * 0.07, ty - 0.02 + (s - 2) * 0.035
        tube(f'S15_tangyou_stick_{s}', [(sx - dx * 0.24, sy - dy * 0.24, z0 + 0.13), (sx + dx * 0.3, sy + dy * 0.3, z0 + 0.16)], 0.012, stick_m if False else mat('s15_skewer', '#c9a46a', rough=0.55), spline='POLY', bevel_res=2)
        for j in range(3):
            px = sx + dx * (j - 1) * 0.115; py = sy + dy * (j - 1) * 0.115
            sphere(f'S15_tangyou_{s}_{j}', (px, py, z0 + 0.155 + (j % 2) * 0.02), 0.078, tangyou_m, segments=18, rings=12)
            for q in range(4):
                a = rng.uniform(0, TAU); b = rng.uniform(0.2, 1.1)
                sphere(f'S15_sesame_{s}_{j}_{q}', (px + 0.075 * math.sin(b) * math.cos(a), py + 0.075 * math.sin(b) * math.sin(a), z0 + 0.155 + (j % 2) * 0.02 + 0.075 * math.cos(b)), 0.011, sesame_m, scale=(1.2, 0.8, 0.5), segments=6, rings=4)
    # ---------- bingfen (back center)
    bx, by = 0.06, 0.88
    A.bowl_mesh('S15_BingfenBowl', (bx, by, z0), 0.36, 0.2, porcelain, rim=0.03, segments=40)
    syrup = mat('s15_syrup', '#6a2c0c', rough=0.07, coat=0.7, sss=0.2)
    cyl('S15_Syrup', (bx, by, z0 + 0.145), 0.315, 0.025, syrup, vertices=36)
    jelly = mat('s15_jelly', '#d8b488', rough=0.06, coat=0.6, alpha=0.78, sss=0.2, emission='#8a5a2a', emit_strength=0.15)
    for k in range(16):
        a = rng.uniform(0, TAU); rr = rng.uniform(0.0, 0.22)
        s = rng.uniform(0.06, 0.095)
        cube(f'S15_jelly_{k}', (bx + math.cos(a) * rr, by + math.sin(a) * rr, z0 + 0.18 + rng.uniform(0.0, 0.035)), (s, s, s * 0.8), jelly, rot=(rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0, 3)), bevel=0.018)
    for k in range(10):
        a = rng.uniform(0, TAU); rr = rng.uniform(0.02, 0.22)
        sphere(f'S15_haw_{k}', (bx + math.cos(a) * rr, by + math.sin(a) * rr, z0 + 0.225), 0.03, mat('s15_hawthorn', '#a8241a', rough=0.45), scale=(1.2, 0.9, 0.45), segments=8, rings=5)
    for k in range(6):
        a = rng.uniform(0, TAU); rr = rng.uniform(0.04, 0.2)
        sphere(f'S15_raisin_{k}', (bx + math.cos(a) * rr, by + math.sin(a) * rr, z0 + 0.23), 0.028, mat('s15_raisin', '#2a1a18', rough=0.5), scale=(1.3, 0.9, 0.8), segments=8, rings=5)
    mint_m = mat('s15_mint', '#3a9a4a', rough=0.5, sss=0.15)
    for k in range(3):
        A.leaf_cluster(f'S15_mint_{k}', (bx + (k - 1) * 0.09, by + 0.04, z0 + 0.25), n=3, length=0.13, width=0.07, mat_leaf=mint_m, seed=150 + k, droop=0.2, rot=(0.1, 0.1, k * 1.2))
    # ---------- stir-fried greens (left)
    gx, gy = -1.02, 0.1
    A.bowl_mesh('S15_GreensPlate', (gx, gy, z0), 0.34, 0.075, plate_m, rim=0.05, segments=36)
    for k in range(7):
        A.leaf_cluster(f'S15_greens_{k}', (gx + rng.uniform(-0.1, 0.1), gy + rng.uniform(-0.1, 0.1), z0 + 0.12 + k * 0.006), n=5, length=0.26, width=0.13, mat_leaf=leek_m if k % 2 else mat('s15_greens_dark', '#2f6b32', rough=0.5, sss=0.1), seed=160 + k, droop=0.35, rot=(rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0, TAU)))
    for k in range(6):
        sphere(f'S15_garlicbit_{k}', (gx + rng.uniform(-0.15, 0.15), gy + rng.uniform(-0.15, 0.15), z0 + 0.14), 0.03, mat('s15_garlic', '#eadcb8', rough=0.4), scale=(1.2, 0.9, 0.7), segments=8, rings=5)
    # ---------- small bowls, cups, glasses
    for i, (px, py) in enumerate([(-1.28, -0.72), (1.25, -0.92), (1.22, 0.95), (-0.25, 1.36)]):
        A.bowl_mesh(f'S15_RiceBowl_{i}', (px, py, z0), 0.14, 0.085, porcelain, rim=0.02, segments=28)
        cyl(f'S15_Rice_{i}', (px, py, z0 + 0.075), 0.115, 0.03, mat('s15_rice', '#f2ecdc', rough=0.5, noise_bump=0.3, noise_scale=40.0), vertices=28)
    # ---------- steam cards
    steam_specs = [(-0.82, -0.42, 1.2, 0.9, 0.8, 0.3, 0.55, 0.0), (0.72, -0.56, 1.25, 0.95, 0.85, 0.28, 0.55, 1.2), (0.74, 0.42, 1.22, 0.9, 0.8, 0.28, 0.5, 2.4), (-0.02, 0.06, 1.22, 0.95, 0.8, 0.26, 0.5, 3.3), (0.06, 0.88, 1.2, 0.7, 0.65, 0.2, 0.4, 4.0)]
    for i, (x, y, z, sx, sy, op, rise, ph) in enumerate(steam_specs):
        c = L.mist_card(f'S15_Steam_{i}', (x, y, z), sx, sy, '#fff2e0', opacity=op, emit=1.25, noise_scale=2.6, axis='Y')
        for k in range(4):
            t = k / 3.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            c.location = (x + 0.1 * math.sin(t * 4 + ph), y, z + rise * t)
            c.keyframe_insert('location', frame=sf(lf))
        set_interp(c, 'BEZIER', 'AUTO_CLAMPED')
    # ---------- seated diners (backlit, stylized silhouettes)
    coats = [mat('s15_coat_l', '#4a2e2e', rough=0.8), mat('s15_coat_r', '#2e3a4a', rough=0.8), mat('s15_coat_bl', '#3e3a2e', rough=0.8), mat('s15_coat_br', '#4a2e3a', rough=0.8)]
    skin = mat('s15_skin', '#c99774', rough=0.7)
    dinerL = A.stylized_person('S15_DinerL', (-2.15, -0.15, 0), height=1.66, body_mat=coats[0], head_mat=skin, accent_mat=mat('s15_cap_l', '#3a2a2a', rough=0.7), pose='sit', rot_z=math.pi / 2, arm_raise=0.55, cap=True)
    dinerR = A.stylized_person('S15_DinerR', (2.15, -0.22, 0), height=1.7, body_mat=coats[1], head_mat=skin, accent_mat=mat('s15_cap_r', '#2a3440', rough=0.7), pose='sit', rot_z=-math.pi / 2, arm_raise=0.55, cap=True)
    A.stylized_person('S15_DinerBL', (-0.75, 2.25, 0), height=1.64, body_mat=coats[2], head_mat=skin, accent_mat=coats[0], pose='sit', rot_z=0.0, arm_raise=0.35, cap=False)
    A.stylized_person('S15_DinerBR', (1.15, 2.15, 0), height=1.72, body_mat=coats[3], head_mat=skin, accent_mat=coats[1], pose='sit', rot_z=-0.2, arm_raise=0.35, cap=False)
    for nm, (sx, sy) in (('L', (-2.15, -0.15)), ('R', (2.15, -0.22)), ('BL', (-0.75, 2.25)), ('BR', (1.15, 2.15))):
        cyl(f'S15_Stool{nm}', (sx, sy, 0.26), 0.25, 0.52, wood_d, vertices=18, bevel=0.03)
    # diners lean into the toast in sync with the arms (anticipation -> lean-in -> recoil -> settle)
    for dn, sx0, sy0, dirn in ((dinerL, -2.15, -0.15, 1), (dinerR, 2.15, -0.22, -1)):
        for lf, k in [(-HANDLE, 0.0), (0, 0.0), (10, 0.0), (20, -0.30), (40, 0.45), (62, 1.0), (72, 0.74), (86, 0.62), (108, 0.12), (119, 0.0), (shot['n'] + HANDLE - 1, 0.0)]:
            dn.location = (sx0 + dirn * 0.065 * k, sy0 - 0.035 * k, 0.0)
            dn.rotation_euler = (0, 0, (math.pi / 2 if dirn > 0 else -math.pi / 2) + dirn * 0.075 * k)
            dn.keyframe_insert('location', frame=sf(lf)); dn.keyframe_insert('rotation_euler', frame=sf(lf))
        set_interp(dn, 'BEZIER', 'AUTO_CLAMPED')
    # ---------- toast arms + beer mugs (clink contact at local frame 62 == 66.58 s, matching the glass SFX)
    glass = mat('s15_glass', '#dfeef2', rough=0.04, coat=0.8, alpha=0.38)
    beer_m = mat('s15_beer', '#d99a24', rough=0.08, coat=0.5, sss=0.3, emission='#8a5a10', emit_strength=0.3)
    foam_m = mat('s15_foam', '#f4ecd8', rough=0.6, sss=0.2)
    def make_toast(name, side, sleeve_mat, init_pos):
        root = empty(name, init_pos)
        # forearm rising from the lower corner of the frame (down/back toward camera, leaves frame at the bottom)
        tube(name + "_arm", [(0, 0.02, -0.01), (side * 0.20, -0.52, -0.26), (side * 0.46, -1.18, -0.68), (side * 0.80, -2.05, -1.28)], 0.040, sleeve_mat, radii=[0.84, 1.0, 1.14, 1.28], bevel_res=3, parent=root)
        torus(name + "_cuff", (side * 0.035, -0.055, -0.035), 0.058, 0.016, sleeve_mat, rot=(0.55, side * 0.18, 0), parent=root, major_segments=20, minor_segments=8)
        sphere(name + "_hand", (0, 0, 0), 0.058, skin, scale=(1.05, 1.0, 1.08), parent=root, segments=18, rings=12)
        for k in range(4):
            sphere(f'{name}_finger_{k}', (side * (0.010 + k * 0.004), -0.050 + k * 0.012, 0.042 + k * 0.008), 0.017, skin, scale=(1.0, 1.35, 1.0), rot=(0.5, 0, side * 0.2), parent=root, segments=10, rings=8)
        sphere(name + "_thumb", (-side * 0.045, -0.015, 0.03), 0.018, skin, scale=(1.0, 1.3, 1.0), rot=(0.3, 0, side * -0.5), parent=root, segments=10, rings=8)
        # glass mug with handle, beer and a sloshing foam group
        mug = empty(name + "_mug", (0, -0.03, 0.125), parent=root)
        mug.rotation_euler = (0, side * -0.16, 0)
        cyl(name + "_mugGlass", (0, 0, 0), 0.086, 0.195, glass, vertices=22, parent=mug, bevel=0.012)
        cyl(name + "_beer", (0, 0, -0.014), 0.076, 0.15, beer_m, vertices=22, parent=mug)
        torus(name + "_mugRim", (0, 0, 0.098), 0.086, 0.008, glass, parent=mug, major_segments=22, minor_segments=6)
        torus(name + "_mugHandle", (side * 0.098, 0, -0.01), 0.062, 0.017, glass, rot=(math.pi / 2, 0, 0), parent=mug, major_segments=20, minor_segments=6)
        foam = empty(name + "_foamRoot", (0, 0, 0.086), parent=mug)
        for k in range(5):
            a = TAU * k / 5
            sphere(f'{name}_foam_{k}', (math.cos(a) * 0.034, math.sin(a) * 0.034, (k % 2) * 0.014), 0.042, foam_m, scale=(1.2, 1.0, 0.72), parent=foam, segments=14, rings=8)
        sphere(name + "_foamTop", (0, 0, 0.022), 0.045, foam_m, scale=(1.15, 1.0, 0.55), parent=foam, segments=14, rings=8)
        return root, mug, foam
    rest_L = (-2.12, -0.40, 1.44); rest_R = (2.12, -0.42, 1.44)
    hit_L = (-0.085, -1.62, 1.40); hit_R = (0.085, -1.62, 1.40)
    tL, mugL, foamL = make_toast('S15_ToastL', -1, mat('s15_sleeve_l', '#243448', rough=0.82, noise_bump=0.06, noise_scale=24.0), rest_L)
    tR, mugR, foamR = make_toast('S15_ToastR', 1, mat('s15_sleeve_r', '#472622', rough=0.82, noise_bump=0.06, noise_scale=24.0), rest_R)
    def toast_anim(root, mug, foam, side, rest, hit, lag=0.0):
        # (local_frame, hand position, root lean ry, extra mug tilt ry, mug pitch rx, foam slosh scale)
        keys = [
            (-HANDLE, rest, 0.0, 0.0, 0.0, 1.0),
            (0, rest, 0.0, 0.0, 0.0, 1.0),
            (10, rest, 0.0, 0.0, 0.0, 1.0),
            (20, (rest[0] + side * 0.07, rest[1] + 0.06, rest[2] + 0.12), side * 0.10, side * -0.10, -0.06, 0.96),
            (40, ((rest[0] + hit[0]) / 2 + side * 0.06, (rest[1] + hit[1]) / 2 - 0.02, (rest[2] + hit[2]) / 2 + 0.10), side * 0.02, side * -0.02, 0.02, 1.0),
            (58, (hit[0] + side * 0.035, hit[1], hit[2] + 0.015), side * -0.08, side * -0.10, 0.0, 1.02),
            (62, hit, side * -0.17, side * -0.10, 0.03, 1.0),
            (66, (hit[0] + side * 0.02, hit[1], hit[2] + 0.005), side * -0.22, side * -0.16, -0.03, 1.14),
            (72, (hit[0] + side * 0.11, hit[1] + 0.01, hit[2] + 0.05), side * -0.10, side * -0.05, 0.03, 0.94),
            (80, (hit[0] + side * 0.09, hit[1] + 0.01, hit[2] + 0.035), side * -0.08, side * -0.06, 0.0, 1.03),
            (90, (hit[0] + side * 0.14, hit[1] + 0.03, hit[2] + 0.02), side * -0.06, side * -0.04, 0.0, 1.0),
            (104, (rest[0] - side * 0.02, rest[1] + 0.02, rest[2] + 0.02), side * 0.02, 0.0, 0.0, 1.0),
            (119, rest, 0.0, 0.0, 0.0, 1.0),
            (shot['n'] + HANDLE - 1, rest, 0.0, 0.0, 0.0, 1.0),
        ]
        for lf, pos, ry, mry, mrx, fsc in keys:
            lf2 = lf + lag
            root.location = pos; root.rotation_euler = (0, ry, 0)
            root.keyframe_insert('location', frame=sf(lf2)); root.keyframe_insert('rotation_euler', frame=sf(lf2))
            mug.rotation_euler = (mrx, side * -0.16 + mry, 0)
            mug.keyframe_insert('rotation_euler', frame=sf(lf2))
            foam.scale = (fsc, fsc, 0.9 + 0.5 * (fsc - 1.0) + 0.1)
            foam.keyframe_insert('scale', frame=sf(lf2))
        set_interp(root, 'BEZIER', 'AUTO_CLAMPED'); set_interp(mug, 'BEZIER', 'AUTO_CLAMPED'); set_interp(foam, 'BEZIER', 'AUTO_CLAMPED')
    toast_anim(tL, mugL, foamL, -1, rest_L, hit_L, lag=0.0)
    toast_anim(tR, mugR, foamR, 1, rest_R, hit_R, lag=-1.0)   # right arm leads by one frame
    # clink sparkle burst + brief warm flash at contact
    spark_m = emission_mat('s15_spark', '#ffe2a0', 12.0)
    clink = empty('S15_ClinkBurst', (0, -1.63, 1.58))
    for i in range(12):
        a = TAU * i / 12
        sphere(f'S15_clink_{i}', (math.cos(a) * 0.16, -0.04, math.sin(a) * 0.16), 0.022, spark_m, parent=clink, segments=6, rings=4)
    for i in range(6):
        a = TAU * i / 6 + 0.5
        sphere(f'S15_clink2_{i}', (math.cos(a) * 0.075, -0.02, math.sin(a) * 0.075), 0.014, spark_m, parent=clink, segments=6, rings=4)
    for lf, sc in [(0, 0.001), (60, 0.001), (62, 1.2), (65, 1.0), (72, 0.5), (78, 0.001), (shot['n'] + HANDLE - 1, 0.001)]:
        clink.scale = (sc, sc, sc); clink.keyframe_insert('scale', frame=sf(lf))
    set_interp(clink, 'BEZIER', 'AUTO_CLAMPED')
    flash = point_light('S15_ClinkFlash', (0, -1.72, 1.64), 0.0, '#ffe2b0', radius=0.18, shadow=False)
    for lf, en in [(0, 0.0), (60, 0.0), (62, 55.0), (66, 26.0), (74, 0.0), (shot['n'] + HANDLE - 1, 0.0)]:
        flash.data.energy = en; flash.data.keyframe_insert('energy', frame=sf(lf))
    set_interp(flash.data, 'BEZIER', 'AUTO_CLAMPED')
    # ---------- night market background
    # string lights
    bulb_m = emission_mat('s15_bulb', '#ffd28a', 9.0)
    for row, (y0, z0_, sag) in enumerate([(4.8, 4.6, 0.8), (6.5, 5.0, 0.9), (8.0, 5.2, 0.7)]):
        pts = [(-7.5 + i * 1.25, y0, z0_ - sag * math.sin(math.pi * i / 12)) for i in range(13)]
        tube(f'S15_Wire_{row}', pts, 0.014, mat('s15_wire', '#111111', rough=0.8), spline='BEZIER', bevel_res=1)
        for i, p in enumerate(pts):
            sphere(f'S15_Bulb_{row}_{i}', (p[0], p[1], p[2] - 0.1), 0.07, bulb_m, segments=10, rings=6)
    # bokeh lights
    bok_cols = ['#ffc070', '#ff8a4a', '#ffd8a0', '#ff5a3a', '#ff4a9a']
    for i in range(46):
        x = rng.uniform(-4.5, 4.5); y = rng.uniform(5.5, 9.0); z = rng.uniform(1.8, 4.4)
        sphere(f'S15_Bokeh_{i}', (x, y, z), rng.uniform(0.08, 0.18), emission_mat('s15_bokeh_' + str(i % 5), bok_cols[i % 5], 8.0), segments=12, rings=8)
    # stall silhouettes
    cube('S15_Stall1', (-3.8, 8.8, 1.9), (4.2, 2.0, 3.8), mat('s15_stall_dark', '#18141c', rough=0.8))
    cube('S15_Stall1Win', (-3.8, 7.78, 2.2), (2.8, 0.05, 1.3), emission_mat('s15_stallwin', '#ffb45a', 1.6))
    A.chinese_roof('S15_StallRoof1', (-3.8, 8.8, 3.85), 5.0, 2.8, 0.8, mat('s15_stall_tile', '#2a2024', rough=0.6), mat('s15_stall_ridge', '#4a3a34', rough=0.5), upturn=0.4, ribs=3)
    cube('S15_Stall2', (3.9, 9.2, 2.0), (4.4, 2.0, 4.0), mat('s15_stall_dark', '#18141c', rough=0.8))
    cube('S15_Stall2Win', (3.9, 8.18, 2.3), (3.0, 0.05, 1.4), emission_mat('s15_stallwin2', '#ff9a4a', 1.5))
    A.chinese_roof('S15_StallRoof2', (3.9, 9.2, 4.05), 5.2, 2.8, 0.8, mat('s15_stall_tile', '#2a2024', rough=0.6), mat('s15_stall_ridge', '#4a3a34', rough=0.5), upturn=0.4, ribs=3)
    # hanging lanterns
    lant_m = mat('s15_lantern', '#d42a1c', rough=0.35, emission='#ff3a1a', emit_strength=1.3, coat=0.3)
    for i, (lx, ly, lz) in enumerate([(-5.2, 6.2, 4.1), (-1.6, 6.8, 4.5), (1.8, 6.8, 4.6), (5.2, 6.2, 4.2)]):
        A.lantern(f'S15_Lantern_{i}', (lx, ly, lz), radius=0.26, emit=1.2, light_energy=0, body_mat=lant_m)
        point_light(f'S15_LanternLight_{i}', (lx, ly - 0.2, lz - 0.1), 55, '#ff8a4a', radius=0.4, shadow=False)
    # neon sign 成都味道 on back stall
    cube('S15_NeonBoard', (0, 9.6, 3.5), (3.2, 0.2, 1.0), mat('s15_neonboard', '#141018', rough=0.4), bevel=0.05)
    text3d('S15_NeonText', '成都味道', (0, 9.46, 3.5), 0.62, mat('s15_neon_pink', '#ff4a9a', rough=0.3, emission='#ff2a8a', emit_strength=3.4), font=L.FONT_SERIF_BLACK, extrude=0.03, rot=(math.pi / 2, 0, 0), spacing=1.08)
    L.mist_card('S15_GlowWarm', (-2.5, 9.5, 2.8), 9, 5, '#ff7a3a', opacity=0.26, emit=1.6, noise_scale=1.0, axis='Y')
    L.mist_card('S15_GlowPink', (3.2, 9.8, 3.0), 8, 5, '#ff4a8a', opacity=0.2, emit=1.6, noise_scale=1.0, axis='Y')
    L.mist_card('S15_MistBack', (0, 11.5, 4.2), 26, 9, '#3a2a44', opacity=0.35, emit=0.6, noise_scale=0.8, axis='Y')
    # lights
    area_light('S15_Overhead', (0.2, 0.4, 4.4), (0, 0, 0.95), energy=620, color='#ffd39a', size=1.8, shadow=True)
    spot_light('S15_Key', (-2.6, -3.4, 4.2), (0, 0, 1.0), energy=520, color='#ffd2a2', size=40, blend=0.5, radius=0.4)
    area_light('S15_Rim', (2.6, 2.6, 3.2), (0, 0, 1.1), energy=420, color='#ff9a5a', size=2.6, shadow=False)
    area_light('S15_Fill', (2.2, -4.2, 2.6), (0, 0, 1.1), energy=120, color='#6f8fc8', size=3.0, shadow=False)
    point_light('S15_TableWarm', (0, -0.2, 2.6), 90, '#ffb86a', radius=0.5, shadow=False)
    # camera
    cam = add_camera('S15_Cam', lens=50, dof=True, fstop=2.8)
    tgt = empty('S15_Target', (0, 0, 0.92))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (-0.8, -4.9, 5.4), (0, 0, 0.9), 50),
        (10, (-0.7, -4.8, 5.25), (0, 0, 0.92), 50),
        (52, (0.1, -4.7, 3.15), (0, 0, 1.0), 50),
        (86, (0.95, -5.1, 1.85), (0, 0, 1.12), 50),
        (110, (1.38, -5.35, 1.68), (0, 0, 1.16), 50),
        (119, (1.45, -5.42, 1.66), (0, 0, 1.17), 50),
    ], shot['n'], handheld=0.012)
    C.finalize_scene(shot, preview=preview, exposure=0.25)
    return scene

# ============================================================================= S16 雪山下的公园城市
def build_S16(shot, preview=False):
    scene = L.reset_scene()
    L.make_world([(0.0, '#ffd28a'), (0.12, '#ffa468'), (0.28, '#d47f88'), (0.48, '#8a86aa'), (0.72, '#486a9e'), (1.0, '#1e3c6e')], strength=0.95)
    rng = random.Random(1616)
    sphere('S16_SunDisc', (-78, 172, 35), 12.5, emission_mat('s16_sun', '#ffd08a', 18.0), segments=28, rings=14)
    L.mist_card('S16_SunGlow', (-76, 150, 36), 52, 38, '#ffc27a', opacity=0.36, emit=2.0, noise_scale=0.8, axis='Y')
    sun = sun_light('S16_Sun', (-80, 85, 52), (0, 20, 18), energy=5.2, color='#ffbe7c', angle=0.04)
    area_light('S16_Fill', (60, 10, 52), (0, 20, 20), energy=36000, color='#8fb4e8', size=60, size_y=40, shadow=False)
    area_light('S16_WarmRim', (-42, 22, 32), (0, 20, 20), energy=20000, color='#ffb070', size=40, size_y=26, shadow=False)
    # snow materials
    rock = mat('snow_rock', '#3b566e', rough=0.86, noise_bump=0.32, noise_scale=0.35, emission='#1f344c', emit_strength=0.1)
    rock2 = mat('snow_rock2', '#4c6984', rough=0.86, noise_bump=0.32, noise_scale=0.3, emission='#294158', emit_strength=0.1)
    rock_near = mat('snow_rock_near', '#2f4a60', rough=0.88, noise_bump=0.3, noise_scale=0.5)
    snow = mat('snow_cap', '#f3f1ee', rough=0.55, sss=0.08, emission='#d8e2f0', emit_strength=0.12, noise_bump=0.1, noise_scale=0.5)
    snow_warm = mat('snow_cap_warm', '#f6ece2', rough=0.55, sss=0.08, emission='#e8c8b8', emit_strength=0.12, noise_bump=0.1, noise_scale=0.5)
    smat_cool = C.snow_mountain_mat('s16_snowmat_cool', rock='#3b566e', snow='#f2f0ee', snowline=0.53, noise_scale=2.8, noise_amt=0.26, emission=0.08, strata_freq=5.2, strata_warp=3.6)
    smat_warm = C.snow_mountain_mat('s16_snowmat_warm', rock='#4a627c', snow='#f7ebe2', snowline=0.51, noise_scale=2.4, noise_amt=0.28, emission=0.1, strata_freq=4.8, strata_warp=3.8)
    smat_far = C.snow_mountain_mat('s16_snowmat_far', rock='#4c6780', snow='#f3e6e0', snowline=0.57, noise_scale=2.2, noise_amt=0.24, emission=0.1, strata_freq=4.4, strata_warp=3.4)
    peaks = [
        (-14, 38, 24, 46, rock, snow, (1.3, 0.85, 1.0), 161, 0.40, 0.50),
        (-48, 60, 27, 42, rock2, snow_warm, (1.3, 0.85, 1.0), 162, 0.44, 0.48),
        (16, 54, 23, 36, rock, snow, (1.35, 0.85, 1.0), 163, 0.46, 0.50),
        (50, 64, 27, 38, rock2, snow_warm, (1.3, 0.85, 1.0), 164, 0.44, 0.46),
        (-82, 84, 28, 32, rock, snow_warm, (1.3, 0.85, 1.0), 165, 0.5, 0.46),
        (84, 90, 28, 34, rock2, snow, (1.3, 0.85, 1.0), 166, 0.5, 0.46),
        (-34, 72, 26, 44, rock2, snow, (1.25, 0.8, 1.0), 167, 0.42, 0.50),
        (-66, 74, 22, 34, rock, snow, (1.3, 0.85, 1.0), 181, 0.5, 0.52),
        (34, 44, 18, 27, rock2, snow_warm, (1.3, 0.85, 1.0), 182, 0.48, 0.52),
        (-28, 48, 18, 30, rock, snow_warm, (1.3, 0.85, 1.0), 183, 0.48, 0.52),
        (68, 82, 24, 33, rock2, snow, (1.3, 0.85, 1.0), 184, 0.5, 0.48),
    ]
    for i, (mx, my, mr, mh, mrk, snw, sc, sd, sl, jg) in enumerate(peaks):
        sm = smat_cool if i % 3 == 0 else (smat_warm if i % 3 == 1 else smat_far)
        C.mountain_peak(f'S16_peak_{i}', (mx, my, -1), mr, mh, sm, mat_snow=None, seed=sd, scale=sc, jag=jg, levels=16, segments=48, peak_shift=0.16 + 0.05 * (i % 3))
    for i, (mx, my, mr, mh, sd) in enumerate([(-32, 22, 15, 12, 168), (22, 20, 16, 11, 169), (-60, 26, 17, 13, 170), (58, 28, 18, 14, 171)]):
        C.mountain_peak(f'S16_ridge_{i}', (mx, my, -1), mr, mh, smat_far if i % 2 else smat_cool, seed=sd, scale=(1.5, 0.75, 1.0), jag=0.42, levels=12, segments=32, peak_shift=0.2)
    # cloud sea
    cloud_warm = C.soft_cloud_mat('s16_cloud_warm', '#f6d6c0', emit=0.5)
    cloud_rose = C.soft_cloud_mat('s16_cloud_rose', '#eec2bc', emit=0.45)
    cloud_cool = C.soft_cloud_mat('s16_cloud_cool', '#c9d5e2', emit=0.35)
    C.cloud_bank('S16_clouds_front', (0, 9, 1.2), 114, 22, 6.8, 38, cloud_warm, seed=171, puff_r=(3.4, 7.2))
    C.cloud_bank('S16_clouds_mid', (-4, 22, 2.8), 136, 22, 8.2, 40, cloud_rose, seed=172, puff_r=(4.0, 8.2))
    C.cloud_bank('S16_clouds_back', (8, 36, 4.2), 156, 22, 9.5, 36, cloud_warm, seed=173, puff_r=(4.2, 8.8))
    C.cloud_bank('S16_clouds_left', (-40, 14, 2.2), 60, 18, 6.0, 22, cloud_rose, seed=174, puff_r=(3.2, 6.4))
    C.cloud_bank('S16_clouds_right', (42, 15, 2.4), 60, 18, 6.2, 22, cloud_warm, seed=175, puff_r=(3.2, 6.4))
    # foreground cloud bank below city
    C.cloud_bank('S16_clouds_fg', (0, -36, -2.2), 110, 18, 4.8, 26, cloud_cool, seed=176, puff_r=(3.4, 6.8))
    C.cloud_bank('S16_clouds_frontlow', (0, -27, -1.4), 112, 20, 5.2, 30, cloud_rose, seed=177, puff_r=(3.4, 6.6))
    # ---------- Chengdu skyline foreground
    ground_m = mat('s16_city_ground', '#162432', rough=0.85)
    cube('S16_CityBase', (0, -16, -0.8), (110, 44, 1.6), ground_m, bevel=0.4)
    win_lit = emission_mat('s16_win_warm', '#ffc27a', 3.4)
    win_cool = emission_mat('s16_win_cool', '#9fd2f0', 2.6)
    win_dark = mat('s16_win_dark', '#0e1c2a', rough=0.25, metal=0.4)
    facades = [mat('s16_fac_a', '#1e3448', rough=0.3, metal=0.35), mat('s16_fac_b', '#2a4054', rough=0.35, metal=0.3), mat('s16_fac_c', '#34405a', rough=0.45)]
    for i in range(36):
        x = rng.uniform(-36, 36); y = rng.uniform(-26, -7); h = rng.uniform(3.6, 10.5)
        if abs(x - 5) < 6 and abs(y + 18) < 5:
            h = min(h, 4.2)
        if abs(x + 11) < 7 and abs(y + 20) < 5:
            h = min(h, 4.6)
        A.city_building(f'S16_bld_{i}', (x, y, 0), rng.uniform(2.6, 4.6), rng.uniform(2.6, 4.2), h, facades[i % 3], win_lit if i % 3 else win_cool, win_dark, cols=max(2, int(h * 0.4)), rows=max(2, int(h / 1.5)), lit_ratio=rng.uniform(0.30, 0.52), seed=1800 + i, bevel=0.10, roof_detail=(i % 2 == 0), lit_mat2=win_cool if i % 3 == 0 else win_lit, dim_mat=emission_mat('s16_win_dim', '#ffb060', 1.2), podium=(h > 7.5))
    A.tv_tower_339('S16_Tower339', (5, -18, 0), scale=0.054)
    A.twin_towers('S16_TwinTowers', (-11, -20, 0), scale=0.17)
    # warm glow over city
    L.mist_card('S16_CityGlow', (0, -8, 6.0), 70, 10, '#ffc27a', opacity=0.24, emit=1.2, noise_scale=1.0, axis='Y')
    # mist cards
    mist_specs = [(-4, -46, 8, 90, 12, '#f4d2b8', 0.22, 1.0), (6, 12, 8, 130, 13, '#f6d6c2', 0.34, 0.9), (-8, 27, 10, 150, 15, '#f2cfc2', 0.32, 0.8), (10, 46, 12, 160, 16, '#f6d8c8', 0.28, 0.7), (-20, 30, 16, 70, 12, '#f8dcc8', 0.24, 0.9)]
    for i, (x, y, z, sx, sy, colr, op, ns) in enumerate(mist_specs):
        c = L.mist_card(f'S16_Mist_{i}', (x, y, z), sx, sy, colr, opacity=op, emit=1.2, noise_scale=ns, axis='Y')
        for k in range(3):
            t = k / 2.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            c.location = (x + 2.2 * math.sin(t * 2.6 + i * 1.1), y, z)
            c.keyframe_insert('location', frame=sf(lf))
        set_interp(c, 'BEZIER', 'AUTO_CLAMPED')
    # birds near sun
    bird_m = mat('s16_bird', '#2a2a34', rough=0.8)
    for i in range(6):
        bx = -62 + i * 5.0 + rng.uniform(-2, 2); by = 74 + rng.uniform(-4, 4); bz = 42 + rng.uniform(-3, 4)
        r = empty(f'S16_bird_{i}', (bx, by, bz))
        verts = [(-1.1, 0, 0.4), (0, 0, 0), (1.1, 0, 0.4), (0, 0, 0.1)]
        mesh_obj(f'S16_birdmesh_{i}', verts, [(0, 1, 3), (1, 2, 3)], bird_m, parent=r)
        for k in range(3):
            t = k / 2.0; lf = -HANDLE + t * (shot['n'] - 1 + 2 * HANDLE)
            r.location = (bx + 18 * (t - 0.5), by, bz + 3 * math.sin(t * 3 + i))
            r.keyframe_insert('location', frame=sf(lf))
        set_interp(r, 'BEZIER', 'AUTO_CLAMPED')
    # camera slow pull-back + rise
    cam = add_camera('S16_Cam', lens=24, dof=True, fstop=8.0)
    tgt = empty('S16_Target', (0, 24, 22.5))
    cam.data.dof.focus_object = tgt
    camera_path(cam, tgt, [
        (0, (-6, -58, 22), (0, 22, 21), 24),
        (10, (-5.8, -60.4, 22.6), (0, 22, 21.2), 24),
        (70, (-4.2, -82, 30), (0, 27, 24.5), 24),
        (136, (-3, -98, 36), (0, 30, 26), 24),
        (143, (-2.8, -99.6, 36.5), (0, 30, 26.2), 24),
    ], shot['n'])
    C.finalize_scene(shot, preview=preview, exposure=0.15)
    return scene
