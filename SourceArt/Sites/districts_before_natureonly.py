# District builders for sitegen.py (exec'd into the same namespace after sitegen.py).
# Forest hamlet, steampunk Foundry, cyberpunk Neon District, Mirage City night carnival.


def arch_window(k, m_glow, m_frame, u, y, z, ww, wh, depth=0.12, bars=None):
    """Window with a round top, on a facade whose outer plane is at y (front = -Y)."""
    k.box(m_glow, u, y - depth / 2 + 0.03, z, ww, depth, wh)
    k.cyl(m_glow, u, y + 0.03, z + wh, ww / 2, depth, n=14, rx=90)
    k.cyl(m_frame, u, y + 0.06, z + wh, ww / 2 + 0.25, depth * 0.7, n=14, rx=90)
    if bars:
        k.box(bars, u, y - depth - 0.02, z, 0.07, 0.05, wh + ww / 2)
        for t in (0.33, 0.66):
            k.box(bars, u, y - depth - 0.02, z + wh * t, ww, 0.05, 0.07)


def scatter(k, n, rmin, rmax, fn, keep=lambda x, y: True, tries=20):
    done = 0
    for _ in range(n * tries):
        if done >= n:
            break
        a = k.rng.uniform(0, TAU)
        r = math.sqrt(k.rng.uniform(rmin * rmin, rmax * rmax))
        x, y = r * math.cos(a), r * math.sin(a)
        if max(abs(x), abs(y)) < rmin or not keep(x, y):
            continue
        fn(x, y)
        done += 1


def ribbon(k, m, points, hw, z):
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        d = Vector((x1 - x0, y1 - y0, 0))
        n = Vector((-d.y, d.x, 0)).normalized() * hw
        k.quad(m, [(x0 + n.x, y0 + n.y, z), (x0 - n.x, y0 - n.y, z), (x1 - n.x, y1 - n.y, z), (x1 + n.x, y1 + n.y, z)])


