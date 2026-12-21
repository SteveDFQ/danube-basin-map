"""Danube basin poster: builds a QGIS project + print layout and exports it.
Run with QGIS' python-qgis-ltr.bat:  poster.py <dpi> [out_prefix]
"""
import os, sys, math
from qgis.core import (QgsApplication, QgsProject, QgsRasterLayer, QgsVectorLayer, QgsCoordinateReferenceSystem,
    QgsRectangle, QgsPrintLayout, QgsLayoutItemMap, QgsLayoutItemLabel, QgsLayoutItemPicture, QgsLayoutItemScaleBar,
    QgsLayoutItemShape, QgsLayoutPoint, QgsLayoutSize, QgsUnitTypes, QgsLayoutExporter, QgsTextFormat,
    QgsTextBufferSettings, QgsPalLayerSettings, QgsVectorLayerSimpleLabeling, QgsProperty, QgsSymbol, QgsLineSymbol,
    QgsFillSymbol, QgsMarkerSymbol, QgsSingleSymbolRenderer, QgsRuleBasedRenderer, QgsFeatureRequest,
    QgsSimpleLineSymbolLayer, QgsSimpleFillSymbolLayer, QgsCubicRasterResampler, QgsBilinearRasterResampler,
    QgsLayoutItemMapGrid, QgsLayoutMeasurement, QgsTextBackgroundSettings, QgsLayoutItemMapOverview, Qgis,
    QgsLabelLineSettings, QgsRuleBasedLabeling, QgsSymbolLayer, QgsLabelThinningSettings, QgsLayoutRenderContext)
from qgis.PyQt.QtGui import QColor, QFont, QFontDatabase
from qgis.PyQt.QtCore import Qt

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
DPI = int(sys.argv[1]) if len(sys.argv) > 1 else 72
OUT = sys.argv[2] if len(sys.argv) > 2 else f'out/danube_poster_{DPI}dpi'
os.makedirs('out', exist_ok=True)

qgs = QgsApplication([], False); qgs.initQgis()
fams = QFontDatabase().families()
SANS = 'Lato' if 'Lato' in fams else ('LatoWeb' if 'LatoWeb' in fams else 'Segoe UI')
SERIF = 'Georgia'
print('fonts:', SANS, SERIF)

PROJ = '+proj=laea +lat_0=46 +lon_0=19 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs'
crs = QgsCoordinateReferenceSystem.fromProj(PROJ)
prj = QgsProject.instance(); prj.setCrs(crs); prj.setTitle('Danube River Basin')
prj.setFileName(os.path.join(ROOT, 'danube_poster.qgz'))

PAPER = '#f3f0e8'; WATER = '#cedde7'; RIVER = '#3a6d96'; RIVERLAB = '#24577f'; INK = '#2d3740'; MUTED = '#7b7c74'; EARTH = '#6b543c'

def fmt(family, size, color, bold=False, italic=False, spacing=0.0, buf=None, weight=None):
    f = QFont(family); f.setBold(bold); f.setItalic(italic)
    if weight is not None: f.setWeight(weight)
    if spacing: f.setLetterSpacing(QFont.AbsoluteSpacing, spacing)
    t = QgsTextFormat(); t.setFont(f); t.setSize(size); t.setSizeUnit(QgsUnitTypes.RenderPoints); t.setColor(QColor(color))
    if buf:
        b = QgsTextBufferSettings(); b.setEnabled(True); b.setSize(buf[0]); b.setSizeUnit(QgsUnitTypes.RenderMillimeters)
        b.setColor(QColor(buf[1])); b.setOpacity(buf[2]); t.setBuffer(b)
    return t

def vlayer(path, layer, name):
    l = QgsVectorLayer(f'{path}|layername={layer}', name, 'ogr')
    assert l.isValid(), (path, layer)
    return l

# ---------------- layers ----------------
relief = QgsRasterLayer('data/proc/relief_rgb.tif', 'Shaded relief (Copernicus GLO-90)')
relief.resampleFilter().setZoomedInResampler(QgsCubicRasterResampler())
relief.resampleFilter().setZoomedOutResampler(QgsBilinearRasterResampler())
relief.resampleFilter().setMaxOversampling(2.0)

