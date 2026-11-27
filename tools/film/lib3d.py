import bpy, math
from mathutils import Vector

def reset(fps=12):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'BLENDER_EEVEE'
    s.eevee.taa_render_samples = 5
    s.render.resolution_x, s.render.resolution_y = 486, 864
    s.render.fps = fps
    s.render.image_settings.file_format = 'PNG'
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    for k, v in (('use_shadows', True), ('use_raytracing', False), ('shadow_ray_count', 1), ('shadow_step_count', 4), ('use_volumetric_shadows', False)):
        try: setattr(s.eevee, k, v)
        except Exception as ex: print('skip', k, ex)
    return s

_mats = {}
def mat(name, color, rough=0.55, emit=0.0, img=None, sss=0.0):
    key = (name, tuple(color), rough, emit, img)
    if key in _mats and _mats[key].name in bpy.data.materials:
        return _mats[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    if sss:
        try:
            b.inputs['Subsurface Weight'].default_value = sss
            b.inputs['Subsurface Radius'].default_value = (0.6, 0.25, 0.15)
        except Exception:
            pass
    if emit:
        b.inputs['Emission Color'].default_value = (*color, 1)
        b.inputs['Emission Strength'].default_value = emit
    if img:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(img)
        nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
        nt.links.new(tex.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emit or 1.0
    _mats[key] = m
    return m

def setmat(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o

def sphere(loc, scale, m, parent=None, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    o = bpy.context.object; o.scale = scale; bpy.ops.object.shade_smooth(); setmat(o, m)
    if parent: o.parent = parent
    return o

def box(loc, size, m, bevel=0.03, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3
        bpy.ops.object.shade_smooth()
    setmat(o, m)
    if parent: o.parent = parent
    return o

def cyl(loc, r, depth, m, rot=(0, 0, 0), parent=None, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; bpy.ops.object.shade_smooth(); setmat(o, m)
    md = o.modifiers.new('b', 'BEVEL'); md.width = min(r, depth) * 0.3; md.segments = 3
    if parent: o.parent = parent
    return o

def capsule(p1, p2, r, m, parent=None):
    p1, p2 = Vector(p1), Vector(p2)
    mid = (p1 + p2) / 2; d = p2 - p1
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=mid)
    o = bpy.context.object
    o.scale = (r, r, d.length / 2 + r * 0.6)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    bpy.ops.object.shade_smooth(); setmat(o, m)
    if parent: o.parent = parent
    return o

def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o)
    o.location = loc
    if parent: o.parent = parent
    return o

def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None:
        o.rotation_mode = 'XYZ'; o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None: o.scale = scale; o.keyframe_insert('scale', frame=f)

SKIN = (0.93, 0.70, 0.58); SKIN2 = (0.80, 0.55, 0.42)

class Person:
    """stylized character, origin at feet. arms hang from shoulder pivots; rotate pivots on X to raise forward."""
    def __init__(self, name, loc=(0, 0, 0), skin=SKIN, hair=(0.18, 0.10, 0.06), shirt=(0.85, 0.45, 0.55),
                 pants=(0.25, 0.28, 0.40), bun=True, h=1.0, tired=False, long_hair=False):
        self.root = empty(name, loc)
        R = self.root; s = h
        sk = mat(name + 'skin', skin, 0.5, sss=0.15); sh = mat(name + 'shirt', shirt, 0.8)
        pa = mat(name + 'pants', pants, 0.8); ha = mat(name + 'hair', hair, 0.45)
        white = mat('eyew', (0.97, 0.97, 0.97), 0.3); dark = mat('pupil', (0.04, 0.03, 0.03), 0.2)
        # legs with hip + knee pivots
        self.hipL = empty(name + 'hipL', (-0.11 * s, 0, 0.84 * s), R)
        self.hipR = empty(name + 'hipR', (0.11 * s, 0, 0.84 * s), R)
        self.knL = empty(name + 'knL', (0, 0, -0.40 * s), self.hipL)
        self.knR = empty(name + 'knR', (0, 0, -0.40 * s), self.hipR)
        for hp, kn in ((self.hipL, self.knL), (self.hipR, self.knR)):
            capsule((0, 0, 0), (0, 0, -0.40 * s), 0.105 * s, pa, hp)
            capsule((0, 0, 0), (0, 0, -0.36 * s), 0.09 * s, pa, kn)
            sphere((0, -0.06 * s, -0.42 * s), (0.085 * s, 0.15 * s, 0.065 * s), mat('shoe', (0.95, 0.95, 0.95), 0.6), kn)
        # torso pivot (for bending)
        self.waist = empty(name + 'waist', (0, 0, 0.85 * s), R)
        W = self.waist
        sphere((0, 0, 0.36 * s), (0.23 * s, 0.16 * s, 0.30 * s), sh, W)
        sphere((0, 0, 0.05 * s), (0.22 * s, 0.155 * s, 0.17 * s), pa, W)
        for x in (-0.19, 0.19):
            sphere((x * s, 0, 0.56 * s), (0.09 * s, 0.09 * s, 0.08 * s), sh, W)
        capsule((0, 0, 0.62 * s), (0, 0, 0.74 * s), 0.065 * s, sk, W)
        # head pivot
        self.head = empty(name + 'head', (0, 0, 0.80 * s), W)
        H = self.head
        sphere((0, 0, 0.18 * s), (0.20 * s, 0.19 * s, 0.22 * s), sk, H)
        for x in (-0.075, 0.075):
            sphere((x * s, -0.165 * s, 0.21 * s), (0.042 * s, 0.025 * s, 0.05 * s), white, H)
            sphere((x * s, -0.188 * s, 0.205 * s), (0.022 * s, 0.012 * s, 0.028 * s), dark, H)
            if tired:
                sphere((x * s, -0.172 * s, 0.16 * s), (0.045 * s, 0.015 * s, 0.014 * s), mat('bags', (0.45, 0.30, 0.35), 0.6), H)
            # brows
            b = sphere((x * s, -0.17 * s, 0.285 * s), (0.045 * s, 0.01 * s, 0.009 * s), ha, H)
            if tired: b.rotation_euler = (0, (0.25 if x < 0 else -0.25), 0)
        sphere((0, -0.2 * s, 0.15 * s), (0.026 * s, 0.03 * s, 0.03 * s), mat(name + 'nose', SKIN2 if skin == SKIN else skin, 0.5), H)
        self.mouth = sphere((0, -0.178 * s, 0.075 * s), (0.045 * s, 0.01 * s, 0.012 * s), mat('mouth', (0.45, 0.12, 0.15), 0.4), H)
        sphere((-0.205 * s, 0, 0.17 * s), (0.03 * s, 0.03 * s, 0.045 * s), sk, H)
        sphere((0.205 * s, 0, 0.17 * s), (0.03 * s, 0.03 * s, 0.045 * s), sk, H)
        # hair cap
        sphere((0, 0.02 * s, 0.24 * s), (0.215 * s, 0.205 * s, 0.2 * s), ha, H)
        sphere((0, -0.08 * s, 0.33 * s), (0.17 * s, 0.12 * s, 0.07 * s), ha, H)
        if bun:
            sphere((0, 0.10 * s, 0.43 * s), (0.10 * s, 0.10 * s, 0.09 * s), ha, H)
        if long_hair:
            sphere((0, 0.10 * s, 0.05 * s), (0.20 * s, 0.10 * s, 0.25 * s), ha, H)
        if tired:
            for i, (x, z) in enumerate([(-0.12, 0.42), (0.08, 0.45), (0.15, 0.38)]):
                capsule((x * s, 0.05 * s, z * s), ((x + 0.05) * s, 0.0, (z + 0.07) * s), 0.012 * s, ha, H)
        # arms
        self.shL = empty(name + 'shL', (-0.22 * s, 0, 0.56 * s), W)
        self.shR = empty(name + 'shR', (0.22 * s, 0, 0.56 * s), W)
        self.elL = empty(name + 'elL', (0, 0, -0.30 * s), self.shL)
        self.elR = empty(name + 'elR', (0, 0, -0.30 * s), self.shR)
        for shp, elp in ((self.shL, self.elL), (self.shR, self.elR)):
            capsule((0, 0, 0), (0, 0, -0.30 * s), 0.075 * s, sh, shp)
            capsule((0, 0, 0), (0, 0, -0.26 * s), 0.055 * s, sk, elp)
            sphere((0, 0, -0.31 * s), (0.06 * s, 0.05 * s, 0.07 * s), sk, elp)
        self.handR = empty(name + 'handR', (0, -0.02, -0.33 * s), self.elR)
        self.handL = empty(name + 'handL', (0, -0.02, -0.33 * s), self.elL)

    def pose_arms(self, f, sl=(0, 0, 0), sr=(0, 0, 0), el=(0, 0, 0), er=(0, 0, 0)):
        key(self.shL, f, rot=sl); key(self.shR, f, rot=sr); key(self.elL, f, rot=el); key(self.elR, f, rot=er)

    def cradle(self, f):
        # both arms forward and curled to hold a baby at chest
        self.pose_arms(f, sl=(-1.1, 0, -0.35), sr=(-1.1, 0, 0.35), el=(-0.9, 0, 0.6), er=(-0.9, 0, -0.6))

    def rest(self, f):
        self.pose_arms(f, sl=(0, 0, -0.08), sr=(0, 0, 0.08), el=(-0.1, 0, 0), er=(-0.1, 0, 0))

def baby(loc, parent=None, crying=False):
    root = empty('baby', loc, parent)
    sw = mat('swaddle', (0.55, 0.72, 0.92), 0.85); sk = mat('babyskin', (0.96, 0.76, 0.66), 0.5, sss=0.2)
    sphere((0, 0, 0), (0.14, 0.12, 0.27), sw, root).rotation_euler = (0, 1.45, 0)
    head = empty('babyhead', (0.30, 0, 0.03), root)
    sphere((0, 0, 0), (0.12, 0.115, 0.12), sk, head)
    sphere((0.01, 0, 0.05), (0.11, 0.105, 0.07), mat('hat', (0.98, 0.85, 0.55), 0.8), head)
    dark = mat('pupil', (0.04, 0.03, 0.03), 0.2)
    eyes = []
    for y in (-0.035, 0.035):
        eyes.append(sphere((0.03, y, -0.085), (0.02, 0.012, 0.006), dark, head))
    mouth = sphere((0.075, 0, -0.08), (0.02, 0.02, 0.008), mat('bmouth', (0.6, 0.2, 0.22), 0.4), head)
    head.rotation_euler = (0, -1.3, 0)
    return root, head, mouth, eyes

def look_cam(cam, target):
    d = Vector(target) - cam.location
    cam.rotation_mode = 'XYZ'
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def camera(f_loc_target, lens=35):
    """list of (frame, loc, target)"""
    bpy.ops.object.camera_add(); cam = bpy.context.object; cam.data.lens = lens
    bpy.context.scene.camera = cam
    for f, loc, tgt in f_loc_target:
        cam.location = loc; look_cam(cam, tgt)
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    return cam

def world(color, strength):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*color, 1); bg.inputs[1].default_value = strength

def light(kind, loc, energy, color=(1, 1, 1), size=1.0, rot=(0, 0, 0)):
    bpy.ops.object.light_add(type=kind, location=loc, rotation=rot)
    l = bpy.context.object; l.data.energy = energy; l.data.color = color
    if kind == 'AREA': l.data.size = size
    else:
        try: l.data.shadow_soft_size = size
        except Exception: pass
    return l

# ---------- sets ----------
def bedroom(night=True):
    wall = mat('wall', (0.62, 0.66, 0.80) if night else (0.92, 0.86, 0.78), 0.9)
    floor = mat('floor', (0.55, 0.38, 0.26), 0.6)
    box((0, 0, -0.05), (8, 8, 0.1), floor, 0)
    box((0, 2.0, 1.5), (8, 0.1, 3.2), wall, 0)
    box((-2.6, 0, 1.5), (0.1, 8, 3.2), wall, 0)
    # window on back wall
    box((-0.9, 1.94, 1.75), (1.2, 0.04, 1.2), mat('frame', (0.95, 0.95, 0.95), 0.5), 0.02)
    box((-0.9, 1.92, 1.75), (1.05, 0.04, 1.05), mat('sky', (0.05, 0.08, 0.22) if night else (0.55, 0.75, 0.95), 0.3, emit=1.2), 0)
    if night:
        sphere((-0.6, 1.89, 2.0), (0.13, 0.02, 0.13), mat('moon', (1.0, 0.95, 0.75), 0.3, emit=6.0))
        for x, z in [(-1.2, 2.1), (-1.05, 1.5), (-0.5, 1.45), (-1.25, 1.75)]:
            sphere((x, 1.89, z), (0.015, 0.01, 0.015), mat('star', (1, 1, 1), 0.3, emit=8))
    # crib
    wood = mat('crib', (0.97, 0.94, 0.90), 0.6)
    cx, cy = 0.9, 1.2
    box((cx, cy, 0.55), (1.2, 0.7, 0.12), mat('mattress', (0.85, 0.88, 0.98), 0.9), 0.04)
    for x in (cx - 0.6, cx + 0.6):
        for y in (cy - 0.35, cy + 0.35):
            cyl((x, y, 0.5), 0.035, 1.0, wood)
    for y in (cy - 0.35, cy + 0.35):
        box((cx, y, 0.98), (1.25, 0.05, 0.05), wood, 0.02)
        for i in range(9):
            cyl((cx - 0.5 + i * 0.125, y, 0.78), 0.012, 0.4, wood, verts=12)
    for x in (cx - 0.6, cx + 0.6):
        box((x, cy, 0.78), (0.05, 0.7, 0.45), wood, 0.02)
    # rug, lamp, dresser
    cyl((0, 0, 0.005), 1.3, 0.01, mat('rug', (0.85, 0.70, 0.75), 0.95))
    box((-2.0, 1.4, 0.4), (0.8, 0.6, 0.8), mat('dresser', (0.80, 0.62, 0.45), 0.6), 0.04)
    cyl((-2.0, 1.4, 0.95), 0.05, 0.3, mat('lampbase', (0.9, 0.9, 0.9), 0.5))
    sphere((-2.0, 1.4, 1.2), (0.16, 0.16, 0.13), mat('lampshade', (1.0, 0.82, 0.55), 0.5, emit=3.0 if night else 0.3))
    # door on side wall
    box((-2.54, -0.8, 1.05), (0.06, 0.95, 2.1), mat('door', (0.96, 0.95, 0.93), 0.5), 0.02)
    sphere((-2.49, -0.45, 1.0), (0.04, 0.04, 0.04), mat('knob', (0.85, 0.7, 0.3), 0.25))
    # clock
    cl = cyl((0.9, 1.94, 2.35), 0.22, 0.05, mat('clock', (0.98, 0.98, 0.98), 0.4), rot=(math.pi / 2, 0, 0))
    hands = []
    for L, w_ in ((0.14, 0.022), (0.19, 0.014)):
        piv = empty('hand', (0.9, 1.90, 2.35))
        box((0, 0, L / 2), (w_, 0.01, L), mat('pupil', (0.04, 0.03, 0.03), 0.2), 0, piv)
        hands.append(piv)
    if night:
        world((0.05, 0.06, 0.14), 0.35)
        light('POINT', (-2.0, 1.2, 1.3), 120, (1.0, 0.72, 0.45), 0.3)
        light('AREA', (-0.9, 1.6, 1.8), 60, (0.6, 0.7, 1.0), 1.2, rot=(math.radians(-90), 0, 0))
        light('AREA', (1.5, -3, 3), 80, (0.75, 0.8, 1.0), 3, rot=(math.radians(50), 0, math.radians(20)))
    else:
        world((0.9, 0.85, 0.8), 0.6)
        light('SUN', (0, 0, 5), 3.0, (1, 0.95, 0.88), 2, rot=(math.radians(40), 0, math.radians(30)))
    return (cx, cy), hands

def livingroom():
    wall = mat('lwall', (0.95, 0.88, 0.78), 0.9)
    box((0, 0, -0.05), (10, 10, 0.1), mat('lfloor', (0.72, 0.55, 0.40), 0.6), 0)
    box((0, 1.6, 1.5), (10, 0.1, 3.2), wall, 0)
    box((1.4, 1.54, 1.7), (1.4, 0.04, 1.3), mat('lsky', (0.65, 0.82, 1.0), 0.3, emit=2.0), 0.02)
    sofa = mat('sofa', (0.40, 0.55, 0.58), 0.9)
    box((0, 0.9, 0.25), (2.6, 0.9, 0.5), sofa, 0.08)
    box((0, 1.3, 0.75), (2.6, 0.3, 0.7), sofa, 0.1)
    for x in (-1.35, 1.35): box((x, 0.9, 0.5), (0.25, 0.9, 0.55), sofa, 0.08)
    box((0, -0.3, 0.22), (1.2, 0.6, 0.06), mat('table', (0.85, 0.68, 0.48), 0.5), 0.02)
    for x in (-0.5, 0.5):
        for y in (-0.5, -0.1): cyl((x, y, 0.1), 0.03, 0.2, mat('table', (0.85, 0.68, 0.48), 0.5))
    for x, c in ((-0.25, (0.95, 0.5, 0.45)), (0.3, (0.5, 0.6, 0.95))):
        cyl((x, -0.3, 0.31), 0.05, 0.12, mat('cup' + str(x), c, 0.4))
    cyl((-1.9, 1.2, 0.25), 0.2, 0.5, mat('pot', (0.9, 0.9, 0.88), 0.5))
    for i in range(6):
        a = i * 1.05
        sphere((-1.9 + 0.12 * math.cos(a), 1.2 + 0.12 * math.sin(a), 0.7 + 0.08 * (i % 2)), (0.12, 0.12, 0.22), mat('leaf', (0.30, 0.55, 0.30), 0.6))
    world((0.95, 0.9, 0.85), 0.35)
    light('SUN', (0, 0, 5), 2.2, (1, 0.94, 0.85), 2, rot=(math.radians(45), 0, math.radians(-30)))
    light('AREA', (1.4, 0.8, 1.8), 40, (0.8, 0.9, 1.0), 2, rot=(math.radians(-90), 0, 0))

def phone(parent=None, loc=(0, 0, 0), img=None, img2=None, swap_frame=None):
    root = empty('phone', loc, parent)
    box((0, 0, 0), (0.16, 0.012, 0.32), mat('phonebody', (0.08, 0.08, 0.1), 0.3), 0.02, root)
    scr = box((0, -0.0075, 0), (0.148, 0.002, 0.305), mat('screen', (1, 1, 1), 0.2, emit=1.4, img=img), 0, root)
    # UV map default cube maps fine on -Y face? use a plane instead for reliable texture
    bpy.data.objects.remove(scr)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.0072, 0), rotation=(math.pi / 2, 0, 0))
    p = bpy.context.object; p.scale = (0.148, 0.305, 1); p.parent = root
    setmat(p, mat('screen', (1, 1, 1), 0.2, emit=1.3, img=img))
    if img2:
        m2 = mat('screen2', (1, 1, 1), 0.2, emit=1.3, img=img2)
        p.data.materials.append(m2)
        # swap via material index keyframes is not animatable; use two planes and hide
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.0074, 0), rotation=(math.pi / 2, 0, 0))
        p2 = bpy.context.object; p2.scale = (0.148, 0.305, 1); p2.parent = root; setmat(p2, m2)
        p2.hide_render = True; p2.keyframe_insert('hide_render', frame=1)
        p2.hide_render = False; p2.keyframe_insert('hide_render', frame=swap_frame)
    return root
