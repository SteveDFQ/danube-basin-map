import json
from osgeo import ogr, osr
ogr.UseExceptions()
d=json.load(open('raw/osm/derdap_water.json',encoding='utf-8'))
W=osr.SpatialReference(); W.ImportFromEPSG(4326); W.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
def line(geom):
    l=ogr.Geometry(ogr.wkbLineString)
    for p in geom: l.AddPoint_2D(p['lon'],p['lat'])
    return l
polys=[]
for e in d['elements']:
    try:
        if e['type']=='way' and 'geometry' in e and len(e['geometry'])>3:
            g=e['geometry']
            if (g[0]['lon'],g[0]['lat'])==(g[-1]['lon'],g[-1]['lat']):
                r=ogr.Geometry(ogr.wkbLinearRing)
                for p in g: r.AddPoint_2D(p['lon'],p['lat'])
                pg=ogr.Geometry(ogr.wkbPolygon); pg.AddGeometry(r); polys.append(pg.MakeValid())
        elif e['type']=='relation':
            outer=ogr.Geometry(ogr.wkbGeometryCollection); inner=ogr.Geometry(ogr.wkbGeometryCollection)
            for m in e.get('members',[]):
                if m.get('type')!='way' or 'geometry' not in m: continue
                (inner if m.get('role')=='inner' else outer).AddGeometry(line(m['geometry']))
            if outer.GetGeometryCount()==0: continue
            o=ogr.BuildPolygonFromEdges(outer,0,1,0.000001)
            if inner.GetGeometryCount():
                try: o=o.Difference(ogr.BuildPolygonFromEdges(inner,0,1,0.000001))
                except Exception: pass
            polys.append(o.MakeValid())
    except Exception as ex:
        pass
u=ogr.Geometry(ogr.wkbMultiPolygon)
for p in polys:
    if p is None or p.IsEmpty(): continue
    if p.GetGeometryType() in (ogr.wkbPolygon,):
        u.AddGeometry(p)
    else:
        for i in range(p.GetGeometryCount()):
            g=p.GetGeometryRef(i)
            if g.GetGeometryType()==ogr.wkbPolygon: u.AddGeometry(g)
u=u.UnaryUnion()
area_km2=None
ds=ogr.GetDriverByName('GPKG').CreateDataSource('data/derdap_water.gpkg')
L=ds.CreateLayer('water',W,ogr.wkbMultiPolygon); f=ogr.Feature(L.GetLayerDefn()); f.SetGeometry(ogr.ForceToMultiPolygon(u)); L.CreateFeature(f)
print('polys',len(polys),'parts',u.GetGeometryCount())
