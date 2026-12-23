# -*- coding: utf-8 -*-
"""Core procedural 3D helpers for 《成都 · 烟火与雪山》 (Blender 4.5 LTS, EEVEE Next)."""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Euler, Matrix
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONT_SERIF = str(ROOT / "assets" / "fonts" / "NotoSerifSC-Bold.ttf")
FONT_SERIF_BLACK = str(ROOT / "assets" / "fonts" / "NotoSerifSC-Black.ttf")
FONT_SANS = str(ROOT / "assets" / "fonts" / "NotoSansSC-Regular.ttf")
HANDLE = 6

# ----------------------------------------------------------------------------- colour utils
def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hexc(h, alpha=1.0):
    h = h.lstrip('#')
    r, g, b = (int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    return (srgb_to_lin(r), srgb_to_lin(g), srgb_to_lin(b), alpha)

def col(c, alpha=1.0):
    if isinstance(c, str):
        return hexc(c, alpha)
    if len(c) == 3:
        return (c[0], c[1], c[2], alpha)
    return c

def mixc(c1, c2, t):
    a, b = col(c1), col(c2)
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(4))

# ----------------------------------------------------------------------------- scene reset
def reset_scene():
    _MATS.clear()
    _FONTS.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.render.fps = 24
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    return scene

def link(obj, collection=None):
    (collection or bpy.context.scene.collection).objects.link(obj)
    return obj

def deselect_all():
    for o in bpy.context.selected_objects:
        o.select_set(False)

def set_active(obj):
    deselect_all()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

def apply_scale(obj):
    set_active(obj)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

def add_bevel(obj, width=0.04, segments=2, angle=0.6):
    if width <= 0:
        return obj
    m = obj.modifiers.new("Bevel", 'BEVEL')
    m.width = width
    m.segments = segments
    m.limit_method = 'ANGLE'
    m.angle_limit = angle
    return obj

def smooth(obj, angle=None):
    for p in obj.data.polygons:
        p.use_smooth = True
    if angle is not None:
        try:
            set_active(obj)
            bpy.ops.object.shade_smooth_by_angle(angle=angle)
        except Exception:
            pass
    return obj

# ----------------------------------------------------------------------------- materials
_MATS = {}