lakes = vlayer('data/lakes.gpkg', 'lakes', 'Lakes')
lakes.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple({'color': WATER, 'outline_color': '#9db6c8', 'outline_width': '0.12'})))
lakes_eu = vlayer('data/lakes_eu.gpkg', 'lakes_eu', 'Lakes (Europe)')
lakes_eu.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple({'color': WATER, 'outline_color': '#9db6c8', 'outline_width': '0.12'})))

borders = vlayer('data/borders.gpkg', 'borders', 'Borders')
bl = QgsLineSymbol.createSimple({'color': '#55504a', 'width': '0.32', 'line_style': 'dash', 'use_custom_dash': '1',
                                 'customdash': '2.2;1.1', 'customdash_unit': 'MM', 'capstyle': 'round'})
bl.setOpacity(0.55)
borders.setRenderer(QgsSingleSymbolRenderer(bl))

rivers = vlayer('data/rivers_laea.gpkg', 'rivers', 'Rivers (HydroRIVERS)')
rivers.setSubsetString('"DIS_AV_CMS" >= 6')
rs = QgsLineSymbol.createSimple({'color': RIVER, 'capstyle': 'round', 'joinstyle': 'round'})
rs.symbolLayer(0).setDataDefinedProperty(QgsSymbolLayer.PropertyStrokeWidth,
                                         QgsProperty.fromExpression('0.09 + 0.025*sqrt("DIS_AV_CMS")'))
rr = QgsSingleSymbolRenderer(rs)
rr.setOrderBy(QgsFeatureRequest.OrderBy([QgsFeatureRequest.OrderByClause('DIS_AV_CMS', True)])); rr.setOrderByEnabled(True)
rivers.setRenderer(rr)

basin = vlayer('data/basin_laea.gpkg', 'basin', 'Danube basin boundary')
glow = QgsSimpleLineSymbolLayer(QColor(255, 255, 255, 110), 1.6)
edge = QgsSimpleLineSymbolLayer(QColor('#5e4b38'), 0.45)
edge.setPenJoinStyle(Qt.RoundJoin); glow.setPenJoinStyle(Qt.RoundJoin)
bs = QgsFillSymbol(); bs.deleteSymbolLayer(0); bs.appendSymbolLayer(glow); bs.appendSymbolLayer(edge)
basin.setRenderer(QgsSingleSymbolRenderer(bs))

# river labels
rl = vlayer('data/annot.gpkg', 'river_labels', 'River names')
rl.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol.createSimple({'color': '0,0,0,0', 'width': '0'})))
s = QgsPalLayerSettings(); s.fieldName = 'name'; s.enabled = True
s.setFormat(fmt(SERIF, 7.5, RIVERLAB, italic=True, spacing=0.6, buf=(0.6, PAPER, 0.75)))
s.placement = Qgis.LabelPlacement.Curved
s.lineSettings().setPlacementFlags(Qgis.LabelLinePlacementFlag.AboveLine | Qgis.LabelLinePlacementFlag.BelowLine | Qgis.LabelLinePlacementFlag.MapOrientation)
s.dist = 0.6; s.maxCurvedCharAngleIn = 22; s.maxCurvedCharAngleOut = -22
s.repeatDistance = 230; s.repeatDistanceUnit = QgsUnitTypes.RenderMillimeters
dd = s.dataDefinedProperties()
dd.setProperty(QgsPalLayerSettings.Size, QgsProperty.fromExpression('CASE WHEN "rank">=3 THEN 19 WHEN "rank">=2 THEN 12.5 WHEN "rank">=1.5 THEN 11 ELSE 9 END'))
dd.setProperty(QgsPalLayerSettings.FontLetterSpacing, QgsProperty.fromExpression('CASE WHEN "rank">=3 THEN 6 WHEN "rank">=2 THEN 1.5 ELSE 0.5 END'))
dd.setProperty(QgsPalLayerSettings.Priority, QgsProperty.fromExpression('CASE WHEN "rank">=3 THEN 10 WHEN "rank">=2 THEN 8 ELSE 5 END'))
s.setDataDefinedProperties(dd)
rl.setLabeling(QgsVectorLayerSimpleLabeling(s)); rl.setLabelsEnabled(True)

