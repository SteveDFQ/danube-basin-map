"""Novi Sad basemap style: one design, two themes, written as GL style JSON.

Source data: MapTiler Planet v4 vector tiles + MapTiler terrain-rgb-v2.
Output: styles/light.json, styles/dark.json. The JSON holds no API key: the page adds it with
transformRequest, and points `sprite` at its own copy of the icon sheets.

    python build_style.py ../site/novisad/styles
"""
import json, os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else 'styles'
os.makedirs(OUT, exist_ok=True)

THEMES = {
    'light': dict(
        name='Novi Sad Light',
        land='#f4f0e7', residential='#ece5d9', commercial='#f1e2d6', industrial='#e6e2db',
        education='#f0e7cf', hospital='#f3dfda', cemetery='#dde5d0', military='#e7dfd3',
        construction='#ebe2cf', pitch='#cfe0b8', stadium='#c3d8a9',
        farmland='#f0eedb', grass='#d9e6c3', wood='#c7dbb0', forest_low='#cddfb8', scrub='#d6e1bd',
        wetland='#d5e4da', sand='#f1e5c3', rock='#dfdbd3', ice='#f5fafc',
        park_line='#8fb079', park_fill='#8fb079',
        water='#a5cadd', water_line='#94bdd3', waterway='#94bdd3',
        building='#e1d7c7', building_line='#d0c4af',
        b3d=['#f3ece0', '#eadfce', '#dccbb2', '#cbb596'],
        road={'motorway': '#e58e6c', 'trunk': '#efb27a', 'primary': '#f6d190', 'secondary': '#fbe6b3',
              'tertiary': '#ffffff', 'minor': '#ffffff', 'service': '#fffdf8'},
        case={'motorway': '#c46f4f', 'trunk': '#cc8d55', 'primary': '#d3ab64', 'secondary': '#d9c38f',
              'tertiary': '#cdc3b2', 'minor': '#d9d0c0', 'service': '#e0d8c9'},
        path='#b49f80', pedestrian='#f8f4ec', rail='#a9a297', rail_dash='#f4f0e7', tram='#b7aa9a',
        ferry='#6d9ab2', runway='#e2ddd4',
        border='#9b86ab', border_halo='#e6dde9', sub_border='#b7a9c0',
        hill_shadow='#8a7a63', hill_light='#ffffff', hill_accent='#c9bda9',
        text='#2f2c27', text2='#4d483f', text3='#7a7163', halo='#f7f4ec', street='#5c564b', street_halo='#ffffff',
        water_text='#3f6f8d', water_halo='#cfe3ee', park_text='#4f7540', number='#9a917f',
        road_text_dark='#ffffff', shield_text='#3f3b34',
    ),
    'dark': dict(
        name='Novi Sad Night',
        land='#1a1e25', residential='#1f242c', commercial='#262329', industrial='#20242a',
        education='#25241f', hospital='#2b2226', cemetery='#1f2822', military='#23231f',
        construction='#25241f', pitch='#22332a', stadium='#263a2f',
        farmland='#1c2124', grass='#1e2a24', wood='#1b2a22', forest_low='#1c2a22', scrub='#1e2923',
        wetland='#1b2a2d', sand='#2a2720', rock='#24272b', ice='#2b3138',
        park_line='#3f5e48', park_fill='#3f5e48',
        water='#0f2636', water_line='#17374c', waterway='#17374c',
        building='#262b34', building_line='#30363f',
        b3d=['#2a303a', '#333b48', '#404a5b', '#505d72'],
        road={'motorway': '#c98a5c', 'trunk': '#a8794f', 'primary': '#80674a', 'secondary': '#544c42',
              'tertiary': '#3d434d', 'minor': '#333942', 'service': '#2b3038'},
        case={'motorway': '#14171c', 'trunk': '#14171c', 'primary': '#14171c', 'secondary': '#14171c',
              'tertiary': '#15181d', 'minor': '#15181d', 'service': '#171a20'},
        path='#4c4a45', pedestrian='#2a2f37', rail='#4b515b', rail_dash='#1a1e25', tram='#3f454f',
        ferry='#2f5a74', runway='#272c34',
        border='#7d6b8e', border_halo='#241f2a', sub_border='#4f4659',
        hill_shadow='#000000', hill_light='#5a6472', hill_accent='#0d1014',
        text='#e6e0d3', text2='#c4bcad', text3='#8d8779', halo='#15181d', street='#a9a294', street_halo='#1a1e25',
        water_text='#6fa7c6', water_halo='#0f2636', park_text='#7fa58a', number='#6b675e',
        road_text_dark='#ffffff', shield_text='#d8d2c6',
    ),
}

