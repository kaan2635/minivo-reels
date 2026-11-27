import bpy, math, sys, os
sys.path.insert(0, '/home/claude/film')
from lib3d import *

UP = '/mnt/user-data/uploads/Minivo 2/'
IMG_NEXT = UP + 'AppStore/android-ekran-goruntuleri-2.0/06-siradaki.png'
IMG_TRAIN = UP + 'AppStore/android-ekran-goruntuleri/03-uyku-egitimi.png'
PI = math.pi
LEN = {'s1': 67, 's2': 80, 's3': 54, 's4': 38, 's5': 79, 's6': 91, 's7': 107, 's8': 50}

def rock(p, frames, amp=0.12, period=24):
    for f in range(1, frames + 1, 3):
        a = math.sin(f / period * 2 * PI)
        key(p.root, f, rot=(0, 0, p.root.rotation_euler.z if False else p._rz + a * amp))
        key(p.waist, f, rot=(0, a * 0.05, 0))

def elif_(loc, rz, tired=True):
    p = Person('elif', loc, shirt=(0.88, 0.55, 0.65), pants=(0.35, 0.33, 0.45), tired=tired)
    p.root.rotation_euler = (0, 0, rz); p._rz = rz
    return p

def zeynep(loc, rz):
    p = Person('zeynep', loc, skin=(0.85, 0.62, 0.48), hair=(0.08, 0.05, 0.04), shirt=(0.98, 0.78, 0.35),
               pants=(0.20, 0.30, 0.45), bun=False, long_hair=True)
    p.root.rotation_euler = (0, 0, rz); p._rz = rz
    return p

def sit(p, f=1):
    key(p.hipL, f, rot=(-1.5, 0, 0)); key(p.hipR, f, rot=(-1.5, 0, 0))
    key(p.knL, f, rot=(1.5, 0, 0)); key(p.knR, f, rot=(1.5, 0, 0))