# annotations (mountains, plains, seas, countries)
an = vlayer('data/annot.gpkg', 'annot', 'Annotations')
an.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple({'size': '0', 'color': '0,0,0,0', 'outline_style': 'no'})))
root = QgsRuleBasedLabeling.Rule(None)
def arule(expr, tf, wrap=True):
    st = QgsPalLayerSettings(); st.fieldName = 'text'; st.enabled = True; st.setFormat(tf)
    st.placement = Qgis.LabelPlacement.OverPoint
    st.multilineAlign = Qgis.LabelMultiLineAlignment.Center
    p = st.dataDefinedProperties()
    p.setProperty(QgsPalLayerSettings.LabelRotation, QgsProperty.fromField('rot'))
    p.setProperty(QgsPalLayerSettings.Size, QgsProperty.fromExpression('"size"*1.3'))
    st.setDataDefinedProperties(p)
    st.priority = 10; st.obstacleSettings().setIsObstacle(False)
    st.placementSettings().setOverlapHandling(Qgis.LabelOverlapHandling.AllowOverlapIfRequired)
    r = QgsRuleBasedLabeling.Rule(st); r.setFilterExpression(expr); root.appendChild(r)
arule('"kind"=\'mount\'', fmt(SERIF, 12, EARTH, spacing=5.0, buf=(0.7, '#f1ebdf', 0.55)))
arule('"kind"=\'plain\'', fmt(SERIF, 11, '#5c6b4a', italic=True, spacing=3.5, buf=(0.6, '#f1efe4', 0.5)))
arule('"kind"=\'sea\'', fmt(SERIF, 14, '#5f87a6', italic=True, spacing=6.0))
arule('"kind"=\'delta\'', fmt(SERIF, 10, RIVERLAB, italic=True, spacing=1.0, buf=(0.6, PAPER, 0.7)))
arule('"kind"=\'country\'', fmt(SANS, 10, '#66655d', spacing=4.0, buf=(0.8, PAPER, 0.6)))
an.setLabeling(QgsRuleBasedLabeling(root)); an.setLabelsEnabled(True)

# special points (source / mouth)
sp = vlayer('data/annot.gpkg', 'special', 'Source and mouth')
sm = QgsMarkerSymbol.createSimple({'name': 'circle', 'size': '2.6', 'color': '255,255,255,255', 'outline_color': RIVER, 'outline_width': '0.6'})
sp.setRenderer(QgsSingleSymbolRenderer(sm))
ss = QgsPalLayerSettings(); ss.fieldName = 'text'; ss.enabled = True
ss.setFormat(fmt(SERIF, 10.5, RIVERLAB, italic=True, buf=(0.6, PAPER, 0.8)))
ss.placement = Qgis.LabelPlacement.OrderedPositionsAroundPoint; ss.dist = 1.2
ss.multilineAlign = Qgis.LabelMultiLineAlignment.FollowPlacement
_p = ss.dataDefinedProperties(); _p.setProperty(QgsPalLayerSettings.PredefinedPositionOrder, QgsProperty.fromExpression("CASE WHEN \"text\" LIKE 'Mouth%' THEN 'B,BL,L' ELSE 'TR,R,BR' END")); ss.setDataDefinedProperties(_p)
sp.setLabeling(QgsVectorLayerSimpleLabeling(ss)); sp.setLabelsEnabled(True)

# cities
ci = vlayer('data/annot.gpkg', 'cities', 'Cities')
croot = QgsRuleBasedRenderer.Rule(None)
def crule(expr, props):
    r = QgsRuleBasedRenderer.Rule(QgsMarkerSymbol.createSimple(props)); r.setFilterExpression(expr); croot.appendChild(r)
crule('"inbasin"=1 AND "rank"=1', {'name': 'square', 'size': '2.1', 'color': INK, 'outline_color': '255,255,255', 'outline_width': '0.45'})
crule('"inbasin"=1 AND "rank"=2', {'name': 'circle', 'size': '1.9', 'color': INK, 'outline_color': '255,255,255', 'outline_width': '0.4'})
crule('"inbasin"=1 AND "rank"=3', {'name': 'circle', 'size': '1.35', 'color': INK, 'outline_color': '255,255,255', 'outline_width': '0.35'})
crule('"inbasin"=0', {'name': 'circle', 'size': '1.2', 'color': '#9a9a92', 'outline_color': '255,255,255', 'outline_width': '0.3'})
ci.setRenderer(QgsRuleBasedRenderer(croot))
lroot = QgsRuleBasedLabeling.Rule(None)
def lrule(expr, tf, prio):
    st = QgsPalLayerSettings(); st.fieldName = 'name'; st.enabled = True; st.setFormat(tf)
    st.placement = Qgis.LabelPlacement.OrderedPositionsAroundPoint; st.dist = 0.8; st.priority = prio
    r = QgsRuleBasedLabeling.Rule(st); r.setFilterExpression(expr); lroot.appendChild(r)