def mat(name, color, rough=0.5, metal=0.0, emission=None, emit_strength=0.0,
        alpha=1.0, sss=0.0, sss_radius=(0.4, 0.15, 0.08), coat=0.0, coat_rough=0.1,
        transmission=0.0, ior=1.45, noise_bump=0.0, noise_scale=8.0, noise_detail=3.0,
        spec=0.5, blend=False, backface=False, unique=False):
    """Create (or fetch) a PBR Principled material. Colors are sRGB hex or linear RGBA."""
    if not unique and name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    base = col(color)
    bsdf.inputs['Base Color'].default_value = base
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if 'Specular IOR Level' in bsdf.inputs:
        bsdf.inputs['Specular IOR Level'].default_value = spec
    if 'IOR' in bsdf.inputs:
        bsdf.inputs['IOR'].default_value = ior
    if emission is not None:
        bsdf.inputs['Emission Color'].default_value = col(emission)
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    if alpha < 1.0:
        bsdf.inputs['Alpha'].default_value = alpha
        blend = True
    if sss > 0:
        for k, v in (('Subsurface Weight', sss), ('Subsurface Radius', sss_radius), ('Subsurface Scale', 0.25)):
            if k in bsdf.inputs:
                try:
                    bsdf.inputs[k].default_value = v
                except Exception:
                    pass
    if coat > 0:
        for k, v in (('Coat Weight', coat), ('Coat Roughness', coat_rough)):
            if k in bsdf.inputs:
                bsdf.inputs[k].default_value = v
    if transmission > 0 and 'Transmission Weight' in bsdf.inputs:
        bsdf.inputs['Transmission Weight'].default_value = transmission
    if noise_bump > 0:
        tex = nt.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = noise_scale
        tex.inputs['Detail'].default_value = noise_detail
        tex.inputs['Roughness'].default_value = 0.6
        bump = nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = noise_bump
        bump.inputs['Distance'].default_value = 0.15
        nt.links.new(tex.outputs['Fac'], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    if blend:
        try:
            m.surface_render_method = 'BLENDED'
            m.use_transparent_shadow = True
        except Exception:
            pass
        try:
            m.blend_method = 'BLEND'
        except Exception:
            pass
    if backface:
        m.use_backface_culling = False
    _MATS[name] = m
    return m

def emission_mat(name, color, strength=5.0, unique=False):
    if not unique and name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = col(color)
    em.inputs['Strength'].default_value = strength
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    _MATS[name] = m
    return m

def soft_alpha_mat(name, color, opacity=0.5, emit=1.0, noise_scale=2.5, axis='Y', power=1.2,
                   invert=False, unique=False):
    """Soft gradient + noise breakup alpha material for mist cards / steam."""
    if not unique and name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    mix = nt.nodes.new('ShaderNodeMixShader')
    trans = nt.nodes.new('ShaderNodeBsdfTransparent')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = col(color)
    em.inputs['Strength'].default_value = emit
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    if axis == 'Y':
        nt.links.new(sep.outputs['Y'], ramp.inputs['Fac'])
    elif axis == 'X':
        nt.links.new(sep.outputs['X'], ramp.inputs['Fac'])
    else:
        nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    e0, e1 = ramp.color_ramp.elements[0], ramp.color_ramp.elements[1]
    if invert:
        e0.position, e1.position = 0.0, 1.0
        e0.color = (1, 1, 1, 1); e1.color = (0, 0, 0, 1)
    else:
        e0.position, e1.position = 0.0, 1.0
        e0.color = (0, 0, 0, 1); e1.color = (1, 1, 1, 1)
    mid = ramp.color_ramp.elements.new(0.45)
    mid.color = (0.35, 0.35, 0.35, 1) if not invert else (0.65, 0.65, 0.65, 1)
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = noise_scale
    noise.inputs['Detail'].default_value = 4.0
    noise.inputs['Roughness'].default_value = 0.6
    nt.links.new(tc.outputs['Generated'], noise.inputs['Vector'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(ramp.outputs['Color'], mul.inputs[0])
    nt.links.new(noise.outputs['Fac'], mul.inputs[1])
    # soft window in X and Y so cards never show hard rectangular edges
    def _edge(sock):
        m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; m1.inputs[1].default_value = math.pi
        nt.links.new(sock, m1.inputs[0])
        m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'SINE'
        nt.links.new(m1.outputs[0], m2.inputs[0])
        m3 = nt.nodes.new('ShaderNodeMath'); m3.operation = 'POWER'; m3.inputs[1].default_value = 0.9
        nt.links.new(m2.outputs[0], m3.inputs[0])
        return m3.outputs[0]
    ex = _edge(sep.outputs['X']); ey = _edge(sep.outputs['Y'])
    mxy = nt.nodes.new('ShaderNodeMath'); mxy.operation = 'MULTIPLY'
    nt.links.new(ex, mxy.inputs[0]); nt.links.new(ey, mxy.inputs[1])
    mul2 = nt.nodes.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'
    nt.links.new(mul.outputs[0], mul2.inputs[0]); nt.links.new(mxy.outputs[0], mul2.inputs[1])
    mul3 = nt.nodes.new('ShaderNodeMath'); mul3.operation = 'MULTIPLY'
    mul3.inputs[1].default_value = min(1.0, opacity * 1.8)
    nt.links.new(mul2.outputs[0], mul3.inputs[0])
    nt.links.new(mul3.outputs[0], mix.inputs['Fac'])
    nt.links.new(trans.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    try:
        m.surface_render_method = 'BLENDED'
        m.use_transparent_shadow = False
    except Exception:
        pass
    _MATS[name] = m
    return m

def water_mat(name, deep='#0b4a52', foam='#bfeef0', rough=0.08, bump=0.45, scale=1.2):
    if name in _MATS:
        return _MATS[name]
    m = mat(name, deep, rough=rough, metal=0.15, coat=0.6, coat_rough=0.05, unique=True)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mapping = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['Object'], mapping.inputs['Vector'])
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = scale
    noise.inputs['Detail'].default_value = 5.0
    noise.inputs['Roughness'].default_value = 0.55
    nt.links.new(mapping.outputs['Vector'], noise.inputs['Vector'])
    bumpn = nt.nodes.new('ShaderNodeBump')
    bumpn.inputs['Strength'].default_value = bump
    bumpn.inputs['Distance'].default_value = 0.25
    nt.links.new(noise.outputs['Fac'], bumpn.inputs['Height'])
    nt.links.new(bumpn.outputs['Normal'], bsdf.inputs['Normal'])
    # subtle foam/light variation in base color
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = col(deep)
    ramp.color_ramp.elements[1].position = 0.82
    ramp.color_ramp.elements[1].color = col(mixc(deep, foam, 0.16))
    nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    _MATS[name] = m
    return m

# ----------------------------------------------------------------------------- geometry helpers
def _new_mesh_obj(name, mesh, loc=(0, 0, 0), rot=(0, 0, 0), mat_=None, parent=None, collection=None):
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    if mat_ is not None:
        if isinstance(mat_, (list, tuple)):
            for mm in mat_:
                mesh.materials.append(mm)
        else:
            mesh.materials.append(mat_)
    if parent is not None:
        obj.parent = parent
    link(obj, collection)
    return obj

def cube(name, loc, scale, material, rot=(0, 0, 0), bevel=0.0, segments=2, parent=None, collection=None):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(mesh); bm.free()
    obj = _new_mesh_obj(name, mesh, loc, rot, material, parent, collection)
    obj.scale = scale
    apply_scale(obj)
    if bevel > 0:
        add_bevel(obj, min(bevel, min(scale) * 0.45), segments)
    return obj

def plane(name, loc, sx, sy, material, rot=(0, 0, 0), subdiv=0, parent=None, collection=None):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=max(1, subdiv + 1), y_segments=max(1, subdiv + 1), size=0.5)
    bm.to_mesh(mesh); bm.free()
    obj = _new_mesh_obj(name, mesh, loc, rot, material, parent, collection)
    obj.scale = (sx, sy, 1)
    apply_scale(obj)
    return obj

def sphere(name, loc, radius, material, scale=(1, 1, 1), rot=(0, 0, 0), segments=28, rings=16,
           parent=None, collection=None, smooth_shade=True):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=radius)
    bm.to_mesh(mesh); bm.free()
    obj = _new_mesh_obj(name, mesh, loc, rot, material, parent, collection)
    obj.scale = scale
    if smooth_shade:
        smooth(obj)
    return obj

def ico(name, loc, radius, material, subdiv=2, scale=(1, 1, 1), rot=(0, 0, 0), parent=None, collection=None):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    bm.to_mesh(mesh); bm.free()
    obj = _new_mesh_obj(name, mesh, loc, rot, material, parent, collection)
    obj.scale = scale
    smooth(obj)
    return obj

def cyl(name, loc, radius, depth, material, vertices=24, radius2=None, rot=(0, 0, 0), bevel=0.0,
        parent=None, collection=None, smooth_shade=True, caps=True):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=vertices,
                          radius1=radius, radius2=radius if radius2 is None else radius2, depth=depth)
    bm.to_mesh(mesh); bm.free()
    obj = _new_mesh_obj(name, mesh, loc, rot, material, parent, collection)
    if smooth_shade:
        for p in mesh.polygons:
            p.use_smooth = len(p.vertices) == 4
    if bevel > 0:
        add_bevel(obj, bevel, 2)
    return obj