def build(name):
    s = reset(); s.frame_start = 1; s.frame_end = LEN[name]
    if name == 's1':
        bedroom(True)
        e = elif_((0.0, 0.2, 0), 0.25)
        e.cradle(1)
        b, bh, bm, _ = baby((-0.08, -0.30, 0.40), e.waist)
        b.rotation_euler = (0, 0, -0.35)
        rock(e, LEN[name], 0.14)
        camera([(1, (0.9, -3.4, 1.55), (0.0, 0.2, 1.2)), (LEN[name], (0.55, -2.5, 1.45), (0.0, 0.2, 1.25))], 35)
    if name == 's2':
        (cx, cy), _ = bedroom(True)
        e = elif_((-0.35, 1.2, 0), PI / 2)
        e.cradle(1); e.cradle(8)
        b, *_ = baby((0, 0, 0))
        b.rotation_euler = (0, 0, PI / 2)
        key(b, 1, loc=(-0.05, 1.2, 1.27)); key(b, 8, loc=(-0.05, 1.2, 1.27)); key(b, 30, loc=(0.75, 1.2, 0.72))
        key(e.waist, 8, rot=(0, 0, 0)); key(e.waist, 26, rot=(0.55, 0, 0)); key(e.waist, 36, rot=(0, 0, 0))
        e.pose_arms(26, sl=(-1.4, 0, -0.2), sr=(-1.4, 0, 0.2), el=(-0.2, 0, 0), er=(-0.2, 0, 0))
        e.rest(38)
        key(e.root, 36, rot=(0, 0, PI / 2)); key(e.root, 44, rot=(0, 0, -PI / 2 + 0.3))
        key(e.root, 40, loc=(-0.35, 1.2, 0))
        for hp in (e.hipL, e.hipR): key(hp, 1, rot=(0, 0, 0)); key(hp, 42, rot=(0, 0, 0))
        for i, f in enumerate(range(44, 81, 4)):
            t = (f - 44) / 36
            key(e.root, f, loc=(-0.35 - 1.3 * t, 1.2 - 1.6 * t, 0.04 * (i % 2)))
            sw = 0.35 if i % 2 == 0 else -0.35
            key(e.hipL, f, rot=(sw, 0, 0)); key(e.hipR, f, rot=(-sw, 0, 0))
        e.pose_arms(46, sl=(-0.5, 0, -0.5), sr=(-0.5, 0, 0.5), el=(-1.2, 0, 0), er=(-1.2, 0, 0))
        camera([(1, (0.5, -2.2, 1.6), (0.2, 1.1, 0.95)), (40, (0.3, -2.4, 1.6), (0.0, 1.0, 0.95)), (LEN[name], (-0.4, -2.6, 1.6), (-1.3, 0.2, 1.0))], 32)
    if name == 's3':
        bedroom(True)
        e = elif_((-2.05, -0.15, 0), -PI / 2 + 0.25)
        e.pose_arms(1, sr=(-0.2, 0, 0.1), sl=(-1.2, 0, -0.3), el=(-0.3, 0, 0))
        key(e.head, 1, rot=(0, 0, 0)); key(e.head, 33, rot=(0, 0, 0))
        key(e.root, 33, rot=(0, 0, -PI / 2 + 0.25)); key(e.root, 39, rot=(0, 0, 0.55)); key(e.head, 39, rot=(-0.12, 0, 0.1))
        key(e.mouth, 33, scale=(0.045, 0.01, 0.012)); key(e.mouth, 37, scale=(0.035, 0.012, 0.04))
        key(e.waist, 33, rot=(0, 0, 0)); key(e.waist, 36, rot=(-0.08, 0, 0))
        cam = camera([(1, (-0.3, -2.6, 1.55), (-2.0, -0.3, 1.2)), (33, (-0.55, -2.3, 1.5), (-2.0, -0.3, 1.25))], 35)
        for f in range(34, 55, 2):
            j = 0.035 if f % 4 == 0 else -0.035
            key(cam, f, loc=(-0.55 + j, -2.3, 1.5 + j))
    if name == 's4':
        _, hands = bedroom(True)
        e = elif_((0.2, 0.6, 0), 0.0)
        e.cradle(1)
        baby((0, -0.32, 0.42), e.waist)
        rock(e, LEN[name], 0.18, period=8)
        hr, mn = hands
        key(hr, 1, rot=(0, -2 / 12 * 2 * PI, 0)); key(hr, 38, rot=(0, -6 / 12 * 2 * PI, 0))
        key(mn, 1, rot=(0, 0, 0)); key(mn, 38, rot=(0, -8 * PI, 0))
        for o in (hr, mn):
            for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, 'fcurves') else []:
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        camera([(1, (0.9, -0.2, 2.1), (0.9, 1.94, 2.2)), (38, (0.9, 0.3, 2.15), (0.9, 1.94, 2.25))], 30)
    if name in ('s5', 's6'):
        livingroom()
        e = elif_((-0.45, 0.62, -0.36), 0.35); sit(e)
        z = zeynep((0.5, 0.62, -0.36), -0.5); sit(z)
        key(e.waist, 1, rot=(0.18, 0, 0)); key(e.head, 1, rot=(0.25, 0, 0))
        e.pose_arms(1, sl=(-0.6, 0, -0.2), sr=(-0.6, 0, 0.2), el=(-0.9, 0, 0.3), er=(-0.9, 0, -0.3))
        z.pose_arms(1, sl=(-0.5, 0, -0.1), sr=(-0.5, 0, 0.1), el=(-0.8, 0, 0.2), er=(-0.8, 0, -0.2))
        key(z.head, 1, rot=(0.1, 0.12, 0))
        if name == 's5':
            for f, a in ((14, -1.3), (24, -0.9), (34, -1.4), (46, -0.7), (60, -1.2), (72, -0.6)):
                key(e.shR, f, rot=(a, 0, 0.3)); key(e.elR, f, rot=(-0.6, 0, -0.4))
                key(e.head, f, rot=(0.1 if a < -1 else 0.3, 0, -0.25))
            key(e.mouth, 1, scale=(0.045, 0.01, 0.012))
            for f in range(10, 76, 6):
                key(e.mouth, f, scale=(0.04, 0.012, 0.03 if (f // 6) % 2 else 0.012))
            key(z.head, 40, rot=(0.15, 0.25, 0)); key(z.head, 60, rot=(0.12, 0.2, 0))
            camera([(1, (0.0, -3.4, 1.25), (0.0, 0.7, 0.75)), (LEN[name], (-0.15, -2.7, 1.2), (-0.1, 0.7, 0.78))], 35)
        else:
            ph = phone(None, (0.42, 0.35, 0.62), IMG_NEXT)
            ph.rotation_euler = (0.3, 0, -0.4); ph.scale = (1.5, 1.5, 1.5)
            key(ph, 12, loc=(0.42, 0.35, 0.62), rot=(1.2, 0, -0.4)); key(ph, 34, loc=(0.12, 0.25, 1.05), rot=(0.0, 0, -0.55)); key(ph, 91, loc=(0.1, 0.25, 1.07), rot=(0.0, 0, -0.6))
            key(z.shR, 12, rot=(-0.5, 0, 0.1)); key(z.shR, 34, rot=(-1.25, 0, -0.55)); key(z.shR, 91, rot=(-1.25, 0, -0.6))
            key(z.elR, 12, rot=(-0.8, 0, -0.2)); key(z.elR, 34, rot=(-0.35, 0, 0.2))
            key(z.head, 1, rot=(0.1, 0.12, 0)); key(z.head, 30, rot=(0.0, 0.0, 0.3))
            key(e.head, 30, rot=(0.25, 0, 0)); key(e.head, 44, rot=(0.15, 0, -0.55)); key(e.waist, 44, rot=(0.08, 0, -0.15))
            for f in range(48, 90, 8):
                key(z.mouth, f, scale=(0.045, 0.012, 0.03)); key(z.mouth, f + 4, scale=(0.05, 0.01, 0.014))
            camera([(1, (0.6, -2.9, 1.3), (0.15, 0.7, 0.85)), (34, (0.5, -2.2, 1.25), (0.0, 0.5, 0.95)), (LEN[name], (0.35, -1.9, 1.2), (-0.05, 0.45, 1.0))], 35)
    if name == 's7':
        livingroom()
        ph = phone(None, (0, 0, 1.0), IMG_NEXT, IMG_TRAIN, swap_frame=56)
        ph.rotation_euler = (0, 0, 0)
        hand = mat('elifskin', SKIN, 0.5, sss=0.15)
        sphere((0.0, 0.035, 0.84), (0.085, 0.04, 0.07), hand)
        capsule((-0.088, 0.0, 0.85), (-0.085, -0.012, 0.93), 0.016, hand)
        capsule((0.03, 0.06, 0.80), (0.10, 0.10, 0.50), 0.06, mat('zeynepshirt', (0.98, 0.78, 0.35), 0.8))
        cam = camera([(1, (0.07, -0.85, 1.06), (0, 0, 0.98)), (55, (0.04, -0.72, 1.03), (0, 0, 0.99)), (56, (-0.05, -0.82, 1.05), (0, 0, 0.99)), (LEN[name], (-0.03, -0.70, 1.02), (0, 0, 1.0))], 40)
        cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 0.78; cam.data.dof.aperture_fstop = 2.0
    if name == 's8':
        bedroom(True)
        bed = mat('bed', (0.95, 0.95, 0.98), 0.9)
        box((-1.0, 0.0, 0.25), (1.3, 2.1, 0.5), mat('bedframe', (0.80, 0.62, 0.45), 0.6), 0.05)
        box((-1.0, 0.0, 0.55), (1.2, 2.0, 0.15), bed, 0.06)
        box((-1.0, 0.82, 0.68), (0.8, 0.3, 0.14), bed, 0.07)
        e = elif_((-1.0, -0.98, 0.70), 0, tired=False)
        e.root.rotation_euler = (-PI / 2, 0, 0)
        e.rest(1)
        light('POINT', (0.85, 0.9, 1.5), 25, (1.0, 0.8, 0.6), 0.4)
        key(e.mouth, 1, scale=(0.06, 0.012, 0.012))
        for eye in [o for o in bpy.data.objects if o.name.startswith('Sphere') and o.parent == e.head]:
            pass
        box((-1.0, -0.25, 0.72), (1.25, 1.4, 0.12), mat('blanket', (0.75, 0.60, 0.85), 0.9), 0.06)
        b, bh, bm, eyes = baby((0.82, 1.2, 0.69))
        b.rotation_euler = (0, 0, 0)
        for f in range(1, 51, 6):
            k = 1 + 0.03 * math.sin(f / 6 * PI)
            key(b, f, scale=(k, k, k))
        camera([(1, (1.0, 0.55, 1.55), (1.0, 1.2, 0.68)), (18, (0.75, 0.3, 1.8), (0.6, 1.1, 0.7)), (LEN[name], (0.4, -2.3, 2.1), (-0.3, 0.6, 0.75))], 32)
    return s

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    name, mode = argv[0], argv[1]
    s = build(name)
    out = f'/home/claude/film/frames/{name}/'
    os.makedirs(out, exist_ok=True)
    if mode == 'still':
        for f in map(int, argv[2].split(',')):
            s.frame_set(f); s.render.filepath = f'/home/claude/film/stills/{name}_{f:03d}.png'
            bpy.ops.render.render(write_still=True)
    else:
        a, b = (int(x) for x in argv[2].split('-')) if len(argv) > 2 else (1, LEN[name])
        for f in range(a, b + 1):
            fp = out + f'{f:04d}.png'
            if os.path.exists(fp): continue
            s.frame_set(f); s.render.filepath = fp + '.tmp.png'
            bpy.ops.render.render(write_still=True)
            os.replace(fp + '.tmp.png', fp)
            print('done', name, f, flush=True)