lrule('"inbasin"=1 AND "rank"=1', fmt(SANS, 12.5, INK, bold=True, buf=(0.85, PAPER, 0.85)), 10)
lrule('"inbasin"=1 AND "rank"=2', fmt(SANS, 11, INK, bold=True, buf=(0.8, PAPER, 0.85)), 8)
lrule('"inbasin"=1 AND "rank"=3', fmt(SANS, 9.5, '#3a434a', buf=(0.7, PAPER, 0.8)), 6)
lrule('"inbasin"=0', fmt(SANS, 9, '#8d8d86', buf=(0.6, PAPER, 0.6)), 3)
ci.setLabeling(QgsRuleBasedLabeling(lroot)); ci.setLabelsEnabled(True)

# Đerdap inset layers
drel = QgsRasterLayer('data/proc/derdap_rgb.tif', 'Đerdap relief (Copernicus GLO-30)')
drel.resampleFilter().setZoomedInResampler(QgsCubicRasterResampler()); drel.resampleFilter().setZoomedOutResampler(QgsBilinearRasterResampler())
dl = vlayer('data/annot.gpkg', 'derdap', 'Đerdap labels')
droot = QgsRuleBasedRenderer.Rule(None)
for expr, props in [('"kind"=\'town\'', {'name': 'circle', 'size': '1.6', 'color': INK, 'outline_color': '255,255,255', 'outline_width': '0.4'}),
                    ('"kind"=\'dam\'', {'name': 'rectangle', 'size': '2.6', 'color': '#b2412f', 'outline_color': '255,255,255', 'outline_width': '0.4', 'angle': '-30'})]:
    r = QgsRuleBasedRenderer.Rule(QgsMarkerSymbol.createSimple(props)); r.setFilterExpression(expr); droot.appendChild(r)
_else = QgsRuleBasedRenderer.Rule(QgsMarkerSymbol.createSimple({'size': '0', 'color': '0,0,0,0', 'outline_style': 'no'})); _else.setIsElse(True); droot.appendChild(_else)
dl.setRenderer(QgsRuleBasedRenderer(droot))
dwat = vlayer('data/derdap_water.gpkg', 'water', 'Đerdap water (OpenStreetMap)')
dwat.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple({'color': '#bcd2e1', 'outline_color': '#7fa3bd', 'outline_width': '0.18'})))
dlr = QgsRuleBasedLabeling.Rule(None)
def drule(expr, tf, around=True):
    st = QgsPalLayerSettings(); st.fieldName = 'text'; st.enabled = True; st.setFormat(tf)
    st.placement = Qgis.LabelPlacement.OrderedPositionsAroundPoint if around else Qgis.LabelPlacement.OverPoint
    st.dist = 0.9
    r = QgsRuleBasedLabeling.Rule(st); r.setFilterExpression(expr); dlr.appendChild(r)
drule('"kind"=\'town\'', fmt(SANS, 9, INK, buf=(0.6, PAPER, 0.85)))
drule('"kind"=\'dam\'', fmt(SANS, 9, '#8e2f21', bold=True, buf=(0.6, PAPER, 0.85)))
drule('"kind"=\'feat\'', fmt(SERIF, 8.5, EARTH, italic=True, spacing=1.5, buf=(0.6, '#f1ebdf', 0.7)), around=False)
drule('"kind"=\'country\'', fmt(SANS, 9, '#7a786f', spacing=2.0, buf=(0.6, PAPER, 0.6)), around=False)
drule('"kind"=\'water\'', fmt(SERIF, 10, RIVERLAB, italic=True, spacing=2.0, buf=(0.6, PAPER, 0.6)), around=False)
dl.setLabeling(QgsRuleBasedLabeling(dlr)); dl.setLabelsEnabled(True)

for l in [drel, dwat, dl, relief, lakes, lakes_eu, borders, rivers, basin, rl, an, sp, ci]:
    prj.addMapLayer(l)
main_layers = [ci, sp, an, rl, basin, rivers, borders, lakes_eu, lakes, relief]
inset_layers = [dl, dwat, drel]