def cone(name, loc, radius, depth, material, vertices=24, rot=(0, 0, 0), parent=None, collection=None):
    return cyl(name, loc, radius, depth, material, vertices=vertices, radius2=0.001, rot=rot,
               parent=parent, collection=collection)

def torus(name, loc, major, minor, material, rot=(0, 0, 0), major_segments=48, minor_segments=10,
          parent=None, collection=None, scale=(1, 1, 1)):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for i in range(major_segments):
        a0 = 2 * math.pi * i / major_segments
        for j in range(minor_segments):
            a1 = 2 * math.pi * j / minor_segments
            r = major + minor * math.cos(a1)
            x, y, z = r * math.cos(a0), r * math.sin(a0), minor * math.sin(a1)
            bm.verts.new((x, y, z))
    bm.verts.ensure_lookup_table()
    for i in range(major_segments):
        ni = (i + 1) % major_segments
        for j in range(minor_segments):
            nj = (j + 1) % minor_segments
            v1 = bm.verts[i * minor_segments + j]
            v2 = bm.verts[ni * minor_segments + j]
            v3 = bm.verts[ni * minor_segments + nj]
            v4 = bm.verts[i * minor_segments + nj]
            bm.faces.new((v1, v2, v3, v4))
    bm.to_mesh(mesh); bm.free()
    obj = _new_mesh_obj(name, mesh, loc, rot, material, parent, collection)
    obj.scale = scale
    smooth(obj)
    return obj