# --- label languages ---------------------------------------------------------------------------
# Serbian is written in two scripts. `name` holds the local spelling (Cyrillic in Serbia),
# `name:sr-Latn` the Latin one, which also carries Serbian exonyms abroad (Beč = Vienna).
# The page swaps these expressions at runtime on every layer tagged with metadata "ns:label".
# Where OSM has no Latin spelling yet, the style transliterates the Cyrillic name itself: Serbian
# Cyrillic maps one-to-one onto Latin, so a chain of split/join expressions is enough.
CYR = dict(zip('АБВГДЂЕЖЗИЈКЛЉМНЊОПРСТЋУФХЦЧЏШабвгдђежзијклљмнњопрстћуфхцчџш',
               ['A','B','V','G','D','Đ','E','Ž','Z','I','J','K','L','Lj','M','N','Nj','O','P','R','S','T','Ć','U','F','H','C','Č','Dž','Š',
                'a','b','v','g','d','đ','e','ž','z','i','j','k','l','lj','m','n','nj','o','p','r','s','t','ć','u','f','h','c','č','dž','š']))


def to_latin(expr):
    for c, l in CYR.items():
        expr = ['join', ['split', expr, c], l]
    return expr


# names in other Cyrillic alphabets (Bulgarian, Ukrainian...) must not be half-converted: use English there
FOREIGN = ['any'] + [['in', c, ['to-string', ['get', 'name']]] for c in 'ЪЫЬЙЩЮЯЭІЇЄҐъыьйщюяэіїєґѓќѕ']
LOCAL = ['case', FOREIGN, ['coalesce', ['get', 'name:en'], ['get', 'name']], ['get', 'name']]



def first(expr):
    """'Jadransko more / Mare Adriatico / Deti Adriatik' -> the first name only"""
    return ['to-string', ['at', 0, ['split', ['to-string', expr], ' / ']]]


LANG = {
    'latin':    ['coalesce', ['get', 'name:sr-Latn'], to_latin(['to-string', ['coalesce', ['get', 'name:sr'], LOCAL]])],
    'cyrillic': ['coalesce', ['get', 'name:sr'], ['get', 'name']],
    'english':  ['coalesce', ['get', 'name:en'], ['get', 'name:sr-Latn'], ['get', 'name']],
}

REG, BOLD, ITAL = ['PT Sans Regular'], ['PT Sans Bold'], ['PT Sans Italic']
NARROW, NARROWB = ['PT Sans Narrow Regular'], ['PT Sans Narrow Bold']
WATERF = ['PT Serif Italic']

# road classes: draw order, first zoom, width (px) at chosen zooms
ROADS = {
    'motorway':  dict(rank=7, minz=5,  w={5: .8, 8: 1.8, 11: 3.4, 13: 6, 15: 12, 18: 36}),
    'trunk':     dict(rank=6, minz=6,  w={6: .6, 8: 1.4, 11: 2.8, 13: 5, 15: 10.5, 18: 32}),
    'primary':   dict(rank=5, minz=7,  w={7: .4, 9: 1.1, 11: 2.2, 13: 4.4, 15: 9.5, 18: 30}),
    'secondary': dict(rank=4, minz=9,  w={9: .4, 11: 1.5, 13: 3.6, 15: 8.5, 18: 27}),
    'tertiary':  dict(rank=3, minz=10, w={10: .3, 12: 1.4, 13: 2.8, 15: 7.5, 18: 24}),
    'minor':     dict(rank=2, minz=12, w={12: .4, 13: 1.2, 15: 5, 18: 18}),
    'service':   dict(rank=1, minz=14, w={14: .5, 15: 2, 18: 9}),
}
ORDER = list(ROADS)
CASE_EXTRA = {5: 0, 8: .6, 11: 1, 13: 1.4, 15: 2, 18: 3}


def lerp(stops, z):
    ks = sorted(stops)
    if z < ks[0]: return 0
    if z >= ks[-1]: return stops[ks[-1]]
    for a, b in zip(ks, ks[1:]):
        if a <= z <= b:
            t = (z - a) / (b - a)
            return stops[a] + (stops[b] - stops[a]) * t


def cls(values, default):
    """['match', class, ...] over road classes."""
    out = ['match', ['get', 'class']]
    for k, v in values.items(): out += [k, v]
    return out + [default]


def road_width(case=False):
    zs = [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18]
    out = ['interpolate', ['exponential', 1.5], ['zoom']]
    for z in zs:
        vals = {}
        for c, d in ROADS.items():
            w = lerp(d['w'], z) if z >= d['minz'] else 0
            vals[c] = round(w + (lerp(CASE_EXTRA, z) * (0.6 if c in ('service', 'minor') else 1) if case and w else 0), 2)
        out += [z, cls(vals, 0)]
    return out