# ---------------- legend graphics (SVG, drawn in millimetres) ----------------
STOPS = [(0, (190, 210, 180)), (200, (212, 221, 178)), (400, (232, 226, 184)), (700, (226, 206, 160)), (1100, (205, 178, 138)),
         (1600, (184, 156, 124)), (2200, (170, 152, 140)), (2800, (200, 196, 192)), (3500, (240, 240, 240))]
FS = 2.75  # legend font size in mm (~7.8 pt)
def svgdoc(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">{body}</svg>'
def txt(x, y, t, anchor='start', size=FS, fill='#3f3f3a'):
    return f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="{size}" fill="{fill}" text-anchor="{anchor}">{t}</text>'
def svg_elev(path):
    w, h, x0, bw = 96, 15, 1.5, 92
    g = ''.join(f'<stop offset="{i/(len(STOPS)-1):.3f}" stop-color="rgb{c}"/>' for i, (_, c) in enumerate(STOPS))
    b = f'<defs><linearGradient id="g">{g}</linearGradient></defs><rect x="{x0}" y="1" width="{bw}" height="5" fill="url(#g)" stroke="#8a8a80" stroke-width="0.15"/>'
    for i, (z, _) in enumerate(STOPS):
        x = x0 + bw * i / (len(STOPS) - 1)
        b += f'<line x1="{x:.2f}" y1="6" x2="{x:.2f}" y2="7.4" stroke="#555" stroke-width="0.18"/>' + txt(round(x, 2), 10.6, f'{z:,}', 'middle', 2.5)
    b += txt(x0 + bw, 14.4, 'metres above sea level', 'end', 2.3, '#6a6a63')
    open(path, 'w', encoding='utf-8').write(svgdoc(w, h, b))
def svg_rivers(path):
    rows = [(10, '10'), (100, '100'), (1000, '1,000'), (6500, '6,500  Danube at the delta')]
    b = ''
    for i, (q, t) in enumerate(rows):
        y = 2.5 + i * 5.2; wmm = 0.09 + 0.025 * math.sqrt(q)
        b += f'<line x1="1.5" y1="{y}" x2="20" y2="{y}" stroke="{RIVER}" stroke-width="{wmm:.2f}" stroke-linecap="round"/>' + txt(24, y + 0.95, t)
    open(path, 'w', encoding='utf-8').write(svgdoc(96, 21, b))
def svg_symbols(path):
    b = (f'<line x1="1.5" y1="2.5" x2="20" y2="2.5" stroke="#fff" stroke-opacity="0.45" stroke-width="1.6"/><line x1="1.5" y1="2.5" x2="20" y2="2.5" stroke="#5e4b38" stroke-width="0.45"/>'
         + txt(24, 3.45, 'Danube basin boundary')
         + f'<line x1="1.5" y1="7.7" x2="20" y2="7.7" stroke="#55504a" stroke-opacity="0.6" stroke-width="0.32" stroke-dasharray="2.2 1.1" stroke-linecap="round"/>'
         + txt(24, 8.65, 'International border')
         + f'<rect x="9.7" y="11.85" width="2.1" height="2.1" fill="{INK}" stroke="#fff" stroke-width="0.4"/>' + txt(24, 13.85, 'Capital city')
         + f'<circle cx="10.75" cy="18.1" r="0.95" fill="{INK}" stroke="#fff" stroke-width="0.35"/>' + txt(24, 19.05, 'City')
         + f'<circle cx="10.75" cy="23.3" r="0.6" fill="#9a9a92" stroke="#fff" stroke-width="0.3"/>' + txt(24, 24.25, 'City outside the basin', fill='#7d7d76')
         + f'<rect x="1.5" y="27.2" width="18.5" height="3.2" fill="none" stroke="#b2412f" stroke-width="0.55"/>' + txt(24, 29.75, 'Area of the Đerdap inset'))
    open(path, 'w', encoding='utf-8').write(svgdoc(96, 32, b))
os.makedirs('out/svg', exist_ok=True)
svg_elev('out/svg/elev.svg'); svg_rivers('out/svg/rivers.svg'); svg_symbols('out/svg/symbols.svg')

# ---------------- layout ----------------
PW, PH = 1000.0, 580.0
lay = QgsPrintLayout(prj); lay.initializeDefaults(); lay.setName('Danube poster')
page = lay.pageCollection().page(0); page.setPageSize(QgsLayoutSize(PW, PH, QgsUnitTypes.LayoutMillimeters))
pbg = QgsFillSymbol.createSimple({'color': PAPER, 'outline_style': 'no'}); lay.pageCollection().setPageStyleSymbol(pbg)

def place(item, x, y, w, h):
    item.attemptMove(QgsLayoutPoint(x, y, QgsUnitTypes.LayoutMillimeters))
    item.attemptResize(QgsLayoutSize(w, h, QgsUnitTypes.LayoutMillimeters))

# main map (full bleed)
m = QgsLayoutItemMap(lay); m.setId('main'); lay.addLayoutItem(m)
place(m, 0, 0, PW, PH); m.setCrs(crs); m.setLayers(main_layers); m.setKeepLayerSet(True)
r = relief.extent(); cx, cy = r.center().x(), r.center().y()
hh = r.height() / 2 * 0.998; hw = hh * PW / PH
m.setExtent(QgsRectangle(cx - hw, cy - hh, cx + hw, cy + hh)); m.setFrameEnabled(False); m.setBackgroundColor(QColor(PAPER))
# subtle graticule (5°)
grid = QgsLayoutItemMapGrid('graticule', m); m.grids().addGrid(grid)
grid.setCrs(QgsCoordinateReferenceSystem('EPSG:4326')); grid.setIntervalX(5); grid.setIntervalY(5)
gl = QgsLineSymbol.createSimple({'color': '255,255,255,150', 'width': '0.18'}); grid.setLineSymbol(gl)
grid.setStyle(QgsLayoutItemMapGrid.Solid); grid.setAnnotationEnabled(False)
grid.setBlendMode(0)
print('main scale 1:%d' % round(m.scale()))

def label(text, x, y, w, h, tf, align=Qt.AlignLeft, valign=Qt.AlignTop):
    l = QgsLayoutItemLabel(lay); l.setText(text); l.setTextFormat(tf); l.setHAlign(align); l.setVAlign(valign)
    l.setMarginX(0); l.setMarginY(0); lay.addLayoutItem(l); place(l, x, y, w, h); return l

def panel(x, y, w, h, alpha=215):
    sh = QgsLayoutItemShape(lay); sh.setShapeType(QgsLayoutItemShape.Rectangle)
    c = QColor(PAPER); c.setAlpha(alpha)
    sh.setSymbol(QgsFillSymbol.createSimple({'color': f'{c.red()},{c.green()},{c.blue()},{alpha}', 'outline_style': 'no'}))
    lay.addLayoutItem(sh); place(sh, x, y, w, h); return sh

# title block (top right)
TX = 640
label('THE RIVER BASIN OF THE', TX, 22, 345, 10, fmt(SANS, 15, '#6d6a62', spacing=7.0), Qt.AlignRight)
label('DANUBE', TX, 30, 345, 52, fmt(SERIF, 112, INK, spacing=22.0), Qt.AlignRight)
label('From the Black Forest to the Black Sea', TX, 77, 345, 12, fmt(SERIF, 20, '#4b5560', italic=True), Qt.AlignRight)
label('2,850 km of river   ·   801,000 km² of basin   ·   19 countries   ·   ≈ 6,500 m³/s at the delta', TX - 160, 93, 505, 8,
      fmt(SANS, 12, '#5f5e57', spacing=1.2), Qt.AlignRight)

# legend panel (left, over the Alps / northern Italy)
LX, LY = 16, 302
H = lambda t, x, y: label(t, x, y, 100, 6, fmt(SANS, 9, INK, bold=True, spacing=2.2))
panel(LX - 6, LY - 7, 226, 92)
H('ELEVATION', LX, LY)
pe = QgsLayoutItemPicture(lay); pe.setPicturePath(os.path.join(ROOT, 'out/svg/elev.svg')); lay.addLayoutItem(pe); place(pe, LX - 1.5, LY + 6, 96, 15)
H('MEAN DISCHARGE  m³/s', LX, LY + 27)
pr = QgsLayoutItemPicture(lay); pr.setPicturePath(os.path.join(ROOT, 'out/svg/rivers.svg')); lay.addLayoutItem(pr); place(pr, LX - 1.5, LY + 33, 96, 21)
H('MAP SYMBOLS', LX + 112, LY)
pl = QgsLayoutItemPicture(lay); pl.setPicturePath(os.path.join(ROOT, 'out/svg/symbols.svg')); lay.addLayoutItem(pl); place(pl, LX + 110.5, LY + 6, 96, 32)
sb = QgsLayoutItemScaleBar(lay); sb.setStyle('Single Box'); sb.setLinkedMap(m); lay.addLayoutItem(sb)
sb.setUnits(QgsUnitTypes.DistanceKilometers); sb.setUnitLabel('km'); sb.setUnitsPerSegment(50); sb.setNumberOfSegments(3); sb.setNumberOfSegmentsLeft(0)
sb.setHeight(1.5); sb.setTextFormat(fmt(SANS, 8, '#3f3f3a'))
fs_ = QgsFillSymbol.createSimple({'color': INK, 'outline_color': INK, 'outline_width': '0.2'}); sb.setFillSymbol(fs_)
fs2 = QgsFillSymbol.createSimple({'color': '#ffffff', 'outline_color': INK, 'outline_width': '0.2'}); sb.setAlternateFillSymbol(fs2)
sb.setLineSymbol(QgsLineSymbol.createSimple({'color': INK, 'width': '0.2'}))
sb.setBackgroundEnabled(False); sb.setFrameEnabled(False)
sb.attemptMove(QgsLayoutPoint(LX + 112, LY + 45, QgsUnitTypes.LayoutMillimeters))
label('Lambert azimuthal equal-area projection, centred 46° N 19° E\nScale 1 : %s at 100 × 58 cm  ·  graticule every 5°' % f'{round(m.scale(), -4):,.0f}',
      LX + 112, LY + 58, 105, 12, fmt(SANS, 7.4, '#5d5d56'))
label('The basin is shown in colour; land that drains elsewhere is greyed out.\nRivers carrying at least 6 m³/s on average are drawn, '
      'widths proportional to √discharge.', LX, LY + 74, 205, 12, fmt(SANS, 7.6, '#5d5d56', italic=True))

# Đerdap inset (bottom left)
IX, IW = 16, 228
dext = drel.extent(); IH = IW * dext.height() / dext.width(); IY = PH - 12 - IH
panel(IX - 6, IY - 15, IW + 12, IH + 21)
label('ĐERDAP  ·  IRON GATES GORGE', IX, IY - 11, 150, 7, fmt(SANS, 10, INK, bold=True, spacing=2.2))
label('Copernicus GLO-30 (30 m) relief  ·  water: OpenStreetMap', IX + IW - 120, IY - 9.6, 120, 6, fmt(SANS, 7.6, '#66655e'), Qt.AlignRight)
im = QgsLayoutItemMap(lay); im.setId('derdap'); lay.addLayoutItem(im); place(im, IX, IY, IW, IH)
im.setCrs(drel.crs()); im.setLayers(inset_layers); im.setKeepLayerSet(True); im.setExtent(dext)
im.setFrameEnabled(True); im.setFrameStrokeColor(QColor(INK)); im.setFrameStrokeWidth(QgsLayoutMeasurement(0.35))
ov = QgsLayoutItemMapOverview('inset area', m); m.overviews().addOverview(ov); ov.setLinkedMap(im)
ov.setFrameSymbol(QgsFillSymbol.createSimple({'color': '0,0,0,0', 'outline_color': '#b2412f', 'outline_width': '0.55'}))

# credits (bottom right)
label('Data: Copernicus DEM GLO-90 / GLO-30 © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the '
      'European Union and ESA  ·  Water in inset © OpenStreetMap contributors (ODbL)  ·  HydroSHEDS: HydroBASINS & HydroRIVERS (Lehner & Grill 2013; Linke et al. 2019)  ·  Natural Earth.\n'
      'Processing: GDAL 3.13 · NumPy · QGIS 3.44 LTR.   Design & cartography: Stefan Nikolić, 2026.',
      PW - 14 - 520, PH - 16, 520, 10, fmt(SANS, 6.4, '#5d5d56'), Qt.AlignRight, Qt.AlignBottom)

# ---------------- export ----------------
prj.layoutManager().addLayout(lay)
prj.write()
ex = QgsLayoutExporter(lay)
ims = QgsLayoutExporter.ImageExportSettings(); ims.dpi = DPI
res = ex.exportToImage(OUT + '.png', ims); print('png', res)
if len(sys.argv) > 3 and sys.argv[3] == 'pdf':
    ps = QgsLayoutExporter.PdfExportSettings(); ps.dpi = 300; ps.rasterizeWholeImage = False; ps.textRenderFormat = Qgis.TextRenderFormat.AlwaysText
    print('pdf', ex.exportToPdf(OUT + '.pdf', ps))
qgs.exitQgis()
