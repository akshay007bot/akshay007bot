"""VOM 'Museum of Small Failures' gallery renders (Blender / Cycles, CPU).

Every exhibit is built procedurally: no stock images, no AI.
Usage: /opt/creator/bvenv/bin/python gallery.py <shot> [--preview] [--samples N]
Shots: pad belt wiper battery tyre cap key cover
Writes renders/<shot>.png (1080x1350, 16-bit).
"""
import math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'renders'); os.makedirs(OUT, exist_ok=True)
SHOT = sys.argv[1]
PREVIEW = '--preview' in sys.argv
SAMPLES = int(sys.argv[sys.argv.index('--samples') + 1]) if '--samples' in sys.argv else (24 if PREVIEW else 160)
rng = random.Random(7)


# ---------------------------------------------------------------- materials
def mat(name, base, rough, metal=0.0, bump=0.0, scale=400.0, coat=0.0, spec=0.5, var=0.0, rings=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (base, base, base, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Specular IOR Level'].default_value = spec
    if coat:
        p.inputs['Coat Weight'].default_value = coat
        p.inputs['Coat Roughness'].default_value = 0.08
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = 8
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump
        b.inputs['Distance'].default_value = 0.0005
        nt.links.new(n.outputs['Fac'], b.inputs['Height'])
        nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
        # roughness variation reads as wear
        r = nt.nodes.new('ShaderNodeMapRange')
        r.inputs['To Min'].default_value = max(0, rough - 0.15); r.inputs['To Max'].default_value = min(1, rough + 0.15)
        nt.links.new(n.outputs['Fac'], r.inputs['Value']); nt.links.new(r.outputs['Result'], p.inputs['Roughness'])
        if rings:   # concentric scoring, as a disc leaves on a pad
            tc = nt.nodes.new('ShaderNodeTexCoord')
            wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.inputs['Scale'].default_value = rings
            wv.inputs['Distortion'].default_value = 2.0; wv.inputs['Detail'].default_value = 6
            nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
            mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'
            mx.inputs[1].default_value = 0.6; nt.links.new(wv.outputs['Fac'], mx.inputs[0]); nt.links.new(n.outputs['Fac'], mx.inputs[2])
            nt.links.new(mx.outputs['Value'], b.inputs['Height'])
    if var:     # grime / heat discolouration
        g = nt.nodes.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = 35; g.inputs['Detail'].default_value = 10
        cr = nt.nodes.new('ShaderNodeValToRGB')
        cr.color_ramp.elements[0].color = (base * (1 - var), base * (1 - var), base * (1 - var), 1)
        cr.color_ramp.elements[1].color = (min(1, base * (1 + var * 0.6)),) * 3 + (1,)
        cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.65
        nt.links.new(g.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], p.inputs['Base Color'])
    return m


def obj_from(name, verts, faces, material, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    return o


def bevel(o, w=0.0015, seg=3):
    m = o.modifiers.new('bevel', 'BEVEL'); m.width = w; m.segments = seg
    m.limit_method = 'ANGLE'; m.harden_normals = True
    return o


def subsurf(o, lv=1):
    m = o.modifiers.new('sub', 'SUBSURF'); m.levels = lv; m.render_levels = lv
    return o


def slab(name, outline, t, material, top_z=None):
    """Extrude a 2D outline (N,2) by thickness t along +z. top_z(x, y) can vary the top height."""
    n = len(outline); v = []
    for x, y in outline: v.append((x, y, 0))
    for x, y in outline: v.append((x, y, top_z(x, y) if top_z else t))
    f = [list(range(n))[::-1], list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n; f.append([i, j, n + j, n + i])
    return obj_from(name, v, f, material, smooth=True)


def grid_surface(name, P, material, wrap_u=True, wrap_v=True):
    """P: (U, V, 3) grid of points -> quad mesh."""
    U, V = P.shape[:2]; verts = P.reshape(-1, 3); faces = []
    for i in range(U if wrap_u else U - 1):
        for j in range(V if wrap_v else V - 1):
            a = i * V + j; b = ((i + 1) % U) * V + j; c = ((i + 1) % U) * V + (j + 1) % V; d = i * V + (j + 1) % V
            faces.append([a, b, c, d])
    return obj_from(name, verts, faces, material)


def cyl(name, r, h, material, loc=(0, 0, 0), rot=(0, 0, 0), verts=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth = True
    return bevel(o, min(r, h) * 0.12, 3)


def box(name, size, material, loc=(0, 0, 0), rot=(0, 0, 0), bw=0.002):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(material)
    bpy.ops.object.transform_apply(scale=True)
    for p in o.data.polygons: p.use_smooth = True
    return bevel(o, bw, 4)


def parent_all(objs, name='exhibit'):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e)
    for o in objs: o.parent = e
    return e


# ---------------------------------------------------------------- the room
def room(plinths, cam_loc, target, lens=70, fstop=4.0, ev=0.0):
    """plinths: list of (x, y, w, d, h, material, spot_energy)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 8
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1350
    sc.render.resolution_percentage = 40 if PREVIEW else 100
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '16'
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = ev
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.0

    floor_m = mat('floor', 0.02, 0.22, bump=0.15, scale=60)
    wall_m = mat('wall', 0.035, 0.95)
    bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(floor_m)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 3.2, 0), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(wall_m)

    for (x, y, pw, pd, ph, pm, energy) in plinths:
        box('plinth', (pw, pd, ph), pm, loc=(x, y, ph / 2), bw=0.004)
        L = bpy.data.lights.new('spot', 'SPOT'); L.energy = energy
        L.spot_size = 2 * math.atan(pw * 0.62 / 2.0); L.spot_blend = 0.75; L.shadow_soft_size = 0.06
        lo = bpy.data.objects.new('spot', L); bpy.context.collection.objects.link(lo)
        lo.location = (x + 0.25, y - 0.32, ph + 2.0)
        aim(lo, Vector((x, y, ph + 0.05)))
        # faint rim from behind so dark objects separate from the dark room
        A = bpy.data.lights.new('rim', 'AREA'); A.energy = energy * 0.06; A.size = 0.8
        ao = bpy.data.objects.new('rim', A); bpy.context.collection.objects.link(ao)
        ao.location = (x - 0.6, y + 1.1, ph + 0.9); aim(ao, Vector((x, y, ph + 0.05)))

    cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.sensor_width = 36
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    co = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(co)
    co.location = cam_loc; aim(co, Vector(target)); cd.dof.focus_distance = (Vector(cam_loc) - Vector(target)).length
    sc.camera = co
    return sc


def aim(o, target):
    d = target - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


# ---------------------------------------------------------------- exhibits
M = {}
def mats():
    M['steel'] = mat('steel', 0.42, 0.38, metal=1, bump=0.35, scale=900, var=0.3, rings=220)
    M['friction'] = mat('friction', 0.07, 0.9, bump=1.5, scale=1500, var=0.7, rings=300)
    M['rubber'] = mat('rubber', 0.022, 0.55, bump=0.3, scale=800, var=0.5)
    M['plastic'] = mat('plastic', 0.02, 0.42, bump=0.1, scale=300, var=0.5)
    M['lead'] = mat('lead', 0.5, 0.55, metal=1, bump=0.5, scale=600, var=0.6)
    M['crust'] = mat('crust', 0.82, 1.0, bump=2.0, scale=2500, spec=0.2)
    M['sludge'] = mat('sludge', 0.008, 0.1, coat=1.0)
    M['chrome'] = mat('chrome', 0.85, 0.12, metal=1)
    M['piano'] = mat('piano', 0.012, 0.18, coat=1.0)
    M['satin'] = mat('satin', 0.05, 0.4)
    M['plinth_w'] = mat('plinth_w', 0.5, 0.75, bump=0.05, scale=40, var=0.06)
    M['plinth_b'] = mat('plinth_b', 0.018, 0.3)
    M['copper'] = mat('copper', 0.6, 0.35, metal=1)


def brake_pad():
    a = math.radians(34); R1, R2 = 0.105, 0.175
    out = [(R2 * math.sin(t), R2 * math.cos(t)) for t in np.linspace(-a, a, 40)]
    ear = math.radians(39.5)
    out += [(0.155 * math.sin(a), 0.155 * math.cos(a)), (0.155 * math.sin(ear), 0.155 * math.cos(ear)),
            (0.125 * math.sin(ear), 0.125 * math.cos(ear)), (0.125 * math.sin(a), 0.125 * math.cos(a))]
    out += [(R1 * math.sin(t), R1 * math.cos(t)) for t in np.linspace(a, -a, 40)]
    out += [(-0.125 * math.sin(a), 0.125 * math.cos(a)), (-0.125 * math.sin(ear), 0.125 * math.cos(ear)),
            (-0.155 * math.sin(ear), 0.155 * math.cos(ear)), (-0.155 * math.sin(a), 0.155 * math.cos(a))]
    plate = bevel(slab('plate', out, 0.0055, M['steel']), 0.0009, 3)
    objs = [plate]
    # friction material, worn to almost nothing; one end down to the plate
    fa = math.radians(29)
    for lo, hi in ((-fa * 0.62, -0.012), (0.012, fa)):
        o2 = [(0.168 * math.sin(t), 0.168 * math.cos(t)) for t in np.linspace(lo, hi, 30)]
        o2 += [(0.112 * math.sin(t), 0.112 * math.cos(t)) for t in np.linspace(hi, lo, 30)]
        def top(x, y, fa=fa):
            th = math.atan2(x, y); f = (th + fa) / (2 * fa)
            return 0.0055 + 0.0032 * (1 - f) ** 1.6 + 0.0002
        fr = slab('friction', o2, 0.009, M['friction'], top_z=top); fr.location.z = 0.0
        objs.append(bevel(fr, 0.0006, 2))
    e = parent_all(objs, 'pad')
    for o in objs: o.location.y -= 0.14     # centre the arc on the origin
    return e


def timing_belt():
    L, R, W = 0.22, 0.085, 0.025
    per = 2 * L + 2 * math.pi * R
    S = np.arange(0, per, 0.0005)
    def path(s):
        s = s % per
        if s < L: return np.array([-L / 2 + s, -R]), np.array([0, -1.0])
        s -= L
        if s < math.pi * R:
            t = -math.pi / 2 + s / R; return np.array([L / 2 + R * math.cos(t), R * math.sin(t)]), np.array([math.cos(t), math.sin(t)])
        s -= math.pi * R
        if s < L: return np.array([L / 2 - s, R]), np.array([0, 1.0])
        s -= L; t = math.pi / 2 + s / R
        return np.array([-L / 2 + R * math.cos(t), R * math.sin(t)]), np.array([math.cos(t), math.sin(t)])
    cracks = [(per * f, rng.uniform(0.25, 1.0), rng.uniform(0, 0.4)) for f in np.linspace(0.02, 0.24, 11)]
    cracks += [(per * 0.53 + per * f, rng.uniform(0.3, 1.0), rng.uniform(0, 0.3)) for f in np.linspace(0.0, 0.12, 6)]
    Z = np.linspace(0, W, 12)
    rows = []
    for s in S:
        p, n = path(s)
        # relax the loop so it does not look machine-perfect
        p = p + n * 0.006 * math.sin(2 * math.pi * s / per * 3 + 0.7)
        fr = (s / 0.0095) % 1.0
        tooth = 0.003 * np.clip(min((fr - 0.12) / 0.08, (0.62 - fr) / 0.08), 0, 1)
        prof = []
        for z in Z:                      # outer (back) face, bottom -> top
            d = 0.0023
            for cs, cl, c0 in cracks:
                if abs(s - cs) < 0.0009 and c0 * W <= z <= (c0 + cl) * W: d -= 0.0019
            prof.append((*(p + n * d), z))
        for z in Z[::-1]:                # inner face with teeth, top -> bottom
            prof.append((*(p - n * (0.0022 + tooth)), z))
        rows.append(prof)
    P = np.array(rows)
    o = grid_surface('belt', P, M['rubber'])
    return parent_all([o], 'belt')


def wiper():
    X = np.linspace(-0.27, 0.27, 270)
    arch = lambda x: 0.018 * (1 - (x / 0.27) ** 2)
    body = [(-0.0045, 0.0), (0.0045, 0.0), (0.0048, 0.006), (0.002, 0.0165), (-0.0035, 0.012), (-0.0095, 0.0065)]
    lip = [(-0.0011, -0.009), (0.0011, -0.009), (0.0016, 0.0005), (-0.0016, 0.0005)]
    def sweep(name, prof, material, xs, warp=None):
        P = []
        for x in xs:
            ring = []
            for y, z in prof:
                dy, dz = warp(x, y, z) if warp else (0, 0)
                ring.append((x, y + dy, z + arch(x) + dz))
            P.append(ring)
        P = np.array(P); o = grid_surface(name, P, material, wrap_u=False, wrap_v=True)
        # caps
        me = o.data; bm = bmesh.new(); bm.from_mesh(me)
        bm.verts.ensure_lookup_table(); k = len(prof)
        bm.faces.new([bm.verts[i] for i in range(k)][::-1]); bm.faces.new([bm.verts[len(xs) * k - k + i] for i in range(k)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        return o
    objs = [sweep('beam', body, M['plastic'], X)]
    # the rubber: intact on most of the length, split and peeling between x=0.02 and 0.17
    objs.append(sweep('lip_a', lip, M['rubber'], X[X < 0.018]))
    def peel(x, y, z):
        f = np.clip((x - 0.024) / 0.15, 0, 1); c = math.sin(math.pi * f) ** 0.8
        return (-0.013 * c, -0.010 * c * (1 if z < -0.004 else 0.4))
    objs.append(sweep('lip_b', lip, M['rubber'], X[(X > 0.024) & (X < 0.2)], warp=peel))
    objs.append(sweep('lip_c', lip, M['rubber'], X[X > 0.2]))
    objs.append(box('clip', (0.04, 0.016, 0.016), M['satin'], loc=(0, 0, 0.022), bw=0.003))
    objs.append(box('clip2', (0.022, 0.011, 0.01), M['steel'], loc=(0, 0, 0.032), bw=0.002))
    return parent_all(objs, 'wiper')


def battery():
    objs = [box('case', (0.24, 0.17, 0.16), M['plastic'], loc=(0, 0, 0.08), bw=0.006),
            box('lid', (0.244, 0.174, 0.022), M['plastic'], loc=(0, 0, 0.171), bw=0.004),
            box('lid2', (0.18, 0.11, 0.008), M['satin'], loc=(0.0, 0.01, 0.185), bw=0.003)]
    for i in range(7):  # moulded ribs on the case front
        objs.append(box('rib', (0.006, 0.004, 0.12), M['plastic'], loc=(-0.09 + i * 0.03, -0.086, 0.075), bw=0.0015))
    for sx, sign in ((-0.088, '+'), (0.088, '-')):
        objs.append(box('pad', (0.045, 0.045, 0.006), M['plastic'], loc=(sx, -0.045, 0.185), bw=0.002))
        objs.append(cyl('post', 0.0085, 0.02, M['lead'], loc=(sx, -0.045, 0.197)))
        objs.append(cyl('clamp', 0.0155, 0.014, M['lead'], loc=(sx, -0.045, 0.199)))
        objs.append(box('tab', (0.014, 0.04, 0.01), M['lead'], loc=(sx, -0.017, 0.198), bw=0.002))
        objs.append(cyl('bolt', 0.0042, 0.04, M['steel'], loc=(sx, -0.03, 0.199), rot=(0, math.pi / 2, 0), verts=6))
        cu = bpy.data.curves.new('sym', 'FONT'); cu.body = sign; cu.size = 0.034; cu.extrude = 0.0008
        cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
        t = bpy.data.objects.new('sym', cu); bpy.context.collection.objects.link(t)
        t.location = (sx, -0.0, 0.1895); t.data.materials.append(M['satin']); objs.append(t)
        objs.append(cyl('cable', 0.0095, 0.11, M['rubber'], loc=(sx, 0.05, 0.2), rot=(math.pi / 2, 0, 0)))
        objs.append(cyl('copper', 0.007, 0.002, M['copper'], loc=(sx, 0.1055, 0.2), rot=(math.pi / 2, 0, 0), verts=24))
    # corrosion: a crusty white bloom on the positive terminal, spilling onto the lid
    mb = bpy.data.metaballs.new('crust'); mb.resolution = 0.0016; mb.render_resolution = 0.0011; mb.threshold = 0.6
    for _ in range(320):
        ang = rng.uniform(0, 2 * math.pi); r = abs(rng.gauss(0, 0.02)) + 0.006
        z = 0.19 + rng.uniform(0.0, 0.03) * math.exp(-r / 0.03)
        el = mb.elements.new(); el.co = (-0.088 + r * math.cos(ang), -0.045 + r * math.sin(ang), z)
        el.radius = rng.uniform(0.004, 0.011) * (1.25 if r < 0.022 else 0.75)
    for _ in range(40):
        el = mb.elements.new(); el.co = (-0.11 + rng.uniform(-0.02, 0.045), -0.045 + rng.uniform(-0.02, 0.06), 0.1885)
        el.radius = rng.uniform(0.002, 0.005)
    mo = bpy.data.objects.new('crust', mb); bpy.context.collection.objects.link(mo); mb.materials.append(M['crust'])
    objs.append(mo)
    return parent_all(objs, 'battery')


def tyre():
    ctrl = [(0.205, 0.093), (0.212, 0.103), (0.24, 0.109), (0.275, 0.108), (0.305, 0.102), (0.322, 0.094), (0.331, 0.084), (0.336, 0.07)]
    # dense outer profile from bead (+z) over the tread to bead (-z)
    def interp(pts, n):
        pts = np.array(pts); seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        s = np.linspace(0, seg[-1], n); return np.c_[np.interp(s, seg, pts[:, 0]), np.interp(s, seg, pts[:, 1])]
    side = interp(ctrl, 34)
    tread = np.c_[np.full(70, 0.337), np.linspace(0.068, -0.068, 70)]
    outer = np.r_[side, tread, side[::-1] * [1, -1]]
    # inner surface: offset along the 2D normal
    t = np.gradient(outer, axis=0); nrm = np.c_[t[:, 1], -t[:, 0]]; nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    if np.mean(nrm[34:104, 0]) < 0: nrm = -nrm
    inner = (outer - nrm * 0.013)[::-1]
    prof = np.r_[outer, inner]
    N = 720; th = np.linspace(0, 2 * math.pi, N, endpoint=False)
    P = np.zeros((N, len(prof), 3)); th0 = math.radians(58)
    for i, a in enumerate(th):
        r = prof[:, 0].copy(); z = prof[:, 1].copy()
        k = np.arange(len(prof)); on_tread = (k >= 34) & (k < 104)
        az = np.abs(z)
        g = on_tread & ((np.abs(az - 0.022) < 0.0045) | (np.abs(az - 0.052) < 0.004))
        blk = ((a * 64 / (2 * math.pi) + az * 9) % 1.0) < 0.22
        r = np.where(g, r - 0.008, r)
        r = np.where(on_tread & blk & (az > 0.03), r - 0.006, r)
        r = np.where(on_tread & (((a * 128 / (2 * math.pi)) % 1.0) < 0.12) & (az < 0.04), r - 0.003, r)
        # the bulge: on the +z sidewall
        d = (a - th0 + math.pi) % (2 * math.pi) - math.pi
        bump = 0.034 * math.exp(-(d / 0.16) ** 2) * np.exp(-((r - 0.275) / 0.034) ** 2)
        z = np.where(z > 0.05, z + bump, z)
        # a raised ring on both sidewalls
        z = np.where((np.abs(r - 0.25) < 0.002) & (np.abs(z) > 0.09), z + np.sign(z) * 0.0012, z)
        P[i, :, 0] = r * math.cos(a); P[i, :, 1] = r * math.sin(a); P[i, :, 2] = z
    o = grid_surface('tyre', P, M['rubber'])
    return parent_all([o], 'tyre')


def oil_cap():
    objs = []
    objs.append(cyl('top', 0.036, 0.013, M['plastic'], loc=(0, 0, 0.0065), verts=96))
    for i in range(30):
        a = 2 * math.pi * i / 30
        objs.append(box('grip', (0.0045, 0.006, 0.012), M['plastic'], loc=(0.036 * math.cos(a), 0.036 * math.sin(a), 0.0065), rot=(0, 0, a), bw=0.0012))
    objs.append(cyl('flange', 0.039, 0.0025, M['plastic'], loc=(0, 0, -0.00125), verts=96))
    objs.append(cyl('seal', 0.031, 0.003, M['rubber'], loc=(0, 0, -0.004), verts=96))
    # hollow neck: outer and inner wall
    zs = np.linspace(-0.026, -0.0055, 40); a = np.linspace(0, 2 * math.pi, 96, endpoint=False)
    def wall(r0, thread):
        P = np.zeros((len(a), len(zs), 3))
        for i, aa in enumerate(a):
            rr = r0 + (thread * np.clip(np.sin(2 * math.pi * (zs / 0.0045 + aa / (2 * math.pi))), 0, 1) if thread else 0)
            P[i, :, 0] = rr * math.cos(aa); P[i, :, 1] = rr * math.sin(aa); P[i, :, 2] = zs
        return P
    Po = wall(0.025, 0.0014); Pi = wall(0.0215, 0)[:, ::-1]
    P = np.concatenate([Po, Pi], axis=1)
    objs.append(grid_surface('neck', P, M['plastic']))
    objs.append(cyl('floor', 0.0218, 0.002, M['plastic'], loc=(0, 0, -0.0055), verts=64))
    # sludge: fills the neck, crowns over the rim and runs down the side
    mb = bpy.data.metaballs.new('sludge'); mb.resolution = 0.0016; mb.render_resolution = 0.001; mb.threshold = 0.6
    for _ in range(110):
        ang = rng.uniform(0, 2 * math.pi); r = math.sqrt(rng.uniform(0, 1)) * 0.022
        el = mb.elements.new(); el.co = (r * math.cos(ang), r * math.sin(ang), rng.uniform(-0.02, -0.033) - 0.004 * (1 - r / 0.022))
        el.radius = rng.uniform(0.004, 0.008)
    for k in range(5):   # drips running down the outside of the neck
        ang = rng.uniform(0, 2 * math.pi); ln = rng.uniform(0.006, 0.019)
        for zz in np.linspace(-0.028, -0.028 + ln, 8):
            el = mb.elements.new(); el.co = (0.0265 * math.cos(ang), 0.0265 * math.sin(ang), zz)
            el.radius = 0.0036
    mo = bpy.data.objects.new('sludge', mb); bpy.context.collection.objects.link(mo); mb.materials.append(M['sludge'])
    objs.append(mo)
    return parent_all(objs, 'cap')


def key_fob():
    objs = [box('fob', (0.074, 0.036, 0.0145), M['piano'], bw=0.0068),
            box('band', (0.0745, 0.0365, 0.0026), M['chrome'], bw=0.0012)]
    for i, x in enumerate((-0.016, 0.0, 0.016)):
        objs.append(box('btn', (0.011, 0.016, 0.0018), M['satin'], loc=(x, 0, 0.0072), bw=0.0008))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0115, minor_radius=0.0016, location=(-0.046, 0, 0), major_segments=64, minor_segments=16)
    t = bpy.context.object; t.data.materials.append(M['chrome']); [setattr(p, 'use_smooth', True) for p in t.data.polygons]
    objs.append(t)
    return parent_all(objs, 'key')


# ---------------------------------------------------------------- shots
def single(build, pw, ph, plinth='plinth_w', place=(0, 0, 0), rot=(0, 0, 0), elev=20, fill=1.3, tgt_dz=0.05,
           lens=85, fstop=4.0, energy=220, ev=0.0, target=None, shift=-0.05):
    d = fill * pw * lens / 28.8
    cam = (d * 0.12, -d * math.cos(math.radians(elev)), ph + tgt_dz + d * math.sin(math.radians(elev)))
    sc = room([(0, 0, pw, pw, ph, None, energy)], cam, (0, 0, ph + tgt_dz), lens=lens, fstop=fstop, ev=ev)
    sc.camera.data.shift_y = shift
    mats(); bpy.data.objects['plinth'].data.materials[0] = M[plinth]
    e = build(); e.location = (place[0], place[1], ph + place[2]); e.rotation_euler = Euler(rot)
    if target is not None:
        co = sc.camera; aim(co, Vector(target)); co.data.dof.focus_distance = (co.location - Vector(target)).length
    return sc


def shot(name):
    if name == 'pad':
        sc = single(brake_pad, 0.3, 1.05, place=(0, 0.0, 0.054), rot=(math.radians(90), 0, math.radians(-24)),
                    elev=14, fill=0.9, tgt_dz=0.045, lens=100, fstop=2.8)
    elif name == 'belt':
        sc = single(timing_belt, 0.46, 1.0, rot=(0, 0, math.radians(-12)), elev=30, fill=1.05, tgt_dz=0.012, lens=70, fstop=3.2)
    elif name == 'wiper':
        sc = single(wiper, 0.62, 1.0, place=(0, 0, 0.0095), rot=(math.radians(-90), 0, math.radians(-14)),
                    elev=32, fill=1.12, tgt_dz=0.01, lens=85, fstop=4.0, shift=0.0)
    elif name == 'battery':
        sc = single(battery, 0.4, 0.95, rot=(0, 0, math.radians(-26)), elev=24, fill=1.3, tgt_dz=0.11, lens=70, fstop=3.2, shift=0.02)
    elif name == 'tyre':
        sc = single(tyre, 0.62, 0.7, place=(0, 0, 0.337), rot=(math.radians(90), 0, math.radians(-30)),
                    elev=8, fill=1.45, tgt_dz=0.36, lens=70, fstop=4.0, energy=420)
    elif name == 'cap':
        sc = single(oil_cap, 0.22, 1.05, place=(0, 0, 0.0131), rot=(math.radians(180), 0, 0),
                    elev=38, fill=1.0, tgt_dz=0.02, lens=100, fstop=2.8, energy=160)
    elif name == 'key':
        sc = single(key_fob, 0.24, 1.0, plinth='plinth_b', place=(0, 0, 0.0073), rot=(0, 0, math.radians(-28)),
                    elev=30, fill=1.05, tgt_dz=0.004, lens=100, fstop=2.8, energy=260, ev=0.3, shift=0.16)
    elif name == 'cover':
        sc = room([(0.0, 0.0, 0.45, 0.45, 1.0, None, 260), (0.95, 1.25, 0.45, 0.45, 1.0, None, 260),
                   (1.9, 2.5, 0.6, 0.6, 0.7, None, 420)], (-0.35, -1.9, 1.42), (0.6, 0.9, 1.05), lens=40, fstop=5.6)
        mats()
        for o in bpy.data.objects:
            if o.name.startswith('plinth'): o.data.materials[0] = M['plinth_w']
        b = battery(); b.location = (0, 0, 1.0); b.rotation_euler = (0, 0, math.radians(-30))
        p = brake_pad(); p.location = (0.95, 1.25, 1.0); p.rotation_euler = (math.radians(90), 0, math.radians(-30))
        t = tyre(); t.location = (1.9, 2.5, 0.7 + 0.337); t.rotation_euler = (math.radians(90), 0, math.radians(-40))
    sc.render.filepath = os.path.join(OUT, name + ('_prev' if PREVIEW else '') + '.png')
    bpy.ops.render.render(write_still=True)
    print('wrote', sc.render.filepath)


shot(SHOT)
