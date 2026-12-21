"""Liberty Bridge (Most slobode), Novi Sad: a stylised 3D landmark as glTF binary (.glb).

Placed and oriented from the OpenStreetMap bridge lines; main dimensions from the published figures
(cable-stayed, harp layout, one cable plane, main span 351 m, width 27.6 m). Pylon height and pier spacing
are approximations: the aim is a recognisable, light landmark (symbolic realism), not a survey model.

    python build_bridge.py work/bridge.json ../site/novisad/models/liberty_bridge.glb
"""
import json, math, sys
import numpy as np
import trimesh
from trimesh.visual.material import PBRMaterial
from trimesh.visual import TextureVisuals

SRC, OUT = sys.argv[1], sys.argv[2]
MAIN_SPAN, WIDTH, DECK_T, PYLON_H = 351.0, 27.6, 2.6, 60.0
# deck height above the river along the bridge (m from the main span centre, m). The bridge climbs from the
# flat Novi Sad bank to the foot of Fruska Gora; values follow the MapTiler terrain (x1.2) on both banks.
PROFILE = [(-767, 7.6), (-620, 9.5), (-450, 14.5), (-300, 18), (-150, 20.5), (0, 22), (150, 24), (260, 28),
           (348, 31.5), (420, 34.5), (480, 38), (545, 46.5)]


def deck_z(x):
    xs, zs = zip(*PROFILE)
    w = np.linspace(-60, 60, 9)                         # small moving average: no kinks in the deck
    return float(np.mean(np.interp(np.clip(x + w, xs[0], xs[-1]), xs, zs))) if -700 < x < 480 else float(np.interp(x, xs, zs))


SIDE_REACH = 140.0
N_CABLES = 11

els = {e['id']: [(p['lon'], p['lat']) for p in e['geometry']] for e in json.load(open(SRC, encoding='utf-8'))['elements']}
a, b, river = els[145823041], els[809254449][::-1], els[26570188]  # the two carriageways, the Danube