# =====================================================================================
# THE FOREST - a clearing in the woods with a little storybook hamlet
# =====================================================================================
def build_forest(k, variant):
    grass = k.mat('Forest_Grass', '#5a8a37', 0.95)
    grass2 = k.mat('Forest_GrassDark', '#4a772d', 0.95)
    dirt = k.mat('Forest_Dirt', '#8a6a45', 0.95)
    pl = [k.mat('Forest_Pine', '#2e5a36', 0.9), k.mat('Forest_Pine2', '#3a6b3c', 0.9)]
    if variant == 2:
        bl = [k.mat('Forest_LeafAmber', '#d08a2e', 0.9), k.mat('Forest_LeafRust', '#b5532a', 0.9),
              k.mat('Forest_LeafGold', '#e0b23a', 0.9)]
    else:
        bl = [k.mat('Forest_Leaf', '#5f9a43', 0.9), k.mat('Forest_Leaf2', '#7fae4a', 0.9)]
    trunk = k.mat('Forest_Trunk', '#5a3d28', 0.9)
    rock = k.mat('Forest_Rock', '#8a8a86', 0.9)
    stone = k.mat('Forest_Stone', '#9b958a', 0.9)
    plaster = k.mat('Forest_Plaster', '#efe4cc', 0.9)
    timber = k.mat('Forest_Timber', '#5a3a24', 0.85)
    roofs = [k.mat('Forest_RoofRed', '#b6463a', 0.8), k.mat('Forest_RoofTeal', '#2f7f86', 0.8),
             k.mat('Forest_RoofPlum', '#6a4fa0', 0.8)]
    lit = k.mat('Forest_WindowLit', '#ffd48a', 0.4, 0.0, '#ffc46b', 6.0)
    door = k.mat('Forest_Door', '#7a4a2a', 0.8)
    cap = k.mat('Forest_MushCap', '#c8372d', 0.6)
    dots = k.mat('Forest_MushDots', '#f3efe3', 0.7)
    stem = k.mat('Forest_MushStem', '#efe6d2', 0.8)
    wood = k.mat('Forest_Fence', '#7a5536', 0.9)
    lantern = k.mat('Forest_Lantern', '#ffd27a', 0.4, 0.0, '#ffb54d', 10.0)
    iron = k.mat('Forest_Iron', '#2b2724', 0.6, 0.5)
    hill = k.mat('Forest_Hill', '#3f6a35', 0.95)
    mount = k.mat('Forest_Mountain', '#6c7a8c', 0.95)
    snow = k.mat('Forest_Snow', '#f1f4f7', 0.8)
    flowers = [k.mat('Forest_FlowerY', '#f3d34a', 0.8), k.mat('Forest_FlowerW', '#f6f1ea', 0.8),
               k.mat('Forest_FlowerP', '#c86fc0', 0.8)]
    sail = k.mat('Forest_Sail', '#efe2c4', 0.9)
    rng = k.rng

    ground(k, grass)
    k.frame(dirt, P, 24.0, GZ + 0.01)
    south = [(0, -23)] + [(6 * math.sin(i * 0.5), -23 - i * 8) for i in range(1, 16)]
    west = [(-23, 2)] + [(-23 - i * 7, 2 + 5 * math.sin(i * 0.6)) for i in range(1, 9)]
    ribbon(k, dirt, south, 2.0, GZ + 0.01)
    ribbon(k, dirt, west, 1.6, GZ + 0.01)

    def on_path(x, y):
        return (y < -20 and abs(x - 6 * math.sin((-23 - y) / 16)) < 4.5) or (x < -20 and abs(y - 2) < 9)

    # post-and-rail fence around the clearing
    def fence(side):
        u = -P - 1
        while u <= P + 1:
            if not (side == 0 and abs(u) < 2.5):
                k.box(wood, u, -P - 1.0, GZ, 0.18, 0.18, 1.2)
                if u + 2.5 <= P + 1 and not (side == 0 and -5 < u < 2.5):
                    for z in (0.45, 0.95):
                        k.box(wood, u + 1.25, -P - 1.0, GZ + z, 2.5, 0.08, 0.12)
            u += 2.5
    around(k, fence)
    # lanterns along the paths
    for pts in (south, west):
        for (x0, y0), (x1, y1) in list(zip(pts, pts[1:]))[::2]:
            d = Vector((x1 - x0, y1 - y0, 0)).normalized()
            n = Vector((-d.y, d.x, 0)) * 2.6
            for sgn in (-1, 1):
                x, y = x0 + n.x * sgn, y0 + n.y * sgn
                k.cyl(iron, x, y, GZ, 0.06, 2.2, n=6)
                k.box(iron, x, y, 2.2, 0.32, 0.32, 0.06)
                k.box(lantern, x, y, 2.26, 0.24, 0.24, 0.34)
                k.box(iron, x, y, 2.6, 0.34, 0.34, 0.18, top=(0.02, 0.02))

    def cottage(x, y, rz, w, d, h, roof, tall=False):
        with k.at(x, y, 0, rz):
            k.box(stone, 0, 0, GZ, w + 0.3, d + 0.3, 0.9)
            k.box(plaster, 0, 0, 0.87, w, d, h)
            h2 = h
            if tall:
                k.box(plaster, 0, 0, 0.87 + h, w - 0.4, d - 0.4, h * 0.8)
                h2 = h * 1.8
            for u in (-w / 2 + 0.1, w / 2 - 0.1, 0):
                k.box(timber, u, -d / 2 - 0.05, 0.9, 0.2, 0.1, h2)
            for z in (0.9, 0.87 + h - 0.15):
                k.box(timber, 0, -d / 2 - 0.05, z, w, 0.1, 0.2)
            k.box(timber, -w / 4, -d / 2 - 0.07, 1.3, 0.12, 0.1, h - 0.6)
            k.box(roof, 0, 0, 0.87 + h2, w + 0.9, d + 1.2, d * 0.75, top=(w + 0.9, 0.05))
            k.box(stone, w * 0.28, d * 0.15, 0.87 + h2, 0.8, 0.8, d * 0.75 + 1.2)
            k.box(door, -w / 4 - 0.9, -d / 2 - 0.06, 0.9, 1.0, 0.12, 2.0)
            k.cyl(lit, w / 5, -d / 2 + 0.05, 0.9 + h * 0.55, 0.45, 0.12, n=14, rx=90)
            k.cyl(timber, w / 5, -d / 2 + 0.08, 0.9 + h * 0.55, 0.55, 0.1, n=14, rx=90)
            if tall:
                k.cyl(lit, 0, -d / 2 + 0.25, 0.87 + h + h * 0.45, 0.4, 0.12, n=14, rx=90)
            k.box(lit, w / 2 + 0.05, 0, 0.9 + h * 0.35, 0.1, 0.9, 1.1)

    def facing(x, y):
        return math.degrees(math.atan2(-y, -x)) + 90   # local -Y (front) toward the plot centre

    homes = [(-34, 18, 7, 6, 3.4, 0, True), (30, 30, 6, 5, 3.0, 1, False), (36, -8, 8, 6, 3.4, 2, False),
             (-30, -32, 6, 5, 3.0, 1, True)]
    if variant == 2:
        homes = [(-36, -14, 7, 6, 3.4, 2, True), (-28, 32, 6, 5, 3.0, 0, False), (33, 26, 8, 6, 3.2, 1, True),
                 (34, -30, 6, 5, 3.0, 0, False)]
    for x, y, w, d, h, r, tall in homes:
        cottage(x, y, facing(x, y) + 180, w, d, h, roofs[r], tall)
    home_xy = [(hh[0], hh[1]) for hh in homes]

    # windmill
    wx, wy = (-78, 8) if variant == 1 else (60, 52)
    k.cyl(stone, wx, wy, GZ, 4.2, 14, n=12, r2=3.0, smooth=False)
    k.cyl(roofs[0], wx, wy, 14, 3.4, 4.0, n=12, r2=0.0, smooth=False)
    k.box(door, wx, wy, GZ, 9.0, 0.1, 0.1)
    with k.at(wx, wy, 12.5, facing(wx, wy) + 180):
        k.cyl(timber, 0, -2.6, 0, 0.35, 1.6, n=8, rx=90)
        for i in range(4):
            with k.at(0, -4.0, 0, 0, 45 + 90 * i, 0):
                k.box(timber, 0, 0, 0, 0.25, 0.2, 11.0)
                k.box(sail, 0.75, 0.05, 2.0, 1.3, 0.06, 8.6)
        k.cyl(lit, 0, -3.2 - 0.05, -6.0, 0.5, 0.12, n=12, rx=90)

    def clear(x, y):
        if on_path(x, y):
            return False
        for hx, hy in home_xy + [(wx, wy)]:
            if (x - hx) ** 2 + (y - hy) ** 2 < 70:
                return False
        return True

    def tree(x, y):
        if rng.random() < 0.6:
            pine(k, x, y, rng.uniform(9, 22), rng.choice(pl), trunk)
        else:
            round_tree(k, x, y, rng.uniform(7, 13), rng.choice(bl), trunk)
    scatter(k, 520, 27, 170, tree, keep=clear)
    scatter(k, 60, 23, 90, lambda x, y: k.sphere(rock, x, y, GZ, rng.uniform(0.5, 1.6), nu=7, nv=5, sc=(1.3, 1.0, 0.55)),
            keep=clear)

    def flower_patch(x, y):
        for _ in range(5):
            k.sphere(rng.choice(flowers), x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6), 0.12, 0.1, nu=5, nv=3)
    scatter(k, 90, 22, 60, flower_patch, keep=clear)
    scatter(k, 50, 22.5, 45, lambda x, y: k.box(grass2, x, y, GZ, rng.uniform(2, 6), rng.uniform(2, 6), 0.04,
                                                rz=rng.uniform(0, 90)), keep=clear)

    def mushroom(x, y, s):
        k.cyl(stem, x, y, GZ, 0.12 * s, 0.5 * s, n=8)
        k.sphere(cap, x, y, 0.45 * s, 0.35 * s, nu=10, nv=4, hemi=True, sc=(1, 1, 0.7))
        for i in range(4):
            a = TAU * i / 4 + 0.4
            k.sphere(dots, x + math.cos(a) * 0.22 * s, y + math.sin(a) * 0.22 * s, 0.6 * s, 0.05 * s, nu=5, nv=3)

    def mush_cluster(x, y):
        for _ in range(3):
            mushroom(x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), rng.uniform(0.7, 2.2))
    scatter(k, 18, 22.5, 34, mush_cluster, keep=clear)
    # rolling hills and snowy peaks far away
    for i in range(14):
        a = TAU * i / 14 + rng.uniform(-0.1, 0.1)
        r = rng.uniform(230, 300)
        k.sphere(hill, r * math.cos(a), r * math.sin(a), -20, rng.uniform(60, 110), nu=14, nv=7, sc=(1.4, 1.0, 0.45))
    for i in range(7):
        a = TAU * i / 7 + rng.uniform(-0.2, 0.2) + 0.3
        r = rng.uniform(380, 420)
        x, y, hh = r * math.cos(a), r * math.sin(a), rng.uniform(110, 170)
        rb = rng.uniform(90, 130)
        k.cyl(mount, x, y, -5, rb, hh, n=9, r2=0.0, smooth=False, a0=0.3)
        k.cyl(snow, x, y, hh * 0.7 - 5, rb * 0.3 + 0.5, hh * 0.3 + 0.5, n=9, r2=0.0, smooth=False, a0=0.3)


