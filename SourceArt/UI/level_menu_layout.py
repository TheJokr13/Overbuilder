# Layout of the level-select map board (design space 1920x1080, scaled to fit by a ScaleBox).
# Computes where each site box goes and the arrow segments from the box to its construction
# slot on the map. Slot positions come from SourceArt/LevelSelectMap/slots.json (s right, t down).
# Run: python level_menu_layout.py  -> prints JSON used to set up WBP_LevelSelect / WBP_MapLines.
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
SLOTS = json.load(open(os.path.join(HERE, '..', 'LevelSelectMap', 'slots.json')))

MAP_X, MAP_Y, MAP_W = 470.0, 250.0, 980.0
MAP_H = MAP_W * 534.0 / 836.0                 # the table map sheet is 836 x 534 cm
BOX_W = 236.0
LEFT_X, RIGHT_X = 150.0, 1534.0               # box left edges
ROW_Y = [230.0, 400.0, 570.0, 740.0, 910.0]   # box vertical centres

# DT_Levels row order (= menu index) and the district key used in slots.json
ROWS = [('City_1', 'city', 1), ('City_2', 'city', 2), ('Forest_1', 'forest', 1), ('Forest_2', 'forest', 2),
        ('Foundry_1', 'steam', 1), ('Foundry_2', 'steam', 2), ('Neon_1', 'cyber', 1), ('Neon_2', 'cyber', 2),
        ('Mirage_1', 'resort', 1), ('Mirage_2', 'resort', 2)]
# Elbow waypoints for arrows that would otherwise cross a district label on the map:
# they run along the outside of the map frame first, then drop onto the slot.
WAYPOINTS = {'Foundry_1': [(905.0, 230.0)], 'Foundry_2': [(1085.0, 230.0)], 'Mirage_1': [(1120.0, 910.0)]}
COLORS = {'city': (0.45, 0.65, 0.95), 'forest': (0.42, 0.8, 0.42), 'steam': (0.9, 0.55, 0.22),
          'cyber': (1.0, 0.3, 0.72), 'resort': (0.96, 0.78, 0.25)}


def slot_point(district, index):
    s = next(x for x in SLOTS if x['district'] == district and x['index'] == index)
    return MAP_X + s['s'] * MAP_W, MAP_Y + s['t'] * MAP_H


def layout():
    pts = [(row, d, i, slot_point(d, i)) for row, d, i in ROWS]
    left = sorted([p for p in pts if p[3][0] < MAP_X + MAP_W / 2], key=lambda p: p[3][1])
    right = sorted([p for p in pts if p[3][0] >= MAP_X + MAP_W / 2], key=lambda p: p[3][1])
    assert len(left) == 5 and len(right) == 5, (len(left), len(right))
    boxes, segs = {}, []
    for side, col, bx in (('L', left, LEFT_X), ('R', right, RIGHT_X)):
        for k, (row, d, i, (sx, sy)) in enumerate(col):
            cy = ROW_Y[k]
            boxes[row] = (bx, cy)
            start = (bx + BOX_W + 6, cy) if side == 'L' else (bx - 6, cy)
            segs += arrow([start] + WAYPOINTS.get(row, []), (sx, sy), COLORS[d])
    return boxes, segs


def arrow(path, b, rgb):
    """Shadow + colour passes: shaft (through optional waypoints), arrowhead and a ring on the slot."""
    a = path[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    ring_r = 11.0
    tip = (b[0] - ux * ring_r, b[1] - uy * ring_r)
    pts = path + [tip]
    out = []
    for thick, col in ((6.0, (0.02, 0.02, 0.04, 0.75)), (2.5, rgb + (1.0,))):
        out += [(pts[k], pts[k + 1], col, thick) for k in range(len(pts) - 1)]
        for sgn in (-1, 1):
            ang = math.radians(28) * sgn
            hx = -(ux * math.cos(ang) - uy * math.sin(ang)) * 16
            hy = -(ux * math.sin(ang) + uy * math.cos(ang)) * 16
            out.append((tip, (tip[0] + hx, tip[1] + hy), col, thick))
        ring = [(b[0] + ring_r * math.cos(t * math.pi / 6), b[1] + ring_r * math.sin(t * math.pi / 6)) for t in range(13)]
        out += [(ring[t], ring[t + 1], col, thick * 0.8) for t in range(12)]
    return out


if __name__ == '__main__':
    boxes, segs = layout()
    print(json.dumps({'map': [MAP_X, MAP_Y, MAP_W, MAP_H], 'boxes': boxes,
                      'segments': [[list(a), list(b), list(c), t] for a, b, c, t in segs]}))