def zi(*stops, base=1):
    e = ['interpolate', ['linear'] if base == 1 else ['exponential', base], ['zoom']]
    return e + list(stops)


def label(id, src, size, color, halo, font=REG, hw=1.4, minz=None, maxz=None, filt=None, extra=None, paint=None, tag='name'):
    lay = {'text-field': LANG['latin'], 'text-font': font, 'text-size': size, 'text-max-width': 8}
    lay.update(extra or {})
    pt = {'text-color': color, 'text-halo-color': halo, 'text-halo-width': hw, 'text-halo-blur': .4}
    pt.update(paint or {})
    l = {'id': id, 'type': 'symbol', 'source': 'planet', 'source-layer': src, 'layout': lay, 'paint': pt,
         'metadata': {'ns:label': tag}}
    if minz is not None: l['minzoom'] = minz
    if maxz is not None: l['maxzoom'] = maxz
    if filt is not None: l['filter'] = filt
    return l


def fill(id, src, color, minz=None, maxz=None, filt=None, op=None, extra=None):
    p = {'fill-color': color}
    if op is not None: p['fill-opacity'] = op
    p.update(extra or {})
    l = {'id': id, 'type': 'fill', 'source': 'planet', 'source-layer': src, 'paint': p}
    if minz is not None: l['minzoom'] = minz
    if maxz is not None: l['maxzoom'] = maxz
    if filt is not None: l['filter'] = filt
    return l


def line(id, src, color, width, minz=None, filt=None, extra=None, layout=None, maxz=None):
    l = {'id': id, 'type': 'line', 'source': 'planet', 'source-layer': src,
         'layout': {'line-cap': 'round', 'line-join': 'round', **(layout or {})},
         'paint': {'line-color': color, 'line-width': width, **(extra or {})}}
    if minz is not None: l['minzoom'] = minz
    if maxz is not None: l['maxzoom'] = maxz
    if filt is not None: l['filter'] = filt
    return l


def poi(id, src, minz, icons, sort, theme, text_minz=None, filt=None, default='dot'):
    """POIs share one recipe: badge icon by class, narrow label under it, priority by sort key."""
    t = THEMES[theme]
    icon = ['match', ['get', 'class']]
    for name, classes in icons.items(): icon += [classes, name]
    icon.append(default)
    f = ['!=', ['get', 'access'], 'no']
    if filt: f = ['all', f, filt]
    return {'id': id, 'type': 'symbol', 'source': 'planet', 'source-layer': src, 'minzoom': minz, 'filter': f,
            'metadata': {'ns:label': 'poi', 'ns:group': 'poi'},
            'layout': {
                'icon-image': icon, 'icon-size': zi(13, .7, 15, .85, 17, 1.05), 'icon-padding': 3,
                'symbol-sort-key': sort,
                'text-field': LANG['latin'], 'text-font': NARROW, 'text-size': zi(14, 11, 17, 13),
                'text-anchor': 'top', 'text-offset': [0, .85], 'text-optional': True, 'text-max-width': 8,
                'text-padding': 4},
            'paint': {'text-color': t['text2'], 'text-halo-color': t['halo'], 'text-halo-width': 1.3,
                      'text-opacity': ['step', ['zoom'], 0, text_minz or minz + .6, 1]}}