# =====================================================================================
# THE FOUNDRY - steampunk industrial quarter
# =====================================================================================
def build_steam(k, variant):
    cob = k.mat('Steam_Cobble', '#4a443e', 0.9)
    yard = k.mat('Steam_Paving', '#6e665c', 0.9)
    curb = k.mat('Steam_Curb', '#3c3733', 0.9)
    brick = k.mat('Steam_Brick', '#8b3f2c', 0.9)
    brick2 = k.mat('Steam_BrickDark', '#5e2a1f', 0.9)
    brick3 = k.mat('Steam_BrickSoot', '#4a2a22', 0.95)
    slate = k.mat('Steam_Slate', '#3a3d44', 0.8)
    iron = k.mat('Steam_Iron', '#2d2f33', 0.5, 0.7)
    copper = k.mat('Steam_Copper', '#b8722c', 0.35, 0.9)
    verd = k.mat('Steam_Verdigris', '#4f8f7e', 0.6, 0.3)
    brass = k.mat('Steam_Brass', '#c9a14a', 0.3, 0.9)
    glow = k.mat('Steam_WindowGlow', '#ffb052', 0.4, 0.0, '#ff9a3c', 6.0)
    roofglass = k.mat('Steam_RoofGlass', '#ffcf8a', 0.3, 0.0, '#ffb35a', 3.0)
    sleeper = k.mat('Steam_Sleeper', '#4a3524', 0.9)
    rail = k.mat('Steam_Rail', '#8a8d92', 0.3, 1.0)
    canvas = k.mat('Steam_Canvas', '#c9b48c', 0.85)
    band = k.mat('Steam_Leather', '#6b4a2b', 0.8)
    clock = k.mat('Steam_ClockFace', '#f3e7c9', 0.5, 0.0, '#ffe7b0', 2.5)
    lamp = k.mat('Steam_GasLamp', '#ffd48a', 0.4, 0.0, '#ffb54d', 10.0)
    hazard = k.mat('Steam_Hazard', '#e0a020', 0.6)
    wood = k.mat('Steam_Barrel', '#6b4a2b', 0.8)
    rng = k.rng

    ground(k, cob)
    k.frame(yard, P, 22.0, GZ + 0.1)
    k.frame(yard, 31.0, 35.0, GZ + 0.1)

    def curbs(side):
        for r in (22.0, 31.0):
            k.box(curb, 0, -r, GZ, 2 * r + 0.2, 0.25, 0.14)
    around(k, curbs)

    def railing(side):
        u = -P - 0.5
        while u <= P + 0.5:
            if not (side == 0 and abs(u) < 2.6):
                k.box(iron, u, -P - 0.8, GZ + 0.1, 0.16, 0.16, 1.3)
                k.sphere(brass, u, -P - 0.8, 1.5, 0.12, nu=8, nv=5)
                if u + 2 <= P + 0.5 and not (side == 0 and -4.6 < u < 2.6):
                    for z in (0.25, 1.15):
                        k.box(iron, u + 1, -P - 0.8, GZ + z, 2.0, 0.06, 0.06)
                    for t in range(1, 8):
                        k.box(iron, u + t * 0.25, -P - 0.8, GZ + 0.25, 0.04, 0.04, 0.95)
            u += 2.0
    around(k, railing)

    # railway along the north road
    with k.at(rz=180):
        for i in range(-180, 181):
            k.box(sleeper, i * 0.8, -26.5, GZ, 0.25, 2.6, 0.12)
        for o in (-0.72, 0.72):
            k.box(rail, 0, -26.5 + o, GZ + 0.12, 290, 0.08, 0.14)

    def gear(x, y, z, r):
        with k.at(x, y, z, 0, 0, 90):
            k.cyl(brass, 0, 0, 0, r, 0.4, n=24)
            for i in range(16):
                with k.at(0, 0, 0, 360 * i / 16):
                    k.box(brass, r + 0.25, 0, 0, 0.6, 0.55, 0.4)
            k.cyl(iron, 0, 0, -0.1, r * 0.25, 0.6, n=12)
            k.cyl(iron, 0, 0, 0.4, r * 0.75, 0.08, n=24)

    def factory(x, y, w, d, h, wall):
        with k.at(x, y, 0, 180):
            k.box(wall, 0, 0, GZ, w, d, h)
            k.box(brick2, 0, 0, GZ, w + 0.4, d + 0.4, 1.0)
            k.box(brick2, 0, 0, h - 0.6, w + 0.5, d + 0.5, 0.6)
            n = max(2, int(w // 4))
            for i in range(n + 1):
                k.box(brick2, -w / 2 + i * w / n, -d / 2 - 0.15, GZ, 0.6, 0.3, h - 0.6)
            for i in range(n):
                u = -w / 2 + (i + 0.5) * w / n
                arch_window(k, glow, brick2, u, -d / 2, 1.6, w / n - 1.8, h * 0.42, bars=iron)
            teeth = max(2, int(w // 5))
            t = 3.2
            b = d / 2
            for i in range(teeth):
                x0 = -w / 2 + i * w / teeth
                x1 = x0 + w / teeth
                v = [(x0, -b, h), (x1, -b, h), (x1, b, h), (x0, b, h), (x1, -b, h + t), (x1, b, h + t)]
                k.add(slate, v, [(0, 4, 5, 3), (0, 1, 4), (3, 5, 2)])
                k.add(roofglass, v, [(1, 2, 5, 4)])
            if rng.random() < 0.7 and w > 12:
                gear(rng.uniform(-w / 4, w / 4), -d / 2 - 0.4, h - 3.6, rng.uniform(2.0, 2.8))
            k.cyl(copper, -w / 2, -d / 2 - 0.9, h * 0.72, 0.35, w, n=10, ry=90)
            for i in range(int(w // 3)):
                k.cyl(brass, -w / 2 + i * 3 + 1.5, -d / 2 - 0.9, h * 0.72, 0.45, 0.25, n=10, ry=90)
                k.box(iron, -w / 2 + i * 3 + 1.5, -d / 2 - 0.45, h * 0.72 - 0.1, 0.15, 0.9, 0.15)

    def chimney(x, y, h, r=1.8):
        k.box(brick2, x, y, GZ, r * 2.8, r * 2.8, 4)
        k.cyl(brick, x, y, 4, r, h - 4, n=14, r2=r * 0.72)
        for z in (h * 0.45, h * 0.75):
            rr = r - (r * 0.28) * (z - 4) / (h - 4)
            k.cyl(iron, x, y, z, rr + 0.12, 0.6, n=14)
        k.cyl(brick2, x, y, h, r * 0.85, 1.4, n=14, r2=r * 0.95)

    def gasometer(x, y, r, h):
        k.cyl(verd if rng.random() < 0.5 else copper, x, y, GZ, r, h, n=28)
        k.sphere(copper, x, y, h, r, nu=28, nv=6, hemi=True, sc=(1, 1, 0.18))
        for i in range(14):
            a = TAU * i / 14
            k.box(iron, x + (r + 0.8) * math.cos(a), y + (r + 0.8) * math.sin(a), GZ, 0.5, 0.5, h + 4)
        for z in (h * 0.33, h * 0.66, h + 3.8):
            for i in range(14):
                a0, a1 = TAU * i / 14, TAU * (i + 1) / 14
                k.tube(iron, (x + (r + 0.8) * math.cos(a0), y + (r + 0.8) * math.sin(a0), z),
                       (x + (r + 0.8) * math.cos(a1), y + (r + 0.8) * math.sin(a1), z), 0.18, n=5)

    def clock_tower(x, y, h=38):
        k.box(brick, x, y, GZ, 7, 7, h)
        k.box(brick2, x, y, GZ, 7.8, 7.8, 3)
        for z in range(6, int(h), 8):
            k.box(brick2, x, y, z, 7.4, 7.4, 0.5)
        k.box(brick2, x, y, h, 8.2, 8.2, 1)
        for s in range(4):
            with k.at(x, y, 0, 90 * s):
                k.cyl(brass, 0, -3.5, h - 5, 2.6, 0.2, n=24, rx=90)
                k.cyl(clock, 0, -3.65, h - 5, 2.3, 0.2, n=24, rx=90)
                k.box(iron, 0, -3.9, h - 5, 0.18, 0.08, 1.8)
                with k.at(0, -3.9, h - 5, 0, 70, 0):
                    k.box(iron, 0, 0, 0, 0.14, 0.08, 1.3)
        k.box(slate, x, y, h + 1, 8, 8, 10, top=(0.3, 0.3))
        k.cyl(brass, x, y, h + 11, 0.12, 4, n=6)
        k.sphere(brass, x, y, h + 11.2, 0.4, nu=8, nv=5)

    def airship(x, y, z, rz, L=34):
        rr0 = L / 2 * 0.28
        with k.at(x, y, z, rz):
            k.sphere(canvas, 0, 0, 0, L / 2, nu=20, nv=12, sc=(1, 0.28, 0.28))
            for t in (-0.6, -0.3, 0, 0.3, 0.6):
                rr = rr0 * math.sqrt(max(0.0, 1 - t * t)) + 0.08
                k.cyl(band, t * L / 2 - 0.25, 0, 0, rr, 0.5, n=20, ry=90)
            for a in (0, 90, 180, 270):
                with k.at(-L / 2 * 0.8, 0, 0, 0, 0, a):
                    k.box(band, 0, 0, 0, 4.5, 0.2, rr0 + 3.0, top=(1.5, 0.2))
            k.box(wood, 0, 0, -rr0 - 3.2, L * 0.3, 2.6, 2.0)
            k.box(brass, 0, 0, -rr0 - 1.3, L * 0.32, 2.8, 0.3)
            for u in (-L * 0.1, L * 0.1):
                k.tube(iron, (u, 0, -rr0 - 1.2), (u, 0, -rr0 * 0.6), 0.08)
            for i in range(4):
                k.box(glow, -L * 0.12 + i * L * 0.08, -1.33, -rr0 - 2.6, 0.8, 0.1, 0.7)
            with k.at(-L * 0.16, 0, -rr0 - 2.2, 0, -90, 0):
                k.cyl(brass, 0, 0, 0, 0.3, 1.0, n=8)
                for a in (0, 120, 240):
                    with k.at(0, 0, 1.0, a):
                        k.box(wood, 0, 0, -0.05, 0.3, 2.4, 0.1)

    def side(s):
        for u, w in lots(k, -34, 34, 12, 22, 1.0):
            d = rng.uniform(16, 22)
            factory(u, -(35.5 + d / 2), w, d, rng.uniform(10, 16), rng.choice([brick, brick, brick3]))
        for u, w in lots(k, -60, 60, 16, 26, 4.0):
            d = rng.uniform(18, 26)
            factory(u, -(62 + d / 2), w, d, rng.uniform(14, 20), rng.choice([brick, brick3]))
        for u in (-20, 0, 20):
            if rng.random() < 0.8:
                chimney(u + rng.uniform(-6, 6), -rng.uniform(78, 92), rng.uniform(38, 58))
        for u in range(-30, 31, 10):
            k.cyl(iron, u, -33, GZ + 0.1, 0.1, 3.8, n=8)
            k.cyl(iron, u, -33, GZ + 0.1, 0.22, 0.6, n=8)
            k.box(lamp, u, -33, 3.9, 0.4, 0.4, 0.6)
            k.box(iron, u, -33, 4.5, 0.6, 0.6, 0.35, top=(0.05, 0.05))
        for i in range(3):
            bx = rng.uniform(-28, 26)
            for j in range(rng.randint(2, 4)):
                k.cyl(wood, bx + j * 0.9, -21.2, GZ + 0.1, 0.4, 1.0, n=10)
                k.cyl(iron, bx + j * 0.9, -21.2, GZ + 0.35, 0.42, 0.08, n=10)
    around(k, side)
    # pipe bridge over the east road
    for yy in (-12, 12):
        k.box(iron, 26.5, yy, GZ, 0.6, 0.6, 9)
    k.box(iron, 26.5, 0, 8.7, 1.8, 26, 0.3)
    k.box(hazard, 26.5, 0, 8.4, 1.82, 26, 0.3)
    for o, rr, m in ((-0.6, 0.45, copper), (0.6, 0.35, copper), (0, 0.7, verd)):
        k.cyl(m, 26.5 + o, -14, 9.0 + rr, rr, 28, n=12, rx=-90)
    corners = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    feats = ['clock', 'gas', 'gas', 'chimney'] if variant == 1 else ['gas', 'clock', 'chimney', 'gas']
    for (sx, sy), f in zip(corners, feats):
        cx, cy = sx * 46, sy * 46
        if f == 'clock':
            clock_tower(cx, cy)
        elif f == 'gas':
            gasometer(cx, cy, rng.uniform(9, 11), rng.uniform(14, 20))
        else:
            chimney(cx, cy, 62, 2.4)
    airship(-30 if variant == 1 else 40, 70, 62, 20 if variant == 1 else -30)
    airship(120, -90, 95, 140, L=24)
    for i in range(30):
        a = rng.uniform(0, TAU)
        r = rng.uniform(120, 260)
        x, y = r * math.cos(a), r * math.sin(a)
        if rng.random() < 0.4:
            chimney(x, y, rng.uniform(40, 80), 2.2)
        else:
            k.box(brick3, x, y, GZ, rng.uniform(20, 40), rng.uniform(20, 40), rng.uniform(12, 30), rz=math.degrees(a))


# =====================================================================================
# NEON DISTRICT - cyberpunk night
# =====================================================================================
NEON = {'cyan': '#38e8ff', 'magenta': '#ff2fb4', 'amber': '#ffb340', 'white': '#d8e8ff', 'violet': '#9a5cff',
        'green': '#3dff9a', 'red': '#ff3b3b'}


def build_cyber(k, variant):
    road = k.mat('Cyber_WetAsphalt', '#121318', 0.12, 0.3)
    walk = k.mat('Cyber_Pavement', '#24252e', 0.3, 0.2)
    curb = k.mat('Cyber_Curb', '#3a3b45', 0.4)
    bodies = [k.mat('Cyber_Tower%d' % i, c, 0.35, 0.5) for i, c in enumerate(['#1b1d26', '#23263a', '#2a2233', '#161a22'])]
    concrete = k.mat('Cyber_Concrete', '#3b3e48', 0.7)
    metal = k.mat('Cyber_Metal', '#4a4f5c', 0.35, 0.8)
    dark = k.mat('Cyber_Dark', '#0d0e12', 0.5, 0.3)
    neon = {n: k.mat('Cyber_Neon_' + n, c, 0.4, 0.0, c, 12.0) for n, c in NEON.items()}
    win = {n: k.mat('Cyber_Win_' + n, NEON[n], 0.4, 0.0, NEON[n], 3.0) for n in ('cyan', 'white', 'violet', 'amber', 'magenta')}
    train = k.mat('Cyber_Train', '#d8dde6', 0.25, 0.6)
    rng = k.rng
    names = ['cyan', 'magenta', 'amber', 'white', 'violet', 'green']

    ground(k, road)
    k.frame(walk, P, 22.0, GZ + 0.12)
    k.frame(walk, 31.0, 36.0, GZ + 0.12)

    def edges(side):
        for r in (22.0, 31.0):
            k.box(curb, 0, -r, GZ, 2 * r + 0.2, 0.2, 0.15)
        k.box(neon['magenta'], 0, -22.25, GZ + 0.02, 44.5, 0.12, 0.02)
        k.box(neon['magenta'], 0, -30.75, GZ + 0.02, 61.5, 0.12, 0.02)
        u = -24
        while u < 24:
            k.box(neon['cyan'], u, -26.5, GZ + 0.01, 2.2, 0.14, 0.02)
            u += 5
        u = -P
        while u <= P:
            if not (side == 0 and abs(u) < 3):
                k.box(metal, u, -P - 0.7, GZ, 0.2, 0.2, 1.15)
                k.box(neon['cyan'], u, -P - 0.7, GZ + 1.12, 0.22, 0.22, 0.06)
                if u + 4 <= P and not (side == 0 and -7 < u < 3):
                    for z in (0.45, 0.9):
                        k.box(neon['cyan'], u + 2, -P - 0.7, GZ + z, 3.8, 0.05, 0.05)
            u += 4
    around(k, edges)

    def sign(u, y, z, h, col):
        k.box(dark, u, y - 0.35, z, 1.4, 0.5, h)
        k.box(neon[col], u, y - 0.62, z - 0.05, 1.5, 0.06, 0.08)
        k.box(neon[col], u, y - 0.62, z + h - 0.03, 1.5, 0.06, 0.08)
        zz = z + 0.4
        while zz < z + h - 1.0:
            k.box(neon[col], u + rng.uniform(-0.15, 0.15), y - 0.62, zz, rng.choice([0.6, 0.9, 1.0]), 0.05,
                  rng.choice([0.12, 0.5, 0.7]))
            zz += 1.0

    def billboard(u, y, z, w, h, c1, c2):
        k.box(metal, u, y - 0.4, z - 0.3, w + 0.6, 0.6, h + 0.6)
        k.box(neon[c1], u, y - 0.72, z, w, 0.06, h)
        for i in range(rng.randint(2, 4)):
            k.box(neon[c2], u + rng.uniform(-w / 3, w / 3), y - 0.78, z + rng.uniform(0.5, h - 1.5),
                  rng.uniform(w * 0.2, w * 0.6), 0.05, rng.uniform(0.4, 1.4))

    def tower(x, y, w, d, h, frontrow=True):
        body = rng.choice(bodies)
        c1, c2 = rng.sample(['cyan', 'magenta', 'violet', 'amber', 'white'], 2)
        with k.at(x, y, 0, 180):
            pod = rng.uniform(7, 11)
            k.box(body, 0, 0, GZ, w + 2, d + 2, pod)
            k.box(neon[c1], 0, -d / 2 - 1.02, pod - 0.5, w + 2, 0.06, 0.12)
            if frontrow:
                k.box(win[rng.choice(list(win))], 0, -d / 2 - 1.0, 0.2, w - 1, 0.1, 3.0)
                k.box(dark, 0, -d / 2 - 2.2, 3.4, w + 2, 2.4, 0.25)
                k.box(neon[c2], 0, -d / 2 - 3.38, 3.4, w + 2, 0.05, 0.25)
            z, ww, dd = pod, w, d
            while z < h - 4:
                seg = min(h - z, rng.uniform(18, 40))
                k.box(body, 0, 0, z, ww, dd, seg)
                for f in range(int(seg // 3.6)):
                    zz = z + 1.4 + f * 3.6
                    for s in (0, 1, 3):
                        if rng.random() < 0.55:
                            fw, D = (ww, dd) if s % 2 == 0 else (dd, ww)
                            col = c1 if rng.random() < 0.7 else c2
                            with k.at(rz=90 * s):
                                k.box(win[col], 0, -D / 2 - 0.04, zz, fw - 1.2, 0.1, 0.9)
                if rng.random() < 0.6:
                    for sx in (-1, 1):
                        k.box(neon[c1], sx * ww / 2, -dd / 2, z, 0.12, 0.12, seg)
                z += seg
                k.box(dark, 0, 0, z - 0.2, ww + 0.4, dd + 0.4, 0.4)
                ww, dd = ww * rng.uniform(0.7, 0.9), dd * rng.uniform(0.7, 0.9)
            ah = rng.uniform(6, 16)
            k.cyl(metal, ww * 0.2, 0, z, 0.15, ah, n=6)
            k.sphere(neon['red'], ww * 0.2, 0, z + ah, 0.35, nu=6, nv=4)
            if frontrow:
                for i in range(rng.randint(1, 3)):
                    sign(rng.uniform(-w / 2 + 1, w / 2 - 1), -d / 2 - 1.0, rng.uniform(pod + 1, pod + 6),
                         rng.uniform(6, 12), rng.choice(names))
                if rng.random() < 0.6 and h > 40:
                    billboard(rng.uniform(-w / 6, w / 6), -d / 2, rng.uniform(pod + 12, min(h - 10, pod + 30)), min(w - 2, 14),
                              rng.uniform(6, 9), rng.choice(['magenta', 'cyan', 'violet']), rng.choice(['white', 'amber']))
            for i in range(rng.randint(2, 6)):
                k.box(metal, rng.uniform(-w / 2 + 1, w / 2 - 1), -d / 2 - 0.4, rng.uniform(pod + 2, max(pod + 3, min(h, pod + 25))),
                      1.2, 0.8, 0.8)

    def side(s):
        for u, w in lots(k, -34, 34, 12, 20, 2.5):
            d = rng.uniform(14, 20)
            tower(u, -(37 + d / 2), w, d, rng.uniform(35, 120))
        for u, w in lots(k, -64, 64, 16, 26, 4.0):
            d = rng.uniform(16, 24)
            tower(u, -(66 + d / 2), w, d, rng.uniform(70, 190), frontrow=False)
        for u in range(-28, 29, 14):
            k.cyl(metal, u, -33.5, GZ, 0.1, 6.5, n=6)
            k.box(metal, u, -32.5, 6.4, 0.15, 2.0, 0.15)
            k.box(neon['white'], u, -31.6, 6.15, 0.2, 0.9, 0.12)
        for i in range(2):
            u = rng.uniform(-26, 26)
            k.box(dark, u, -34.4, GZ, 2.6, 1.8, 2.6)
            k.box(neon[rng.choice(names)], u, -35.32, 1.0, 2.2, 0.05, 1.2)
            k.box(neon['magenta'], u, -34.4, 2.6, 2.8, 2.0, 0.12)
    around(k, side)
    # monorail ring with a train
    R, H = 50.0, 15.0

    def mono(s):
        u = -R
        while u < R:
            k.cyl(concrete, u, -R, GZ, 0.9, H, n=10)
            u += 16
        k.box(concrete, 0, -R, H, 2 * R + 2, 2.0, 1.6)
        k.box(neon['cyan'], 0, -R - 1.02, H + 0.6, 2 * R + 2, 0.06, 0.1)
        k.box(neon['cyan'], 0, -R + 1.02, H + 0.6, 2 * R + 2, 0.06, 0.1)
    around(k, mono)
    with k.at(rz=90 if variant == 1 else 270):
        for i in range(3):
            u = -30 + i * 13
            k.box(train, u, -R, H + 1.6, 12.4, 2.8, 3.0, top=(11.8, 2.4))
            k.box(win['cyan'], u, -R - 1.33, H + 2.8, 11, 0.1, 0.9)
            k.box(win['cyan'], u, -R + 1.33, H + 2.8, 11, 0.1, 0.9)
            k.box(neon['magenta'], u, -R - 1.42, H + 2.2, 12, 0.06, 0.1)
    # mega tower landmark
    mx, my = (58, 58) if variant == 1 else (-58, 60)
    k.box(bodies[0], mx, my, GZ, 22, 22, 30)
    k.cyl(bodies[1], mx, my, 30, 9, 230, n=8, r2=6, smooth=False, a0=math.pi / 8)
    for z in range(40, 250, 12):
        rr = 9 - (z - 30) * 3 / 230 + 0.2
        k.cyl(neon['violet'] if (z // 12) % 2 else neon['cyan'], mx, my, z, rr, 0.5, n=8, a0=math.pi / 8, smooth=False)
    k.cyl(metal, mx, my, 260, 0.6, 40, n=6, r2=0.1)
    k.sphere(neon['red'], mx, my, 300, 0.8, nu=6, nv=4)
    # flying cars
    for i in range(18):
        a = rng.uniform(0, TAU)
        r = rng.uniform(34, 140)
        x, y, z = r * math.cos(a), r * math.sin(a), rng.uniform(20, 75)
        if max(abs(x), abs(y)) < 30:
            continue
        with k.at(x, y, z, rng.uniform(0, 360)):
            k.box(dark, 0, 0, 0, 4.0, 1.9, 0.9, top=(3.0, 1.7))
            k.box(win['cyan'], 0.3, 0, 0.85, 1.6, 1.5, 0.45, top=(1.0, 1.2))
            k.box(neon['red'], -2.0, 0, 0.3, 0.06, 1.6, 0.18)
            k.box(neon['white'], 2.0, 0, 0.3, 0.06, 1.4, 0.15)
            k.box(neon[rng.choice(['cyan', 'magenta', 'violet'])], 0, 0, -0.05, 3.4, 1.5, 0.05)
    for i in range(80):
        a = rng.uniform(0, TAU)
        r = rng.uniform(130, 330)
        x, y = r * math.cos(a), r * math.sin(a)
        w, d, h = rng.uniform(16, 34), rng.uniform(16, 34), rng.uniform(60, 280)
        with k.at(x, y, 0, math.degrees(a) + 90):
            k.box(rng.choice(bodies), 0, 0, GZ, w, d, h)
            for z in range(8, int(h), 7):
                if rng.random() < 0.35:
                    k.box(win[rng.choice(list(win))], 0, -d / 2 - 0.05, z, w - 3, 0.1, 0.8)
            if rng.random() < 0.4:
                k.box(neon[rng.choice(['cyan', 'magenta', 'violet'])], 0, 0, h, w + 0.2, d + 0.2, 0.5)
            k.sphere(neon['red'], 0, 0, h + 1, 0.6, nu=6, nv=4)


# =====================================================================================
# MIRAGE CITY - night-time neon carnival boulevard
# =====================================================================================
def build_resort(k, variant):
    cob = k.mat('Mirage_Cobble', '#3f3152', 0.7)
    plaza = k.mat('Mirage_Plaza', '#7d6c9c', 0.6)
    curb = k.mat('Mirage_Curb', '#9a8fb0', 0.7)
    facades = [k.mat('Mirage_Facade%d' % i, c, 0.85) for i, c in enumerate(['#ecdfc4', '#e9d3b0', '#f1e6d6', '#e3c9c0', '#d9d0e8'])]
    cornice = k.mat('Mirage_Cornice', '#fff6e6', 0.7)
    roofs = [k.mat('Mirage_Roof%d' % i, c, 0.5, 0.3) for i, c in enumerate(['#2f8f83', '#b8342c', '#6c3fa0', '#2f5f9e'])]
    gold = k.mat('Mirage_Gold', '#d4a017', 0.3, 0.9)
    copper = k.mat('Mirage_Copper', '#b8722c', 0.35, 0.9)
    lit = k.mat('Mirage_WindowLit', '#ffd28a', 0.4, 0.0, '#ffc06a', 5.0)
    bulb = k.mat('Mirage_Bulb', '#ffe0a0', 0.4, 0.0, '#ffd27a', 16.0)
    wire = k.mat('Mirage_Wire', '#1c1824', 0.6)
    neon = {n: k.mat('Mirage_Neon_' + n, c, 0.4, 0.0, c, 12.0) for n, c in
            {'pink': '#ff4fb8', 'cyan': '#4ff0ff', 'gold': '#ffcc33', 'violet': '#b06cff', 'green': '#5dff9a',
             'red': '#ff4a4a'}.items()}
    tent = [k.mat('Mirage_TentRed', '#d8342c', 0.8), k.mat('Mirage_TentCream', '#f6efe0', 0.8),
            k.mat('Mirage_TentTeal', '#2f8f83', 0.8)]
    water = k.mat('Mirage_Water', '#7fd8ff', 0.1, 0.0, '#5ac8ff', 4.0)
    stone = k.mat('Mirage_Stone', '#c9bfd8', 0.8)
    iron = k.mat('Mirage_Iron', '#24202c', 0.5, 0.6)
    rng = k.rng
    ncols = list(neon)

    ground(k, cob)
    k.frame(plaza, P, 23.0, GZ + 0.12)
    k.frame(plaza, 31.0, 36.0, GZ + 0.12)

    def edges(side):
        for r in (23.0, 31.0):
            k.box(curb, 0, -r, GZ, 2 * r + 0.2, 0.25, 0.15)
        u = -P
        while u <= P:
            if not (side == 0 and abs(u) < 3):
                k.box(gold, u, -P - 0.8, GZ + 0.12, 0.18, 0.18, 1.2)
                k.sphere(bulb, u, -P - 0.8, 1.5, 0.16, nu=8, nv=5)
                if u + 2.5 <= P and not (side == 0 and -5.5 < u < 3):
                    k.box(gold, u + 1.25, -P - 0.8, GZ + 1.1, 2.5, 0.07, 0.07)
                    k.box(iron, u + 1.25, -P - 0.8, GZ + 0.3, 2.5, 0.05, 0.05)
                    for t in range(1, 10):
                        k.box(iron, u + t * 0.25, -P - 0.8, GZ + 0.3, 0.03, 0.03, 0.8)
            u += 2.5
        for u in range(-28, 29, 14):
            k.cyl(iron, u, -33.4, GZ + 0.12, 0.1, 4.6, n=8)
            k.cyl(gold, u, -33.4, GZ + 0.12, 0.24, 0.9, n=8)
            for a in (0, 180):
                with k.at(u, -33.4, 4.4, a):
                    k.box(iron, 0.4, 0, 0, 0.8, 0.06, 0.06)
                    k.sphere(bulb, 0.8, 0, 0.25, 0.3, nu=10, nv=7)
            k.sphere(bulb, u, -33.4, 5.0, 0.32, nu=10, nv=7)
        for u in range(-24, 25, 8):
            k.string_lights(wire, bulb, (u, -21.5, 6.5), (u + 4, -36.5, 8.0), 1.4, 12)
    around(k, edges)

    def palace(x, y, w, d, h, landmark=False, rz=180):
        fac = rng.choice(facades)
        roof = rng.choice(roofs)
        fh = 3.8
        with k.at(x, y, 0, rz):
            k.box(fac, 0, 0, GZ, w, d, h)
            k.box(stone, 0, 0, GZ, w + 0.4, d + 0.4, 1.2)
            nf = int(h // fh)
            for f in range(1, nf + 1):
                k.box(cornice, 0, -d / 2 - 0.1, f * fh - 0.3, w + 0.3, 0.3, 0.3)
            k.box(cornice, 0, 0, h, w + 0.9, d + 0.9, 0.6)
            n = max(2, int(w // 3.2))
            for f in range(nf):
                for i in range(n):
                    u = -w / 2 + (i + 0.5) * w / n
                    if f == 0:
                        arch_window(k, lit, cornice, u, -d / 2, 0.9, w / n - 1.3, 2.0)
                    elif rng.random() < 0.85:
                        arch_window(k, lit, cornice, u, -d / 2, f * fh + 0.7, w / n - 1.8, 1.7)
                        if f == 1 and i % 2 == 0:
                            k.box(gold, u, -d / 2 - 0.5, f * fh + 0.55, w / n - 1.0, 1.0, 0.12)
            for i in range(n + 1):
                k.box(cornice, -w / 2 + i * w / n, -d / 2 - 0.08, 1.2, 0.45, 0.2, h - 1.2)
            rh = rng.uniform(4.0, 6.0)
            k.box(roof, 0, 0, h + 0.6, w + 0.4, d + 0.4, rh, top=(w - 2.2, d - 2.2))
            k.box(gold, 0, 0, h + 0.6 + rh, w - 2.0, d - 2.0, 0.25)
            nd = max(1, n // 2)
            for i in range(nd):
                u = -w / 2 + (i + 0.5) * w / nd
                k.box(cornice, u, -d / 2 + 0.8, h + 1.0, 1.6, 1.4, 1.8)
                k.box(roof, u, -d / 2 + 0.8, h + 2.8, 1.9, 1.6, 0.9, top=(1.9, 0.1))
                k.box(lit, u, -d / 2 + 0.05, h + 1.3, 0.9, 0.1, 1.1)
            for i in range(int(w / 0.9)):
                k.sphere(bulb, -w / 2 + 0.45 + i * 0.9, -d / 2 - 0.5, h + 0.3, 0.13, nu=6, nv=4)
            if rng.random() < 0.6 or landmark:
                for sx in ((-1, 1) if landmark else (rng.choice([-1, 1]),)):
                    tx = sx * (w / 2)
                    k.cyl(fac, tx, -d / 2, GZ, 2.2, h + 2, n=12)
                    k.cyl(cornice, tx, -d / 2, h + 1.6, 2.5, 0.5, n=12)
                    if rng.random() < 0.5:
                        k.cyl(roof, tx, -d / 2, h + 2.1, 2.4, 6, n=12, r2=0.0)
                    else:
                        k.sphere(copper, tx, -d / 2, h + 2.1, 2.4, nu=12, nv=6, hemi=True, sc=(1, 1, 1.3))
                    k.cyl(gold, tx, -d / 2, h + 5.0, 0.08, 4.0, n=5)
                    k.sphere(bulb, tx, -d / 2, h + 9.0, 0.25, nu=6, nv=4)
            col = rng.choice(ncols)
            sw = min(w * 0.6, 8)
            k.box(iron, 0, -d / 2 - 0.3, 3.0, sw + 0.4, 0.3, 1.5)
            for z in (3.0, 4.4):
                k.box(neon[col], 0, -d / 2 - 0.5, z, sw + 0.4, 0.08, 0.1)
            for sx in (-1, 1):
                k.box(neon[col], sx * (sw / 2 + 0.2), -d / 2 - 0.5, 3.0, 0.1, 0.08, 1.5)
            for i in range(int(sw // 0.9)):
                k.box(neon[rng.choice(ncols)], -sw / 2 + 0.45 + i * 0.9, -d / 2 - 0.52, 3.35, 0.55, 0.06, rng.choice([0.35, 0.7]))
            if landmark:
                rd = min(w, d) * 0.3
                k.sphere(copper, 0, 0, h + 0.6 + rh, rd, nu=20, nv=8, hemi=True, sc=(1, 1, 1.2))
                k.cyl(gold, 0, 0, h + 0.6 + rh + rd * 1.15, 1.2, 3.0, n=10)
                k.sphere(bulb, 0, 0, h + 0.6 + rh + rd * 1.15 + 3.4, 0.9, nu=10, nv=6)
                k.box(gold, 0, -d / 2 - 2.5, 4.6, w * 0.7, 5.0, 0.6)
                for i in range(int(w * 0.7 / 0.6)):
                    k.sphere(bulb, -w * 0.35 + 0.3 + i * 0.6, -d / 2 - 5.05, 4.75, 0.12, nu=6, nv=4)
                k.box(neon['pink'], 0, -d / 2 - 5.02, 5.2, w * 0.7, 0.1, 1.2)

    def side(s):
        lts = lots(k, -34, 34, 14, 22, 0.0)
        mid = min(range(len(lts)), key=lambda i: abs(lts[i][0]))
        for i, (u, w) in enumerate(lts):
            d = rng.uniform(16, 20)
            palace(u, -(36.5 + d / 2), w, d, rng.choice([3, 4, 4, 5]) * 3.8,
                   landmark=(i == mid and s == (2 if variant == 1 else 1)))
        for u, w in lots(k, -60, 60, 16, 24, 2.0):
            d = rng.uniform(18, 22)
            palace(u, -(60 + d / 2), w, d, rng.choice([5, 6, 7]) * 3.8)
    around(k, side)

    def ferris(x, y, R=20.0, rz=0.0):
        hub = R + 4
        with k.at(x, y, 0, rz):
            for o in (-2.2, 2.2):
                for sx in (-1, 1):
                    k.tube(iron, (sx * R * 0.45, o * 1.6, GZ), (0, o, hub), 0.35, n=6)
            k.cyl(gold, 0, -2.4, hub, 1.0, 4.8, n=12, rx=-90)
            cols = ['pink', 'gold', 'cyan', 'violet']
            nseg = 32
            for o in (-1.6, 1.6):
                for i in range(nseg):
                    a0, a1 = TAU * i / nseg, TAU * (i + 1) / nseg
                    k.tube(neon[cols[i % 4]] if o < 0 else neon['gold'], (R * math.cos(a0), o, hub + R * math.sin(a0)),
                           (R * math.cos(a1), o, hub + R * math.sin(a1)), 0.22, n=5)
                for i in range(16):
                    a = TAU * i / 16
                    k.tube(iron, (0, o, hub), (R * math.cos(a), o, hub + R * math.sin(a)), 0.1, n=4)
            for i in range(16):
                a = TAU * i / 16
                cx, cz = R * math.cos(a), hub + R * math.sin(a)
                k.tube(iron, (cx, -1.6, cz), (cx, 1.6, cz), 0.12, n=4)
                k.box(rng.choice(roofs), cx, 0, cz - 2.6, 1.8, 1.6, 2.0)
                k.box(lit, cx, -0.82, cz - 2.2, 1.3, 0.06, 0.8)
                k.box(gold, cx, 0, cz - 0.7, 2.0, 1.8, 0.2, top=(1.0, 1.0))

    def big_top(x, y, r=14.0, h=6.0, peak=17.0):
        n = 24
        for i in range(n):
            a0, a1 = TAU * i / n, TAU * (i + 1) / n
            p0 = (x + r * math.cos(a0), y + r * math.sin(a0))
            p1 = (x + r * math.cos(a1), y + r * math.sin(a1))
            k.quad(tent[i % 2], [(p0[0], p0[1], GZ), (p1[0], p1[1], GZ), (p1[0], p1[1], h), (p0[0], p0[1], h)])
            k.add(tent[0] if i % 2 else tent[2], [(p0[0], p0[1], h), (p1[0], p1[1], h), (x, y, peak)], [(0, 1, 2)])
            k.string_lights(wire, bulb, (x, y, peak - 0.2), (p0[0], p0[1], h + 0.1), 0.6, 10, r_bulb=0.1)
        k.cyl(gold, x, y, peak - 0.1, 0.1, 3.0, n=5)
        k.box(neon['pink'], x + 0.8, y, peak + 2.0, 1.6, 0.05, 0.9)
        for i in range(n // 2):
            a = TAU * (i + 0.5) / (n // 2)
            k.cyl(gold, x + (r + 0.4) * math.cos(a), y + (r + 0.4) * math.sin(a), GZ, 0.12, h + 1.5, n=6)
            k.sphere(bulb, x + (r + 0.4) * math.cos(a), y + (r + 0.4) * math.sin(a), h + 1.7, 0.2, nu=6, nv=4)

    def fountain(x, y):
        k.cyl(stone, x, y, GZ, 7, 0.8, n=24)
        k.cyl(water, x, y, GZ, 6.4, 0.85, n=24)
        k.cyl(stone, x, y, GZ, 0.9, 3.5, n=12)
        k.cyl(stone, x, y, 3.5, 3.0, 0.4, n=20)
        k.cyl(water, x, y, 3.5, 2.6, 0.45, n=20)
        k.cyl(gold, x, y, 3.9, 0.4, 2.5, n=8)
        k.sphere(water, x, y, 6.4, 0.8, nu=10, nv=6, sc=(1, 1, 1.6))

    def firework(x, y, z, r, col):
        c = Vector((x, y, z))
        for i in range(36):
            a = TAU * i / 36 + rng.uniform(-0.05, 0.05)
            e = math.asin(rng.uniform(-0.95, 0.95))
            d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
            p1 = c + d * r * rng.uniform(0.85, 1.0)
            k.tube(neon[col], c + d * r * 0.25, p1, 0.12, n=4)
            k.sphere(bulb, p1.x, p1.y, p1.z - 0.3, 0.35, nu=5, nv=3)

    corners = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    feats = ['ferris', 'bigtop', 'fountain', 'palace'] if variant == 1 else ['bigtop', 'ferris', 'palace', 'fountain']
    for (sx, sy), f in zip(corners, feats):
        cx, cy = sx * 50, sy * 50
        if f == 'ferris':
            ferris(cx, cy, rz=-45 * sx * sy)
        elif f == 'bigtop':
            big_top(cx, cy)
        elif f == 'fountain':
            k.box(plaza, cx, cy, GZ, 22, 22, 0.12)
            fountain(cx, cy)
        else:
            palace(cx, cy, 16, 16, 22.8, landmark=True, rz=math.degrees(math.atan2(-cy, -cx)) + 90 + 180)
    for i in range(4):
        a = rng.uniform(0, TAU)
        firework(150 * math.cos(a), 150 * math.sin(a), rng.uniform(70, 110), rng.uniform(14, 22),
                 rng.choice(['pink', 'gold', 'cyan', 'green']))
    for i in range(50):
        a = rng.uniform(0, TAU)
        r = rng.uniform(110, 240)
        x, y = r * math.cos(a), r * math.sin(a)
        w, d, h = rng.uniform(16, 30), rng.uniform(16, 30), rng.uniform(15, 45)
        with k.at(x, y, 0, math.degrees(a) + 90):
            k.box(rng.choice(facades), 0, 0, GZ, w, d, h)
            k.box(rng.choice(roofs), 0, 0, h, w, d, 4, top=(w - 2, d - 2))
            for z in range(3, int(h), 4):
                for c in range(int(w // 4)):
                    if rng.random() < 0.5:
                        k.box(lit, -w / 2 + 2 + c * 4, -d / 2 - 0.05, z, 1.4, 0.1, 1.8)
            if rng.random() < 0.3:
                k.box(neon[rng.choice(ncols)], 0, -d / 2 - 0.2, h - 3, w * 0.5, 0.1, 1.5)


DISTRICTS.update({'forest': build_forest, 'steam': build_steam, 'cyber': build_cyber, 'resort': build_resort})
