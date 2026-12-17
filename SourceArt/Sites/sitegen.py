# Full-scale themed backdrops for the construction sites (run inside Blender, headless is fine).
# One mesh per site variant: everything around the 40 x 40 m build plot (streets, buildings,
# trees, props, skyline). Units: metres, plot centred on the origin, +Z up. Materials are flat
# colours / emissive; their specs go to <name>_materials.json so Unreal can rebuild them.
# Run: blender -b --factory-startup --python run_sites.py -- <district> <variant> [--preview]
import bpy, math, random, json, os
from contextlib import contextmanager
from mathutils import Matrix, Vector

OUT = 'G:/Overbuild/Overbuilder/SourceArt/Sites/'
P = 20.0          # plot half-size (m); the plot itself is the BP_Ground in Unreal
GZ = -0.03        # backdrop ground height (just under the plot floor)
TAU = 2 * math.pi


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [round(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4, 5) for v in c]


class Kit:
    """Accumulates geometry per material under a transform stack."""

    def __init__(self, name, seed):
        self.name = name
        self.M = Matrix.Identity(4)
        self.geo = {}
        self.specs = {}
        self.rng = random.Random(seed)

    # ---------- materials
    def mat(self, name, color, rough=0.8, metal=0.0, emit=None, strength=0.0):
        if name not in self.specs:
            self.specs[name] = {'color': lin(color), 'rough': rough, 'metal': metal,
                                'emit': lin(emit) if emit else [0, 0, 0], 'strength': strength}
        return name

    # ---------- transforms
    @contextmanager
    def at(self, x=0.0, y=0.0, z=0.0, rz=0.0, ry=0.0, rx=0.0, s=None):
        old = self.M
        m = old @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') \
            @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Rotation(math.radians(rx), 4, 'X')
        if s is not None:
            sx, sy, sz = s if isinstance(s, (tuple, list)) else (s, s, s)
            m = m @ Matrix.Diagonal(Vector((sx, sy, sz, 1.0)))
        self.M = m
        try:
            yield
        finally:
            self.M = old

    @contextmanager
    def atm(self, mtx):
        old = self.M
        self.M = old @ mtx
        try:
            yield
        finally:
            self.M = old

    # Street strip: anything whose centre falls in this world box is dropped (the themed street on the
    # street side is built there instead, with clearing switched off). (x0, x1, y0, y1, zmax), metres.
    clear = None
    clearing = True

    def add(self, m, verts, faces, smooth=None):
        M = self.M
        pts = [M @ Vector(p) for p in verts]
        if self.clear and self.clearing and pts:
            c = sum(pts, Vector()) / len(pts)
            x0, x1, y0, y1, zmax = self.clear
            if x0 <= c.x <= x1 and y0 <= c.y <= y1 and c.z <= zmax:
                return
        g = self.geo.setdefault(m, [[], [], []])
        o = len(g[0])
        g[0].extend(tuple(p) for p in pts)
        g[1].extend(tuple(i + o for i in f) for f in faces)
        g[2].extend(smooth if smooth else [False] * len(faces))

    # ---------- primitives (all base-centred, local Z up)
    def box(self, m, x, y, z, sx, sy, sz, rz=0.0, top=None):
        tx, ty = top if top else (sx, sy)
        a, b, c, d = sx / 2, sy / 2, tx / 2, ty / 2
        v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-c, -d, sz), (c, -d, sz), (c, d, sz), (-c, d, sz)]
        f = [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        if c * d > 0:
            f.append((4, 5, 6, 7))
        with self.at(x, y, z, rz):
            self.add(m, v, f)

    def cyl(self, m, x, y, z, r, h, n=16, r2=None, rz=0.0, ry=0.0, rx=0.0, caps=True, smooth=True, a0=0.0):
        r2 = r if r2 is None else r2
        ang = [a0 + TAU * i / n for i in range(n)]
        v = [(r * math.cos(a), r * math.sin(a), 0) for a in ang] + [(r2 * math.cos(a), r2 * math.sin(a), h) for a in ang]
        f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        sm = [smooth] * n
        if caps:
            if r > 0:
                f.append(tuple(range(n - 1, -1, -1))); sm.append(False)
            if r2 > 0:
                f.append(tuple(range(n, 2 * n))); sm.append(False)
        with self.at(x, y, z, rz, ry, rx):
            self.add(m, v, f, sm)

    def sphere(self, m, x, y, z, r, nu=12, nv=8, sc=(1, 1, 1), hemi=False):
        tmax = math.pi / 2 if hemi else math.pi
        v = [(0, 0, 1)]
        ks = range(1, nv + 1) if hemi else range(1, nv)
        for k in ks:
            t = tmax * k / nv
            for i in range(nu):
                a = TAU * i / nu
                v.append((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
        nr = len(ks)
        f = []
        for i in range(nu):
            f.append((0, 1 + i, 1 + (i + 1) % nu))
        for k in range(nr - 1):
            b0, b1 = 1 + k * nu, 1 + (k + 1) * nu
            for i in range(nu):
                j = (i + 1) % nu
                f.append((b0 + i, b1 + i, b1 + j, b0 + j))
        last = 1 + (nr - 1) * nu
        if hemi:
            f.append(tuple(last + i for i in range(nu - 1, -1, -1)))
        else:
            v.append((0, 0, -1))
            bot = len(v) - 1
            for i in range(nu):
                f.append((bot, last + (i + 1) % nu, last + i))
        sm = [True] * len(f)
        if hemi:
            sm[-1] = False
        with self.at(x, y, z, s=(r * sc[0], r * sc[1], r * sc[2])):
            self.add(m, v, f, sm)

    def quad(self, m, pts):
        self.add(m, pts, [tuple(range(len(pts)))])

    def tube(self, m, p0, p1, r, n=6, caps=False):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        L = d.length
        if L < 1e-5:
            return
        q = d.normalized().to_track_quat('Z', 'Y')
        with self.atm(Matrix.Translation(p0) @ q.to_matrix().to_4x4()):
            self.cyl(m, 0, 0, 0, r, L, n=n, caps=caps)

    def frame(self, m, r_in, r_out, z=0.0):
        """Flat square ring between two squares centred on the origin."""
        ci = [(-r_in, -r_in), (r_in, -r_in), (r_in, r_in), (-r_in, r_in)]
        co = [(-r_out, -r_out), (r_out, -r_out), (r_out, r_out), (-r_out, r_out)]
        for i in range(4):
            j = (i + 1) % 4
            self.quad(m, [(ci[i][0], ci[i][1], z), (co[i][0], co[i][1], z), (co[j][0], co[j][1], z), (ci[j][0], ci[j][1], z)])

    def string_lights(self, m_wire, m_bulb, p0, p1, sag, n, r_bulb=0.11):
        p0, p1 = Vector(p0), Vector(p1)
        pts = []
        for i in range(n + 1):
            t = i / n
            p = p0.lerp(p1, t)
            p.z -= sag * 4 * t * (1 - t)
            pts.append(p)
        for a, b in zip(pts, pts[1:]):
            self.tube(m_wire, a, b, 0.015, n=4)
        for p in pts[1:-1]:
            self.sphere(m_bulb, p.x, p.y, p.z - r_bulb, r_bulb, nu=6, nv=4)

    # ---------- export
    def to_object(self):
        me = bpy.data.meshes.new(self.name)
        verts, faces, smooth, mat_idx = [], [], [], []
        names = sorted(self.geo)
        for mi, n in enumerate(names):
            v, f, s = self.geo[n]
            o = len(verts)
            verts.extend(v)
            faces.extend(tuple(i + o for i in ff) for ff in f)
            smooth.extend(s)
            mat_idx.extend([mi] * len(f))
        me.from_pydata(verts, [], faces)
        me.validate(clean_customdata=False)
        for n in names:
            me.materials.append(blender_mat(n, self.specs[n]))
        me.polygons.foreach_set('material_index', mat_idx[:len(me.polygons)])
        me.polygons.foreach_set('use_smooth', smooth[:len(me.polygons)])
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def blender_mat(name, s):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = tuple(s['color']) + (1,)
    b.inputs['Roughness'].default_value = s['rough']
    b.inputs['Metallic'].default_value = s['metal']
    if s['strength'] > 0:
        b.inputs['Emission Color'].default_value = tuple(s['emit']) + (1,)
        b.inputs['Emission Strength'].default_value = s['strength'] * 0.6
    return m


# =====================================================================================
# shared building helpers (building local frame: front faces -Y, base centred at origin)
# =====================================================================================
def windows(k, w, d, h, pick, fh=3.2, ww=1.2, wh=1.6, step=3.0, sill=0.9, depth=0.1, f0=1, sides=(0, 1, 2, 3),
            frame=None, margin=1.0):
    nf = int((h - 0.6) // fh)
    for s in sides:
        fw, D = (w, d) if s % 2 == 0 else (d, w)
        n = int((fw - 2 * margin) // step)
        if n < 1:
            continue
        u0 = -(n - 1) * step / 2
        with k.at(rz=90 * s):
            for f in range(f0, nf):
                for c in range(n):
                    m = pick(f, c, s)
                    if not m:
                        continue
                    u = u0 + c * step
                    k.box(m, u, -D / 2 - depth / 2 + 0.02, f * fh + sill, ww, depth, wh)
                    if frame:
                        k.box(frame, u, -D / 2 - 0.06, f * fh + sill - 0.12, ww + 0.3, 0.14, 0.12)


def around(k, fn):
    """Call fn(side) inside each side frame: local x runs along the side, local -Y points away from
    the plot (outwards), so a building placed at y = -dist with rz = 180 faces the plot."""
    for side in range(4):
        with k.at(rz=90 * side):
            fn(side)


def lots(k, lo, hi, wmin, wmax, gap=0.6):
    """Split [lo, hi] into random widths -> list of (centre, width)."""
    out, u = [], lo
    while u < hi - wmin:
        w = min(k.rng.uniform(wmin, wmax), hi - u)
        out.append((u + w / 2, w))
        u += w + gap
    return out


def ground(k, m, r=420.0):
    k.quad(m, [(-r, -r, GZ), (r, -r, GZ), (r, r, GZ), (-r, r, GZ)])


def street_ring(k, m_road, m_walk, m_curb, m_line, r_road_in, r_road_out, r_walk_out, dash=True):
    k.frame(m_walk, P, r_road_in, GZ + 0.12)
    k.frame(m_road, r_road_in, r_road_out, GZ + 0.01)
    k.frame(m_walk, r_road_out, r_walk_out, GZ + 0.12)
    # curbs (sides of the raised pavements)
    for r in (r_road_in, r_road_out):
        for side in range(4):
            with k.at(rz=90 * side):
                k.box(m_curb, 0, -r, GZ, 2 * r + 0.2, 0.2, 0.15)
    if dash:
        mid = (r_road_in + r_road_out) / 2
        def lane(side):
            u = -mid + 2
            while u < mid - 2:
                k.box(m_line, u, -mid, GZ + 0.01, 2.0, 0.15, 0.02)
                u += 4.5
        around(k, lane)


def car(k, x, y, rz, body, glass, tyre, light=None):
    with k.at(x, y, 0, rz):
        k.box(body, 0, 0, 0.3, 4.2, 1.8, 0.65)
        k.box(body, -0.2, 0, 0.95, 2.3, 1.6, 0.55, top=(1.8, 1.45))
        k.box(glass, -0.2, 0, 1.0, 2.35, 1.62, 0.42, top=(1.85, 1.47))
        for sx in (-1.35, 1.35):
            for sy in (-0.85, 0.85):
                k.cyl(tyre, sx, sy, 0.34, 0.34, 0.25, n=10, rx=90, smooth=True)
        if light:
            for sy in (-0.6, 0.6):
                k.box(light, 2.1, sy, 0.6, 0.06, 0.35, 0.14)


def pine(k, x, y, h, leaf, trunk, n=4):
    k.cyl(trunk, x, y, GZ, 0.12 + h * 0.012, h * 0.35, n=6)
    r = h * 0.23
    for i in range(n):
        z = h * (0.18 + 0.2 * i)
        k.cyl(leaf, x, y, z, r * (1 - 0.2 * i), h * 0.36, n=8, r2=0.0, smooth=False)


def round_tree(k, x, y, h, leaf, trunk):
    k.cyl(trunk, x, y, GZ, 0.12 + h * 0.015, h * 0.55, n=6)
    r = h * 0.3
    k.sphere(leaf, x, y, h * 0.62, r, nu=9, nv=6, sc=(1, 1, 0.85))
    k.sphere(leaf, x + r * 0.5, y + r * 0.2, h * 0.5, r * 0.7, nu=8, nv=5)
    k.sphere(leaf, x - r * 0.45, y - r * 0.3, h * 0.52, r * 0.65, nu=8, nv=5)


def lamp_post(k, x, y, post, glow, h=4.5, rz=0.0, arm=True):
    k.cyl(post, x, y, GZ, 0.08, h, n=8)
    k.cyl(post, x, y, GZ, 0.16, 0.5, n=8)
    if arm:
        with k.at(x, y, 0, rz):
            k.box(post, 0.5, 0, h - 0.1, 1.0, 0.08, 0.08)
            k.box(post, 0.95, 0, h - 0.35, 0.45, 0.3, 0.25, top=(0.2, 0.2))
            k.box(glow, 0.95, 0, h - 0.4, 0.36, 0.22, 0.06)
    else:
        k.sphere(glow, x, y, h + 0.25, 0.28, nu=10, nv=7)


def skyline(k, mats, glow, r0, r1, n, hmin, hmax, wmin=14, wmax=30, lit=0.0):
    """Tall far-away blocks on a ring (cheap silhouettes, optional lit windows)."""
    for i in range(n):
        a = k.rng.uniform(0, TAU)
        r = k.rng.uniform(r0, r1)
        x, y = r * math.cos(a), r * math.sin(a)
        w, d, h = k.rng.uniform(wmin, wmax), k.rng.uniform(wmin, wmax), k.rng.uniform(hmin, hmax)
        m = k.rng.choice(mats)
        with k.at(x, y, 0, math.degrees(a) + 90):
            k.box(m, 0, 0, GZ, w, d, h)
            if lit > 0:
                windows(k, w, d, h, lambda f, c, s: glow if k.rng.random() < lit else None,
                        fh=4.0, ww=1.6, wh=1.2, step=4.0, sides=(0, 1, 3), margin=2.0)


# =====================================================================================
# THE CITY  - a sunny modern downtown block
# =====================================================================================
def build_city(k, variant):
    g = k.mat('City_Grass', '#5f8a3e', 0.95)
    road = k.mat('City_Asphalt', '#3a3c40', 0.9)
    walk = k.mat('City_Sidewalk', '#b7b2a8', 0.85)
    curb = k.mat('City_Curb', '#8e8b85', 0.85)
    paint = k.mat('City_Paint', '#f0efe9', 0.6)
    glass = k.mat('City_Glass', '#2a3644', 0.08, 0.5)
    glass_lit = k.mat('City_GlassLit', '#ffe2a8', 0.3, 0.0, '#ffd28a', 3.0)
    trim = k.mat('City_Trim', '#f4f1ea', 0.6)
    roof = k.mat('City_Roof', '#4a4b50', 0.85)
    tower_glass = k.mat('City_TowerGlass', '#7ea3c4', 0.1, 0.7)
    tower_frame = k.mat('City_TowerFrame', '#d6d9de', 0.4, 0.6)
    leaf = k.mat('City_Leaves', '#4f8c3a', 0.9)
    trunk = k.mat('City_Trunk', '#5b3d2a', 0.9)
    post = k.mat('City_LampPost', '#2b2e33', 0.5, 0.6)
    glow = k.mat('City_LampGlow', '#fff1cf', 0.4, 0.0, '#ffe2a3', 8.0)
    fence = k.mat('City_Barrier', '#f07a1a', 0.6)
    fence_w = k.mat('City_BarrierWhite', '#f5f3ee', 0.6)
    tyre = k.mat('City_Tyre', '#1b1b1d', 0.8)
    awn = [k.mat('City_AwningRed', '#c8423a', 0.8), k.mat('City_AwningGreen', '#2f7d5b', 0.8),
           k.mat('City_AwningBlue', '#2f5e9a', 0.8), k.mat('City_AwningYellow', '#e0a92a', 0.8)]
    walls = [k.mat('City_Wall%d' % i, c, 0.85) for i, c in enumerate(
        ['#d9c7a7', '#c9714d', '#e5ddd0', '#9db4c6', '#b9a184', '#e4b39b', '#8fa88f', '#cfcac0'])]
    bodies = [k.mat('City_Car%d' % i, c, 0.35, 0.4) for i, c in enumerate(['#c0392b', '#2e6fb5', '#f2f2f0', '#2c2c30', '#e6b229'])]
    rng = k.rng

    ground(k, g)
    street_ring(k, road, walk, curb, paint, 22.0, 31.0, 35.0)
    # zebra crossings in the middle of each side
    def zebra(side):
        for i in range(7):
            k.box(paint, -4.5 + i * 1.5, -26.5, GZ + 0.01, 0.8, 8.4, 0.02)
    around(k, zebra)
    # construction barriers around the plot (orange / white panels)
    def barriers(side):
        u = -P + 1.2
        while u < P - 1.0:
            if not (side == 0 and abs(u) < 3):     # entrance gap facing south
                k.box(fence if int(u) % 4 < 2 else fence_w, u, -P - 0.6, GZ + 0.12, 1.9, 0.3, 1.0, top=(1.9, 0.18))
            u += 2.0
    around(k, barriers)

    def city_building(x, y, w, d, h, wall, shop=True):
        fh = 3.3
        with k.at(x, y, 0, 180):
            k.box(wall, 0, 0, GZ, w, d, h)
            k.box(trim, 0, 0, h, w + 0.5, d + 0.5, 0.35)
            k.box(roof, 0, 0, h + 0.35, w - 0.6, d - 0.6, 0.15)
            for i in range(int(h // fh)):
                k.box(trim, 0, -d / 2 - 0.05, i * fh + fh - 0.25, w + 0.12, 0.12, 0.18)
            lit = 0.12 if variant == 1 else 0.45
            windows(k, w, d, h, lambda f, c, s: glass_lit if rng.random() < lit else glass, fh=fh, f0=1,
                    sides=(0, 1, 3), frame=trim)
            if shop:
                n = max(1, int(w // 6))
                for i in range(n):
                    u = -w / 2 + (i + 0.5) * w / n
                    k.box(glass_lit if variant == 2 else glass, u, -d / 2 - 0.04, 0.3, w / n - 1.4, 0.1, 2.3)
                    k.box(rng.choice(awn), u, -d / 2 - 0.8, 2.85, w / n - 1.0, 1.6, 0.12, top=(w / n - 1.0, 1.4))
            # rooftop bits
            if rng.random() < 0.6:
                k.cyl(roof, rng.uniform(-w / 4, w / 4), rng.uniform(-d / 4, d / 4), h + 0.5, 1.2, 2.4, n=10)
            if rng.random() < 0.5:
                k.box(trim, rng.uniform(-w / 4, w / 4), 0, h + 0.5, 2.5, 1.6, 1.3)

    def glass_tower(x, y, w, d, h):
        with k.at(x, y, 0, 180):
            k.box(tower_frame, 0, 0, GZ, w + 1, d + 1, 5.0)
            k.box(tower_glass, 0, 0, 5.0, w, d, h - 5)
            for z in range(8, int(h), 4):
                k.box(tower_frame, 0, 0, z, w + 0.2, d + 0.2, 0.35)
            for s in (-1, 1):
                for t in (-1, 1):
                    k.box(tower_frame, s * w / 2, t * d / 2, 5, 0.6, 0.6, h - 5)
            k.box(tower_frame, 0, 0, h, w * 0.7, d * 0.7, 4.0)
            k.cyl(tower_frame, 0, 0, h + 4, 0.25, 12, n=6)

    def side(s):
        # front row facing the plot
        for u, w in lots(k, -34, 34, 9, 15, 0.0):
            d = rng.uniform(12, 16)
            h = rng.choice([3, 4, 5, 6, 7]) * 3.3 + 0.6
            city_building(u, -(35.5 + d / 2), w, d, h, rng.choice(walls))
        # second row, taller
        for u, w in lots(k, -58, 58, 14, 22, 2.0):
            d = rng.uniform(14, 20)
            if rng.random() < 0.3:
                glass_tower(u, -(62 + d / 2), w * 0.8, d, rng.uniform(55, 95))
            else:
                city_building(u, -(58 + d / 2), w, d, rng.choice([8, 10, 12]) * 3.3, rng.choice(walls), shop=False)
        # trees + street lamps on the outer pavement
        u = -30
        while u <= 30:
            if abs(u) > 6:
                round_tree(k, u, -33.3, rng.uniform(6, 8), leaf, trunk)
            u += 10
        for u in (-25, -5, 15):
            lamp_post(k, u, -32.6, post, glow, h=6.5, rz=90)
        # parked cars on the outer lane
        for u in (-18, -11, 11, 22):
            if rng.random() < 0.75:
                car(k, u + rng.uniform(-1, 1), -29.8, 0, rng.choice(bodies), glass, tyre)
    around(k, side)
    # corners: small parks with a big tree or a tower
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i, (sx, sy) in enumerate(corners):
        cx, cy = sx * 43, sy * 43
        k.box(g, cx, cy, GZ, 15, 15, 0.14)
        if (i + variant) % 2 == 0:
            glass_tower(cx, cy, 12, 12, rng.uniform(70, 110))
        else:
            for t in range(4):
                round_tree(k, cx + rng.uniform(-5, 5), cy + rng.uniform(-5, 5), rng.uniform(7, 11), leaf, trunk)
    skyline(k, [tower_glass, walls[2], walls[3], roof], glass_lit, 110, 260, 70, 40, 160, lit=0.0)


DISTRICTS = {'city': build_city}


STREET_SIDE = 1   # around() side index of the street: Blender +X = Unreal +X (only Y is mirrored on import)


def build(district, variant):
    k = Kit('SM_Site_%s_%d' % (district.capitalize(), variant), seed=sum(map(ord, district)) * 100 + variant)
    k.clear = (P - 0.6, P + 16.5, -170.0, 170.0, 70.0)
    DISTRICTS[district](k, variant)
    k.clearing = False
    with k.at(rz=90 * STREET_SIDE):
        STREETS[district](k, variant)
    return k