def resample(pts, n):
    pts = np.array(pts, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    t = np.linspace(0, d[-1], n)
    return np.c_[np.interp(t, d, pts[:, 0]), np.interp(t, d, pts[:, 1])]


mid = (resample(a, 60) + resample(b, 60)) / 2          # centre line between the carriageways, lon/lat
lon0, lat0 = mid.mean(axis=0)
KX, KY = 111320 * math.cos(math.radians(lat0)), 110574
en = lambda ll: np.c_[(np.array(ll)[:, 0] - lon0) * KX, (np.array(ll)[:, 1] - lat0) * KY]
m, r = en(mid), en(river)


def crossing(p, q):
    """first intersection of two polylines; returns distance along p"""
    s = 0.0
    for i in range(len(p) - 1):
        p1, p2 = p[i], p[i + 1]
        for j in range(len(q) - 1):
            q1, q2 = q[j], q[j + 1]
            d1, d2 = p2 - p1, q2 - q1
            den = d1[0] * d2[1] - d1[1] * d2[0]
            if abs(den) < 1e-9: continue
            w = q1 - p1
            t = (w[0] * d2[1] - w[1] * d2[0]) / den
            u = (w[0] * d1[1] - w[1] * d1[0]) / den
            if 0 <= t <= 1 and 0 <= u <= 1: return s + t * np.hypot(*d1)
        s += np.hypot(*(p2 - p1))
    raise SystemExit('bridge does not cross the river')


seg = np.hypot(*np.diff(m, axis=0).T)
cum = np.r_[0, np.cumsum(seg)]
L = cum[-1]
s0 = crossing(m, r)                                     # main span centre, metres from the first end
at = lambda s: np.array([np.interp(s, cum, m[:, 0]), np.interp(s, cum, m[:, 1])])
origin = at(s0)
o_lon, o_lat = lon0 + origin[0] / KX, lat0 + origin[1] / KY
u = at(s0 + MAIN_SPAN / 2) - at(s0 - MAIN_SPAN / 2)
u /= np.hypot(*u)
heading = math.degrees(math.atan2(u[0], u[1]))
print(f'length {L:.0f} m, main span centre {o_lon:.6f},{o_lat:.6f}, heading {heading:.1f} deg from north')

parts = {'concrete': [], 'deck': [], 'asphalt': [], 'cable': []}


def box(w, d, h, x, y, z0):
    """box of size w (along bridge) x d (across) x h, centred at x,y, base at z0 (bridge frame)"""
    bx = trimesh.creation.box((w, d, h))
    bx.apply_translation((x, y, z0 + h / 2))
    return bx


# deck and asphalt follow the real (slightly curved) centre line, in the east/north frame
def ribbon(width, lift, thick, inset=0.0):
    n = 80
    ss = np.linspace(0, L, n)
    p = np.array([at(s) for s in ss]) - origin
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    nrm = np.c_[-t[:, 1], t[:, 0]]
    left, right = p + nrm * (width / 2 - inset), p - nrm * (width / 2 - inset)
    v, f = [], []
    for i in range(n):
        top = deck_z(ss[i] - s0) + lift
        for q, z in ((left[i], top), (right[i], top), (right[i], top - thick), (left[i], top - thick)):
            v.append([q[0], q[1], z])
    for i in range(n - 1):
        a0, b0 = i * 4, (i + 1) * 4
        for k in range(4):
            k2 = (k + 1) % 4
            f += [[a0 + k, b0 + k, b0 + k2], [a0 + k, b0 + k2, a0 + k2]]
    f += [[0, 1, 2], [0, 2, 3]]
    e = (n - 1) * 4
    f += [[e, e + 2, e + 1], [e, e + 3, e + 2]]
    mesh = trimesh.Trimesh(np.array(v), np.array(f), process=False)
    mesh.fix_normals()
    return mesh


parts['deck'].append(ribbon(WIDTH, 0, DECK_T))
parts['asphalt'].append(ribbon(WIDTH, .15, .12, inset=1.6))

# bridge-frame pieces: x along the bridge, rotated into east/north afterwards
frame = []
for side in (-1, 1):
    px = side * MAIN_SPAN / 2
    dz = deck_z(px)
    top = dz + PYLON_H
    frame.append(('concrete', box(9, 22, 9, px, 0, -6)))                     # pier in the water
    frame.append(('concrete', box(6, 12, dz - 3, px, 0, 3)))
    # tapered pylon: stacked boxes get slimmer towards the top
    hs = np.linspace(dz - 1, top, 7)
    for k in range(6):
        w = 5.4 - k * .45
        frame.append(('concrete', box(w, 3.6 - k * .2, hs[k + 1] - hs[k] + .05, px, 0, hs[k])))
    # harp cables: parallel, one plane on the centre line
    for i in range(1, N_CABLES + 1):
        frac = i / N_CABLES
        zp = dz + 12 + frac * (PYLON_H - 14)
        for direction, reach in ((-side, MAIN_SPAN / 2 - 8), (side, SIDE_REACH)):
            p1 = np.array([px, 0, zp])
            x2 = px + direction * frac * reach
            p2 = np.array([x2, 0, deck_z(x2) + .3])
            frame.append(('cable', trimesh.creation.cylinder(radius=.5, segment=np.array([p1, p2]), sections=6)))
# approach piers every ~62 m, outside the cable-stayed part
s = 40.0
while s < L - 20:
    if abs(s - s0) > MAIN_SPAN / 2 + 30:
        # approaches curve, so these piers stand on the real centre line and turn with it
        t = at(s + 5) - at(s - 5)
        pier = box(3, 16, deck_z(s - s0) - DECK_T + 8, 0, 0, -8)
        pier.apply_transform(trimesh.transformations.rotation_matrix(math.atan2(t[1], t[0]), [0, 0, 1]))
        pier.apply_translation([*(at(s) - origin), 0])
        parts['concrete'].append(pier)
    s += 62

ang = math.atan2(u[1], u[0])                            # bridge x axis -> east/north
R = np.eye(4)
R[:2, :2] = [[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]]
for mat, g in frame:
    g.apply_transform(R)
    parts[mat].append(g)

YUP = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float)   # ENU -> glTF (x, up, -north)
MATS = {
    'concrete': PBRMaterial(name='concrete', baseColorFactor=[222, 214, 198, 255], roughnessFactor=.95, metallicFactor=0),
    'deck': PBRMaterial(name='deck', baseColorFactor=[186, 178, 164, 255], roughnessFactor=.95, metallicFactor=0),
    # the deck carries the map's trunk-road colour, so model and style read as one drawing
    'asphalt': PBRMaterial(name='asphalt', baseColorFactor=[239, 178, 122, 255], roughnessFactor=1, metallicFactor=0),
    'cable': PBRMaterial(name='cable', baseColorFactor=[245, 241, 232, 255], roughnessFactor=.6, metallicFactor=.1),
}
scene = trimesh.Scene()
tri = 0
for name, meshes in parts.items():
    mm = trimesh.util.concatenate(meshes)
    mm.unmerge_vertices()                               # flat shading: crisp, map-like facets
    mm.apply_transform(YUP)
    tri += len(mm.faces)
    mm.visual = TextureVisuals(material=MATS[name])
    scene.add_geometry(mm, geom_name=name)
import os
os.makedirs(os.path.dirname(OUT), exist_ok=True)
scene.export(OUT)
# the flat road under the model is hidden in 3D: features inside this outline are filtered out
from shapely.geometry import LineString
hide = LineString(m).buffer(70, cap_style=2).simplify(8)
hide = [[round(lon0 + x / KX, 6), round(lat0 + y / KY, 6)] for x, y in hide.exterior.coords]
json.dump({'lng': round(o_lon, 6), 'lat': round(o_lat, 6), 'heading': round(heading, 1), 'length_m': round(L),
           'triangles': tri, 'hide': {'type': 'Polygon', 'coordinates': [hide]}}, open(OUT.replace('.glb', '.json'), 'w'), indent=1)
print('glb', os.path.getsize(OUT) // 1024, 'KB,', tri, 'triangles')