def build(theme):
    t = THEMES[theme]
    not_built = ['all', ['!=', ['get', 'construction'], True]]
    brunnel = lambda v: ['==', ['get', 'brunnel'], v]
    surface_road = ['all', *not_built[1:], ['!', ['in', ['get', 'brunnel'], ['literal', ['bridge', 'tunnel']]]],
                    ['in', ['get', 'class'], ['literal', ORDER]]]
    sortkey = {'line-sort-key': cls({c: d['rank'] for c, d in ROADS.items()}, 0)}
    fill_c, case_c = cls(t['road'], t['road']['minor']), cls(t['case'], t['case']['minor'])

    L = [{'id': 'land', 'type': 'background', 'paint': {'background-color': t['land']}}]

    # --- land cover: broad at low zoom, detailed as it earns its space
    L += [
        fill('landcover-forest-low', 'forest', t['forest_low'], 0, 9, op=zi(3, .6, 8, 1)),
        fill('landcover-scrub-low', 'scrub', t['scrub'], 0, 9, op=.6),
        fill('landcover-farmland', 'farmland', t['farmland'], 8, op=zi(8, 0, 10, 1)),
        fill('landcover-grass', 'grass', t['grass'], 7, op=zi(7, .5, 11, 1),
             filt=['!=', ['get', 'class'], 'golf_course']),
        fill('landcover-wood', 'wood', t['wood'], 7, op=zi(7, .6, 11, 1)),
        fill('landcover-wetland', 'wetland', t['wetland'], 9),
        fill('landcover-sand', 'sand', t['sand'], 9),
        fill('landcover-rock', 'rock', t['rock'], 9),
        fill('landcover-ice', 'ice', t['ice'], 3),
        fill('landuse-residential', 'residential', t['residential'], 8, op=zi(8, .4, 11, 1, 15, .7)),
        fill('landuse-commercial', 'commercial', t['commercial'], 11),
        fill('landuse-industrial', 'industrial', t['industrial'], 10),
        fill('landuse-education', 'education', t['education'], 12, op=.8),
        fill('landuse-hospital', 'hospital', t['hospital'], 12),
        fill('landuse-military', 'military', t['military'], 11),
        fill('landuse-cemetery', 'cemetery', t['cemetery'], 11),
        fill('landuse-construction', 'construction', t['construction'], 13),
        fill('landuse-pitch', 'leisure', t['pitch'], 13,
             filt=['match', ['get', 'class'], ['pitch', 'track', 'playground'], True, False],
             extra={'fill-outline-color': t['stadium']}),
        fill('landuse-stadium', 'leisure', t['stadium'], 12, filt=['==', ['get', 'class'], 'stadium']),
        fill('protected-fill', 'protected_area', t['park_fill'], 6, op=zi(6, .10, 12, .06)),
        line('protected-outline', 'protected_area', t['park_line'], zi(6, .6, 14, 1.6), 7,
             extra={'line-dasharray': [3, 2], 'line-opacity': .7}, layout={'line-cap': 'butt'}),
        {'id': 'hillshade', 'type': 'hillshade', 'source': 'terrain-shade', 'maxzoom': 16,
         'paint': {'hillshade-shadow-color': t['hill_shadow'], 'hillshade-highlight-color': t['hill_light'],
                   'hillshade-accent-color': t['hill_accent'], 'hillshade-illumination-direction': 320,
                   'hillshade-exaggeration': zi(5, .35, 9, .32, 11, .2, 13, .07, 15, 0)}},
    ]

    # --- water
    L += [
        line('waterway-river', 'waterway', t['waterway'], zi(5, .5, 9, 1.4, 12, 2, 15, 4, 18, 10, base=1.4), 5,
             filt=['match', ['get', 'class'], ['river', 'canal'], True, False]),
        line('waterway-stream', 'waterway', t['waterway'], zi(12, .5, 15, 1.4, 18, 4, base=1.4), 12,
             filt=['all', ['match', ['get', 'class'], ['stream', 'drain', 'ditch'], True, False],
                   ['!=', ['get', 'intermittent'], True]]),
        fill('water', 'water', t['water'], filt=['!=', ['get', 'intermittent'], True]),
        fill('water-intermittent', 'water', t['water'], 9, filt=['==', ['get', 'intermittent'], True], op=.5),
        fill('pier', 'pier', t['land'], 13, filt=['==', ['geometry-type'], 'Polygon']),
        fill('aviation-area', 'aviation', t['runway'], 11, filt=['==', ['geometry-type'], 'Polygon']),
        line('aviation-line', 'aviation_line', t['runway'], zi(10, 1, 14, 12, 18, 60, base=1.5), 10,
             layout={'line-cap': 'butt'}),
    ]

    # --- buildings (flat). The 3D version is a separate layer, switched on by the page.
    L += [
        fill('building', 'building', t['building'], 13, filt=['!=', ['get', 'underground'], True],
             op=zi(13, 0, 13.6, .9), extra={'fill-outline-color': t['building_line']}),
    ]

    # --- transport: tunnels, ground, rail, bridges. One casing and one fill layer per level:
    #     class decides colour, width and draw order through expressions, not through 20 layers.
    dash_c = [2, 1.2]
    L += [
        line('tunnel-case', 'road', case_c, road_width(True), 11,
             filt=['all', *not_built[1:], brunnel('tunnel')], layout={**sortkey, 'line-cap': 'butt'},
             extra={'line-dasharray': dash_c, 'line-opacity': .7}),
        line('tunnel-fill', 'road', fill_c, road_width(), 11, filt=['all', *not_built[1:], brunnel('tunnel')],
             layout=sortkey, extra={'line-opacity': .45}),
        line('path', 'pathway', t['path'], zi(14, .7, 16, 1.4, 18, 3), 14,
             filt=['all', *not_built[1:], ['match', ['get', 'class'], ['platform', 'corridor'], False, True]],
             layout={'line-cap': 'butt'},
             extra={'line-dasharray': ['match', ['get', 'class'], 'steps', ['literal', [.6, .5]], ['literal', [2.2, 1.4]]]}),
        line('pedestrian-street', 'pedestrian', t['pedestrian'], zi(13, 1.5, 15, 5, 18, 16, base=1.5), 13,
             filt=['match', ['geometry-type'], ['LineString', 'MultiLineString'], True, False]),
        line('road-construction', 'road', t['case']['tertiary'], zi(12, 1, 16, 5), 12,
             filt=['==', ['get', 'construction'], True], layout={'line-cap': 'butt'},
             extra={'line-dasharray': [1.5, 1.5], 'line-opacity': .6}),
        line('road-case', 'road', case_c, road_width(True), 5, filt=surface_road, layout=sortkey,
             extra={'line-opacity': zi(5, 0, 8, .8, 11, 1)}),
        line('road-fill', 'road', fill_c, road_width(), 5, filt=surface_road, layout=sortkey),
        line('rail', 'railway', t['rail'], zi(8, .5, 12, 1.2, 15, 2.6, 18, 5), 8,
             filt=['all', *not_built[1:], ['==', ['get', 'class'], 'rail'], ['!=', ['get', 'brunnel'], 'tunnel'],
                   ['!', ['has', 'service']]], layout={'line-cap': 'butt'}),
        line('rail-dash', 'railway', t['rail_dash'], zi(12, .6, 15, 1.5, 18, 3.2), 12,
             filt=['all', *not_built[1:], ['==', ['get', 'class'], 'rail'], ['!=', ['get', 'brunnel'], 'tunnel'],
                   ['!', ['has', 'service']]],
             layout={'line-cap': 'butt'}, extra={'line-dasharray': [4, 4]}),
        line('rail-siding', 'railway', t['rail'], zi(13, .5, 18, 1.6), 13,
             filt=['all', *not_built[1:], ['==', ['get', 'class'], 'rail'], ['has', 'service']],
             layout={'line-cap': 'butt'}, extra={'line-opacity': .7}),
        line('ferry', 'ferry', t['ferry'], zi(8, .8, 14, 1.6), 8, extra={'line-dasharray': [3, 2.5]},
             layout={'line-cap': 'butt'}),
        line('bridge-case', 'road', case_c, road_width(True), 12, filt=['all', *not_built[1:], brunnel('bridge')],
             layout={**sortkey, 'line-cap': 'butt'}),
        line('bridge-fill', 'road', fill_c, road_width(), 12, filt=['all', *not_built[1:], brunnel('bridge')],
             layout=sortkey),
        {'id': 'oneway', 'type': 'symbol', 'source': 'planet', 'source-layer': 'road', 'minzoom': 16,
         'filter': ['==', ['get', 'oneway'], True],
         'layout': {'symbol-placement': 'line', 'symbol-spacing': 140, 'icon-image': 'oneway',
                    'icon-rotation-alignment': 'map', 'icon-size': zi(16, .7, 18, 1)},
         'paint': {'icon-opacity': .8}},
    ]

    # --- boundaries
    L += [
        line('border-sub', 'sub_border', t['sub_border'], zi(5, .5, 10, 1.4), 5,
             filt=['all', ['<=', ['get', 'admin_level'], 40], ['!=', ['get', 'maritime'], True]],
             layout={'line-cap': 'butt'}, extra={'line-dasharray': [3, 2]}),
        line('border-halo', 'country_border', t['border_halo'], zi(3, 2.5, 8, 6, 12, 9), 3,
             filt=['!=', ['get', 'maritime'], True], extra={'line-opacity': .55}),
        line('border-country', 'country_border', t['border'], zi(2, .6, 6, 1.4, 12, 2.4), 2,
             filt=['!=', ['get', 'maritime'], True]),
    ]

    # --- 3D buildings (hidden until the page switches to 3D). Colour follows height.
    hgt = ['coalesce', ['get', 'height'], 6]
    L.append({'id': 'building-3d', 'type': 'fill-extrusion', 'source': 'planet', 'source-layer': 'building',
              'minzoom': 13, 'filter': ['!=', ['get', 'underground'], True],
              'layout': {'visibility': 'none'},
              'paint': {
                  'fill-extrusion-color': ['interpolate', ['linear'], hgt, 0, t['b3d'][0], 15, t['b3d'][1],
                                           30, t['b3d'][2], 60, t['b3d'][3]],
                  'fill-extrusion-height': zi(13, 0, 14, hgt),
                  'fill-extrusion-base': zi(13, 0, 14, ['coalesce', ['get', 'height_min'], 0]),
                  'fill-extrusion-opacity': .95, 'fill-extrusion-vertical-gradient': True}})

    # --- labels, lowest priority first (later layers win collisions)
    c, h = t['text'], t['halo']
    street_size = zi(12, 9.5, 14, 11, 16, 13, 18, 15)
    L += [
        label('house-number', 'building_number', 10, t['number'], h, NARROW, 1, 17, extra={'text-field': ['get', 'number']}, tag=None),
        label('street-path', 'pathway_label', zi(16, 10.5, 18, 12.5), t['text3'], h, ITAL, 1.2, 16,
              extra={'symbol-placement': 'line', 'text-max-angle': 30}),
        label('street-minor', 'road_label', street_size, t['street'], t['street_halo'], REG, 1.6, 14,
              filt=['match', ['get', 'class'], ['minor', 'service'], True, False],
              extra={'symbol-placement': 'line', 'text-max-angle': 32, 'symbol-spacing': 300}),
        label('street-pedestrian', 'pedestrian_label', street_size, t['text2'], t['street_halo'], REG, 1.6, 14,
              filt=['match', ['geometry-type'], ['LineString', 'MultiLineString'], True, False],
              extra={'symbol-placement': 'line', 'text-max-angle': 32}),
        label('street-major', 'road_label', zi(12, 10, 14, 12, 16, 14, 18, 16), t['text2'], t['street_halo'], REG, 1.8, 12,
              filt=['match', ['get', 'class'], ['tertiary', 'secondary', 'primary', 'trunk'], True, False],
              extra={'symbol-placement': 'line', 'text-max-angle': 32, 'symbol-spacing': 350,
                     'symbol-sort-key': ['match', ['get', 'class'], 'trunk', 1, 'primary', 2, 'secondary', 3, 4]}),
        label('stream-label', 'water_label', zi(13, 10, 17, 13), t['water_text'], t['water_halo'], WATERF, 1, 13,
              filt=['match', ['get', 'class'], ['stream', 'drain', 'canal', 'ditch'], True, False],
              extra={'symbol-placement': 'line', 'text-letter-spacing': .05, 'symbol-spacing': 400}),
        label('water-label-river', 'water_label', zi(9, 11, 12, 14, 15, 18), t['water_text'], t['water_halo'], WATERF, 1.2, 9,
              filt=['==', ['get', 'class'], 'river'],
              extra={'symbol-placement': 'line', 'text-letter-spacing': .12, 'symbol-spacing': 500, 'text-max-angle': 40}),
        label('water-label-lake', 'water_centroid', zi(5, 10, 9, 13, 14, 16), t['water_text'], t['water_halo'], WATERF, 1.2, 5,
              filt=['match', ['get', 'class'], ['lake', 'reservoir', 'sea', 'ocean', 'bay', 'strait'], True, False],
              extra={'text-letter-spacing': .05, 'symbol-sort-key': ['get', 'rank']}),
        label('protected-label', 'protected_area_major_label', zi(7, 10.5, 12, 13), t['park_text'], h, ITAL, 1.4, 7,
              extra={'text-letter-spacing': .03}),
        label('park-label', 'protected_area_minor_label', zi(13, 10.5, 17, 13), t['park_text'], h, ITAL, 1.4, 13),
        # refs in stretchable shields: motorways green, other numbered roads outlined
        label('shield-motorway', 'road_label', 11, t['road_text_dark'], t['road_text_dark'], BOLD, 0, 7,
              filt=['all', ['has', 'ref'], ['==', ['get', 'class'], 'motorway'], ['<=', ['get', 'ref_length'], 5]],
              extra={'text-field': ['get', 'ref'], 'icon-image': 'shield-motorway', 'icon-text-fit': 'both',
                     'symbol-placement': ['step', ['zoom'], 'point', 10, 'line'], 'symbol-spacing': 400,
                     'icon-padding': zi(7, 26, 10, 6),
                     'icon-rotation-alignment': 'viewport', 'text-rotation-alignment': 'viewport'}, tag=None),
        label('shield-road', 'road_label', 10.5, t['shield_text'], t['shield_text'], REG, 0, 9,
              filt=['all', ['has', 'ref'], ['match', ['get', 'class'], ['trunk', 'primary', 'secondary'], True, False],
                    ['<=', ['get', 'ref_length'], 5]],
              extra={'text-field': ['get', 'ref'], 'icon-image': 'shield-road', 'icon-text-fit': 'both',
                     'symbol-placement': ['step', ['zoom'], 'point', 10, 'line'], 'symbol-spacing': 450,
                     'icon-padding': zi(9, 26, 12, 6),
                     'icon-rotation-alignment': 'viewport', 'text-rotation-alignment': 'viewport'}, tag=None),
    ]

    # --- POIs. Zoom entry and priority: landmarks first, then services, then food and shops.
    L += [
        poi('poi-food', 'poi_food', 16, {'cafe': ['cafe', 'ice_cream'], 'bar': ['bar', 'pub', 'biergarten'],
                                         'restaurant': ['restaurant', 'food_court', 'canteen', 'fast_food']}, 90, theme),
        poi('poi-shopping', 'poi_shopping', 15, {'shop': ['malls', 'mixture', 'books', 'clothes']}, 80, theme,
            filt=['all', ['==', ['get', 'class'], 'malls'], ['any', ['==', ['get', 'subclass'], 'department_store'], ['>=', ['zoom'], 16]],
                  ['!=', ['get', 'subclass'], 'kiosk'], ['!', ['in', 'kiosk', ['downcase', ['to-string', ['get', 'name']]]]],
                  ['!', ['in', 'киоск', ['downcase', ['to-string', ['get', 'name']]]]]]),
        poi('poi-lodging', 'poi_accommodation', 15.5, {'hotel': ['hotel', 'hostel', 'guest_house', 'motel', 'apartment']}, 70, theme,
            filt=['match', ['get', 'class'], ['hotel', 'hostel'], True, False]),
        poi('poi-bus', 'poi_station', 16, {'bus': ['bus']}, 60, theme, filt=['==', ['get', 'class'], 'bus'], text_minz=17),
        poi('poi-health', 'poi_healthcare', 14, {'hospital': ['hospital', 'clinic'], 'pharmacy': ['pharmacy']}, 50, theme,
            filt=['any', ['==', ['get', 'class'], 'hospital'],
                  ['all', ['>=', ['zoom'], 16], ['match', ['get', 'class'], ['pharmacy', 'clinic'], True, False]]]),
        poi('poi-education', 'poi_education', 14, {'university': ['university', 'college', 'research_institute'],
                                                   'school': ['school', 'kindergarten']}, 40, theme,
            filt=['any', ['==', ['get', 'class'], 'university'],
                  ['all', ['>=', ['zoom'], 15], ['match', ['get', 'class'], ['college', 'school'], True, False]]]),
        poi('poi-tourism', 'poi_tourism', 14, {'castle': ['castle', 'city_gate', 'ruins', 'manor'], 'worship': ['church'],
                                               'monument': ['memorial', 'tomb'], 'viewpoint': ['viewpoint', 'tower', 'observatory'],
                                               'attraction': ['attraction', 'zoo', 'theme_park', 'aquarium']}, 20, theme,
            filt=['any', ['match', ['get', 'class'], ['castle', 'church', 'attraction', 'viewpoint', 'zoo', 'city_gate'], True, False],
                  ['all', ['>=', ['zoom'], 16.5], ['match', ['get', 'class'], ['memorial', 'ruins', 'manor', 'tower'], True, False]]]),
        poi('poi-culture', 'poi_culture', 13.5, {'museum': ['museum', 'gallery', 'exhibition_centre'],
                                                 'theatre': ['theatre', 'cinema', 'arts_centre'], 'library': ['library'],
                                                 'worship': ['place_of_worship', 'monastery'],
                                                 'monument': ['monument', 'artwork']}, 10, theme,
            filt=['any', ['match', ['get', 'class'], ['museum', 'theatre', 'monastery', 'gallery'], True, False],
                  ['all', ['>=', ['zoom'], 15], ['match', ['get', 'class'], ['place_of_worship', 'cinema', 'library', 'monument', 'arts_centre'], True, False]]]),
        poi('poi-rail', 'poi_station', 12, {'rail': ['railway']}, 5, theme, filt=['==', ['get', 'class'], 'railway']),
    ]

    # --- places: hierarchy by rank, size and case; the city never loses to its own suburbs
    up = {'text-transform': 'uppercase'}
    L += [
        label('island', 'island_label', zi(12, 10, 15, 13), t['text3'], h, ITAL, 1.3, 12),
        label('place-neighbourhood', 'place_label', zi(13, 10.5, 16, 13), t['text3'], h, NARROW, 1.4, 13, 17,
              filt=['match', ['get', 'class'], ['neighbourhood', 'quarter'], True, False],
              extra={**up, 'text-letter-spacing': .12, 'symbol-sort-key': ['get', 'rank']}),
        label('place-suburb', 'place_label', zi(11, 10.5, 15, 14), t['text3'], h, NARROWB, 1.6, 11, 16,
              filt=['==', ['get', 'class'], 'suburb'], extra={**up, 'text-letter-spacing': .14, 'symbol-sort-key': ['get', 'rank']}),
        label('place-village', 'place_label', zi(10, 10, 14, 14), t['text2'], h, REG, 1.4, 10,
              filt=['match', ['get', 'class'], ['village', 'hamlet', 'isolated_dwelling'],
                    ['case', ['==', ['get', 'class'], 'village'], True, ['>=', ['zoom'], 13]], False],
              extra={'symbol-sort-key': ['get', 'rank']}),
        label('place-town', 'town_label', zi(7, 10.5, 10, 13, 14, 17), c, h, REG, 1.5, 7, 16,
              filt=['any', ['>=', ['zoom'], 9], ['<=', ['get', 'rank'], 4]],
              extra={'symbol-sort-key': ['get', 'rank'], 'text-padding': 6}),
        label('place-city', 'city_label',
              ['interpolate', ['linear'], ['zoom'],
               3, ['match', ['get', 'rank'], [1], 12, 10],
               7, ['match', ['get', 'rank'], [1], 17, [2, 3], 14, 12],
               11, ['match', ['get', 'rank'], [1], 26, [2, 3], 22, 18],
               14, 28],
              c, h, BOLD, 1.8, 3, 15,
              filt=['any', ['>=', ['zoom'], 6], ['<=', ['get', 'rank'], 1], ['==', ['get', 'capital'], 20]],
              extra={'symbol-sort-key': ['get', 'rank'], 'text-padding': 8, 'text-letter-spacing': .01}),
        label('country', 'country_label',
              ['interpolate', ['linear'], ['zoom'], 1, ['case', ['<=', ['get', 'rank'], 1], 11, 9], 6, ['case', ['<=', ['get', 'rank'], 2], 20, 15]],
              t['border'], h, BOLD, 1.6, 1, 8, filt=['any', ['<=', ['get', 'rank'], 3], ['>=', ['zoom'], 6]], extra={**up, 'text-letter-spacing': .18, 'text-max-width': 7,
                                                      'symbol-sort-key': ['get', 'rank']}),
    ]

    return {
        'version': 8,
        'name': t['name'],
        'metadata': {'author': 'Stefan Nikolić', 'license-data': '© MapTiler © OpenStreetMap contributors',
                     'ns:languages': LANG, 'ns:theme': theme},
        'center': [19.845, 45.252], 'zoom': 12.6, 'bearing': 0, 'pitch': 0,
        'light': {'anchor': 'map', 'position': [1.4, 210, 40], 'intensity': .24 if theme == 'light' else .2,
                  'color': '#fff8ec' if theme == 'light' else '#dde3ee'},
        'sources': {
            'planet': {'type': 'vector', 'url': 'https://api.maptiler.com/tiles/v4/tiles.json'},
            'terrain-shade': {'type': 'raster-dem', 'url': 'https://api.maptiler.com/tiles/terrain-rgb-v2/tiles.json'},
            'terrain': {'type': 'raster-dem', 'url': 'https://api.maptiler.com/tiles/terrain-rgb-v2/tiles.json'},
        },
        'glyphs': 'https://api.maptiler.com/fonts/{fontstack}/{range}.pbf',
        'sprite': 'SPRITE_URL',
        'layers': L,
    }


def pretty(s):
    """One property per line: long expressions stay on one line, so diffs in Git stay readable."""
    dump = lambda o: json.dumps(o, ensure_ascii=False)
    head = ',\n'.join(f'  {dump(k)}: {dump(v)}' for k, v in s.items() if k != 'layers')
    layers = []
    for l in s['layers']:
        rows = []
        for k, v in l.items():
            if k in ('layout', 'paint') and v:
                rows.append(f'      {dump(k)}: {{\n' + ',\n'.join(f'        {dump(a)}: {dump(b)}' for a, b in v.items()) + '\n      }')
            else:
                rows.append(f'      {dump(k)}: {dump(v)}')
        layers.append('    {\n' + ',\n'.join(rows) + '\n    }')
    return '{\n' + head + ',\n  "layers": [\n' + ',\n'.join(layers) + '\n  ]\n}\n'


LANG.update({k: first(v) for k, v in LANG.items()})

for th in THEMES:
    s = build(th)
    p = os.path.join(OUT, f'{th}.json')
    with open(p, 'w', encoding='utf-8') as f:
        f.write(pretty(s))
    print(th, len(s['layers']), 'layers', os.path.getsize(p) // 1024, 'KB')