def tube(name, points, radius, material, spline='BEZIER', cyclic=False, resolution=12,
         bevel_res=3, taper=None, radii=None, parent=None, collection=None):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.resolution_u = resolution
    cu.bevel_depth = radius
    cu.bevel_resolution = bevel_res
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER' if spline == 'BEZIER' else 'POLY')
    if spline == 'BEZIER':
        sp.bezier_points.add(len(points) - 1)
        for i, p in enumerate(points):
            bp = sp.bezier_points[i]
            bp.co = p
            bp.handle_left_type = 'AUTO'
            bp.handle_right_type = 'AUTO'
            if radii is not None:
                bp.radius = radii[i]
    else:
        sp.points.add(len(points) - 1)
        for i, p in enumerate(points):
            sp.points[i].co = (p[0], p[1], p[2], 1.0)
            if radii is not None:
                sp.points[i].radius = radii[i]
    sp.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, cu)
    if isinstance(material, (list, tuple)):
        for mm in material:
            cu.materials.append(mm)
    else:
        cu.materials.append(material)
    if parent is not None:
        obj.parent = parent
    link(obj, collection)
    return obj

def mesh_obj(name, verts, faces, material, loc=(0, 0, 0), rot=(0, 0, 0), smooth_shade=False,
             parent=None, collection=None, uvs=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    if uvs is not None:
        uv = mesh.uv_layers.new(name="UVMap")
        for poly in mesh.polygons:
            for li in poly.loop_indices:
                vi = mesh.loops[li].vertex_index
                uv.data[li].uv = uvs[vi]
    obj = _new_mesh_obj(name, mesh, loc, rot, material, parent, collection)
    if smooth_shade:
        smooth(obj)
    return obj

# ----------------------------------------------------------------------------- text
_FONTS = {}

def get_font(path):
    if path not in _FONTS:
        _FONTS[path] = bpy.data.fonts.load(path)
    return _FONTS[path]

def text3d(name, body, loc, size, material, font=FONT_SERIF, extrude=0.015, bevel=0.0,
           align='CENTER', valign='CENTER', rot=(math.pi / 2, 0, 0), spacing=1.0,
           line_spacing=1.0, parent=None, collection=None, scale=(1, 1, 1)):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.font = get_font(font)
    cu.size = size
    cu.align_x = align
    cu.align_y = valign
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.space_character = spacing
    cu.space_line = line_spacing
    cu.resolution_u = 6
    obj = bpy.data.objects.new(name, cu)
    obj.location = loc
    obj.rotation_euler = rot
    obj.scale = scale
    cu.materials.append(material)
    if parent is not None:
        obj.parent = parent
    link(obj, collection)
    return obj

# ----------------------------------------------------------------------------- lights
def track_to(obj, target, track_axis='TRACK_NEGATIVE_Z', up_axis='UP_Y'):
    c = obj.constraints.new('TRACK_TO')
    c.target = target
    c.track_axis = track_axis
    c.up_axis = up_axis
    return c

def empty(name, loc=(0, 0, 0), parent=None, collection=None):
    obj = bpy.data.objects.new(name, None)
    obj.location = loc
    obj.empty_display_size = 0.5
    if parent is not None:
        obj.parent = parent
    link(obj, collection)
    return obj

def sun_light(name, loc, target=(0, 0, 0), energy=3.0, color='#ffd9a0', angle=0.06, shadow=True):
    data = bpy.data.lights.new(name, 'SUN')
    data.energy = energy
    data.color = col(color)[:3]
    data.angle = angle
    data.use_shadow = shadow
    obj = bpy.data.objects.new(name, data)
    obj.location = loc
    link(obj)
    t = empty(name + "_tgt", target)
    track_to(obj, t)
    return obj

def area_light(name, loc, target, energy, color='#ffd6a0', size=4.0, size_y=None, shape='RECTANGLE', shadow=True):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.color = col(color)[:3]
    data.shape = shape
    data.size = size
    if size_y is not None:
        data.size_y = size_y
    data.use_shadow = shadow
    obj = bpy.data.objects.new(name, data)
    obj.location = loc
    link(obj)
    t = empty(name + "_tgt", target)
    track_to(obj, t)
    return obj

def point_light(name, loc, energy, color='#ffd08a', radius=0.3, shadow=True):
    data = bpy.data.lights.new(name, 'POINT')
    data.energy = energy
    data.color = col(color)[:3]
    data.shadow_soft_size = radius
    data.use_shadow = shadow
    obj = bpy.data.objects.new(name, data)
    obj.location = loc
    link(obj)
    return obj

def spot_light(name, loc, target, energy, color='#fff0d0', size=45.0, blend=0.4, radius=0.2, shadow=True):
    data = bpy.data.lights.new(name, 'SPOT')
    data.energy = energy
    data.color = col(color)[:3]
    data.spot_size = math.radians(size)
    data.spot_blend = blend
    data.shadow_soft_size = radius
    data.use_shadow = shadow
    obj = bpy.data.objects.new(name, data)
    obj.location = loc
    link(obj)
    t = empty(name + "_tgt", target)
    track_to(obj, t)
    return obj

# ----------------------------------------------------------------------------- world
def make_world(colors, strength=1.0, ambient=1.0):
    """colors: list of (pos, hex/rgb) stops, pos 0 = bottom/horizon, 1 = zenith."""
    world = bpy.data.worlds.new("CDWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs['Strength'].default_value = strength
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    mapn = nt.nodes.new('ShaderNodeMapRange')
    mapn.inputs['From Min'].default_value = -0.08
    mapn.inputs['From Max'].default_value = 0.55
    mapn.inputs['To Min'].default_value = 0.0
    mapn.inputs['To Max'].default_value = 1.0
    nt.links.new(sep.outputs['Z'], mapn.inputs['Value'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'EASE'
    nt.links.new(mapn.outputs['Result'], ramp.inputs['Fac'])
    els = ramp.color_ramp.elements
    els[0].position = colors[0][0]; els[0].color = col(colors[0][1])
    els[1].position = colors[-1][0]; els[1].color = col(colors[-1][1])
    for pos, c in colors[1:-1]:
        e = els.new(pos); e.color = col(c)
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    nt.links.new(bg.outputs[0], out.inputs['Surface'])
    return world

# ----------------------------------------------------------------------------- atmosphere helpers
def mist_card(name, loc, sx, sy, color, opacity=0.5, emit=1.0, rot=(math.pi / 2, 0, 0),
              noise_scale=2.0, axis='Y', parent=None, invert=False, power=1.0):
    m = soft_alpha_mat("MIST_" + color + f"_{opacity}_{noise_scale}_{axis}_{invert}", color, opacity, emit,
                       noise_scale, axis, power, invert)
    return plane(name, loc, sx, sy, m, rot=rot, parent=parent)

def cloud_puff(name, loc, scale, material, seed=0, parent=None, count=7, spread=0.5, collection=None):
    rng = random.Random(seed)
    root = empty(name, loc, parent=parent, collection=collection)
    for i in range(count):
        dx = rng.uniform(-1, 1) * spread * scale[0]
        dy = rng.uniform(-1, 1) * spread * scale[1] * 0.6
        dz = rng.uniform(-0.25, 0.3) * scale[2]
        r = rng.uniform(0.45, 0.8)
        s = (scale[0] * r, scale[1] * r, scale[2] * r)
        ico(f"{name}_{i}", (dx, dy, dz), 1.0, material, subdiv=2, scale=s, parent=root, collection=collection)
    return root

def particle(name, loc, radius, material, parent=None, collection=None, segments=8, rings=6):
    return sphere(name, loc, radius, material, segments=segments, rings=rings, parent=parent, collection=collection)

# ----------------------------------------------------------------------------- camera & animation
def sf(local):
    """local core frame (0..N-1) -> Blender scene frame (core = 7..N+6)."""
    return local + HANDLE + 1

def add_camera(name, lens=35.0, sensor=36.0, dof=True, fstop=2.8, focus=None, clip_start=0.05, clip_end=1000):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.sensor_width = sensor
    cam_data.clip_start = clip_start
    cam_data.clip_end = clip_end
    cam_data.dof.use_dof = dof
    cam_data.dof.aperture_fstop = fstop
    cam_data.dof.aperture_blades = 7
    if focus is not None:
        cam_data.dof.focus_object = focus
    cam = bpy.data.objects.new(name, cam_data)
    link(cam)
    bpy.context.scene.camera = cam
    return cam

def camera_path(cam, target, keys, n_frames, handheld=0.0, lens_keys=True, target_keys=True):
    """keys: list of (local_frame, cam_loc, target_loc, focal_mm).
    Adds 0.4s holds at start/end automatically if not present; adds handle keys at -6 / n+5.
    """
    cam_data = cam.data
    if target is None:
        target = empty(cam.name + "_target")
        cam_data.dof.focus_object = target
    # normalize keys; ensure start and end hold keys
    keys = sorted(keys, key=lambda k: k[0])
    if keys[0][0] > 0:
        keys.insert(0, (0, keys[0][1], keys[0][2], keys[0][3]))
    if keys[-1][0] < n_frames - 1:
        keys.append((n_frames - 1, keys[-1][1], keys[-1][2], keys[-1][3]))
    first = keys[0]
    last = keys[-1]
    all_keys = [(-HANDLE, first[1], first[2], first[3])] + keys + [(n_frames + HANDLE - 1, last[1], last[2], last[3])]
    for lf, cloc, tloc, lens in all_keys:
        f = sf(lf)
        cam.location = cloc
        cam.keyframe_insert('location', frame=f)
        if target_keys:
            target.location = tloc
            target.keyframe_insert('location', frame=f)
        if lens_keys:
            cam_data.lens = lens
            cam_data.keyframe_insert('lens', frame=f)
    # set bezier + auto-clamped handles
    for ob in [cam, target, cam_data]:
        if not ob.animation_data or not ob.animation_data.action:
            continue
        for fc in iter_fcurves(ob):
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'
            if handheld > 0 and ob is cam and fc.data_path == 'location' and fc.array_index in (0, 2):
                mod = fc.modifiers.new('NOISE')
                mod.strength = handheld
                mod.scale = 16.0
                mod.phase = 3.1 * (fc.array_index + 1)
            fc.update()
    if cam.constraints.get("Track") is None:
        c = cam.constraints.new('TRACK_TO')
        c.name = "Track"
        c.target = target
        c.track_axis = 'TRACK_NEGATIVE_Z'
        c.up_axis = 'UP_Y'
    return target

def iter_fcurves(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    try:
        if len(act.fcurves):
            return list(act.fcurves)
    except Exception:
        pass
    out = []
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(list(cb.fcurves))
    except Exception:
        pass
    return out

def set_interp(ob, interp='BEZIER', handle='AUTO_CLAMPED'):
    for fc in iter_fcurves(ob):
        for kp in fc.keyframe_points:
            kp.interpolation = interp
            kp.handle_left_type = handle
            kp.handle_right_type = handle
        fc.update()

def key_loc(ob, local_frame, loc, interp=None):
    ob.location = loc
    ob.keyframe_insert('location', frame=sf(local_frame))
    if interp:
        for fc in iter_fcurves(ob):
            for kp in fc.keyframe_points:
                if abs(kp.co[0] - sf(local_frame)) < 0.01:
                    kp.interpolation = interp

def key_rot(ob, local_frame, rot, interp=None):
    ob.rotation_euler = rot
    ob.keyframe_insert('rotation_euler', frame=sf(local_frame))
    if interp:
        for fc in iter_fcurves(ob):
            for kp in fc.keyframe_points:
                if abs(kp.co[0] - sf(local_frame)) < 0.01:
                    kp.interpolation = interp

def key_scale(ob, local_frame, scale, interp=None):
    ob.scale = scale
    ob.keyframe_insert('scale', frame=sf(local_frame))
    if interp:
        for fc in iter_fcurves(ob):
            for kp in fc.keyframe_points:
                if abs(kp.co[0] - sf(local_frame)) < 0.01:
                    kp.interpolation = interp

def key_hide(ob, local_frame, hidden):
    ob.hide_render = hidden
    ob.hide_viewport = hidden
    ob.keyframe_insert('hide_render', frame=sf(local_frame))
    ob.keyframe_insert('hide_viewport', frame=sf(local_frame))

def key_emission_strength(ob, mat_name, local_frame, strength):
    m = bpy.data.materials.get(mat_name)
    if not m:
        return
    bsdf = m.node_tree.nodes.get("Principled BSDF") or m.node_tree.nodes.get("Emission")
    if not bsdf:
        return
    inp = bsdf.inputs.get('Emission Strength') or bsdf.inputs.get('Strength')
    if inp is None:
        return
    inp.default_value = strength
    inp.keyframe_insert('default_value', frame=sf(local_frame))

def animate_drift(ob, n_frames, amp=(1.0, 0, 0), cycles=1.0, phase=0.0, base=None):
    """Smooth sinusoidal drift using keyframes (good for mist, leaves, lanterns)."""
    b = Vector(base if base is not None else ob.location)
    for i in range(5):
        t = i / 4.0
        lf = t * (n_frames - 1)
        s = math.sin(2 * math.pi * cycles * t + phase)
        ob.location = b + Vector(amp) * s
        ob.keyframe_insert('location', frame=sf(lf))
    set_interp(ob, 'BEZIER', 'AUTO_CLAMPED')

# ----------------------------------------------------------------------------- render setup
def setup_render(shot, preview=False, samples=None, exposure=None, glare=True, dispersion=0.01):
    scene = bpy.context.scene
    n = shot["n"]
    scene.frame_start = 1
    scene.frame_end = n + HANDLE * 2
    scene.render.fps = 24
    scene.render.fps_base = 1.0
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
    scene.render.resolution_x = 960 if preview else 1920
    scene.render.resolution_y = 540 if preview else 1080
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = 1.0
    scene.render.pixel_aspect_y = 1.0
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '8'
    scene.render.image_settings.compression = 15
    scene.render.film_transparent = False
    scene.render.use_file_extension = True
    scene.render.use_overwrite = True
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.5
    scene.render.motion_blur_position = 'CENTER'
    ee = scene.eevee
    ee.taa_render_samples = samples if samples else (16 if preview else 64)
    for k, v in dict(
        use_raytracing=True, ray_tracing_method='SCREEN', use_shadows=True,
        shadow_ray_count=2, shadow_step_count=6, use_gtao=True, gtao_distance=2.0,
        use_fast_gi=True, fast_gi_ray_count=2, fast_gi_step_count=8, fast_gi_quality=0.5,
        motion_blur_steps=8, motion_blur_max=48, bokeh_max_size=100.0,
        use_bokeh_jittered=True, bokeh_overblur=5.0, use_volumetric_shadows=True,
    ).items():
        try:
            setattr(ee, k, v)
        except Exception:
            pass
    try:
        ee.ray_tracing_options.resolution_scale = '2'
        ee.ray_tracing_options.screen_trace_quality = 0.5
        ee.ray_tracing_options.screen_trace_thickness = 0.2
    except Exception:
        pass
    try:
        ee.shadow_pool_size = '2048'
    except Exception:
        pass
    vs = scene.view_settings
    vs.view_transform = 'AgX'
    try:
        vs.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    vs.exposure = shot.get("exposure", 0.0) if exposure is None else exposure
    vs.gamma = 1.0
    scene.display_settings.display_device = 'sRGB'
    # compositor: subtle fog glow + lens dispersion; vignette/grain added in final post
    scene.use_nodes = glare
    if glare:
        nt = scene.node_tree
        nt.nodes.clear()
        rl = nt.nodes.new('CompositorNodeRLayers')
        gl = nt.nodes.new('CompositorNodeGlare')
        gl.glare_type = 'FOG_GLOW'
        gl.quality = 'HIGH'
        try:
            gl.threshold = 1.1
            gl.size = 7
            gl.mix = -0.82
            gl.iterations = 2
            gl.color_modulation = 0.35
        except Exception:
            pass
        for nm, val in (('Threshold', 1.1), ('Size', 0.55), ('Strength', 0.35)):
            if nm in gl.inputs:
                try:
                    gl.inputs[nm].default_value = val
                except Exception:
                    pass
        ld = nt.nodes.new('CompositorNodeLensdist')
        ld.inputs['Distortion'].default_value = 0.0
        ld.inputs['Dispersion'].default_value = dispersion
        ld.inputs['Fit'].default_value = True
        comp = nt.nodes.new('CompositorNodeComposite')
        nt.links.new(rl.outputs['Image'], gl.inputs['Image'])
        nt.links.new(gl.outputs['Image'], ld.inputs['Image'])
        nt.links.new(ld.outputs['Image'], comp.inputs['Image'])
    return scene

def set_output(scene, path):
    scene.render.filepath = str(path)

def save_blend(path):
    path = str(path)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=path)

# ----------------------------------------------------------------------------- geometry nodes scatter
def make_scatter_plane(name, loc, sx, sy, density, collection_name, seed=0, scale_min=0.7,
                       scale_max=1.25, rot_max_z=6.283, mat_=None, rot=(0, 0, 0)):
    """Geometry Nodes scatter: Distribute Points on Faces -> Instance on Points (collection)."""
    obj = plane(name, loc, sx, sy, mat_ if mat_ else mat("scatter_ground", "#203a2a"), rot=rot)
    ng = bpy.data.node_groups.new(name + "_GN", 'GeometryNodeTree')
    ng.interface.new_socket(name="Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = ng.nodes, ng.links
    gin = N.new('NodeGroupInput'); gout = N.new('NodeGroupOutput')
    dist = N.new('GeometryNodeDistributePointsOnFaces')
    dist.distribute_method = 'RANDOM'
    dist.inputs['Density'].default_value = density
    dist.inputs['Seed'].default_value = seed
    ci = N.new('GeometryNodeCollectionInfo')
    ci.inputs['Collection'].default_value = bpy.data.collections.get(collection_name)
    ci.inputs['Separate Children'].default_value = True
    ci.inputs['Reset Children'].default_value = True
    iop = N.new('GeometryNodeInstanceOnPoints')
    rv_scale = N.new('FunctionNodeRandomValue')
    rv_scale.data_type = 'FLOAT'
    rv_scale.inputs['Min'].default_value = scale_min
    rv_scale.inputs['Max'].default_value = scale_max
    rv_scale.inputs['Seed'].default_value = seed + 11
    rv_rot = N.new('FunctionNodeRandomValue')
    rv_rot.data_type = 'FLOAT_VECTOR'
    rv_rot.inputs['Min'].default_value = (0, 0, 0)
    rv_rot.inputs['Max'].default_value = (0, 0, rot_max_z)
    rv_rot.inputs['Seed'].default_value = seed + 23
    comb = N.new('ShaderNodeCombineXYZ')
    L.new(rv_scale.outputs['Value'], comb.inputs['X'])
    L.new(rv_scale.outputs['Value'], comb.inputs['Y'])
    L.new(rv_scale.outputs['Value'], comb.inputs['Z'])
    L.new(gin.outputs[0], dist.inputs['Mesh'])
    L.new(dist.outputs['Points'], iop.inputs['Points'])
    L.new(ci.outputs['Instances'], iop.inputs['Instance'])
    L.new(comb.outputs[0], iop.inputs['Scale'])
    L.new(rv_rot.outputs['Value'], iop.inputs['Rotation'])
    L.new(iop.outputs['Instances'], gout.inputs[0])
    mod = obj.modifiers.new(name + "_Scatter", 'NODES')
    mod.node_group = ng
    return obj

def make_instance_collection(name, builder, n=1):
    """Create a collection containing n variants built by builder(index, collection)."""
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    for i in range(n):
        builder(i, coll)
    return coll

def set_visibility_keys(ob, ranges, n_frames):
    """ranges: list of (start_local, end_local) where object visible (scale=1); hidden otherwise via hide_render keys."""
    # Collect boundary frames
    frames = set([0, n_frames - 1])
    for a, b in ranges:
        frames.update([max(0, a - 1), a, b, min(n_frames - 1, b + 1)])
    frames = sorted(frames)
    def visible(f):
        return any(a <= f <= b for a, b in ranges)
    for f in frames:
        key_hide(ob, f, not visible(f))
    # constant interpolation for hide keys
    for fc in iter_fcurves(ob):
        if fc.data_path in ('hide_render', 'hide_viewport'):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'
