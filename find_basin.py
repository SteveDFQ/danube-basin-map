from osgeo import ogr
ogr.UseExceptions()
for lev in ('03','04'):
    ds=ogr.Open(f'raw/hybas_eu_lev{lev}/hybas_eu_lev{lev}_v1c.shp'); L=ds.GetLayer()
    pts={'mouth':(29.6,45.2),'vienna':(16.37,48.2),'belgrade':(20.46,44.8)}
    for n,(x,y) in pts.items():
        L.SetSpatialFilter(ogr.CreateGeometryFromWkt(f'POINT({x} {y})'))
        for f in L: print(lev,n,f['HYBAS_ID'],f['MAIN_BAS'],f['NEXT_DOWN'],f['SUB_AREA'],f['UP_AREA'])
    L.SetSpatialFilter(None)
