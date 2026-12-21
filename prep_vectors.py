from osgeo import ogr, gdal
ogr.UseExceptions(); gdal.UseExceptions()
out=gdal.VectorTranslate('data/basin.gpkg','raw/hybas_eu_lev03/hybas_eu_lev03_v1c.shp',
    where='HYBAS_ID=2030008490', layerName='basin', format='GPKG'); out=None
ds=ogr.Open('data/basin.gpkg'); bf=ds.GetLayer().GetNextFeature(); g=bf.GetGeometryRef().Clone()
print('basin env', g.GetEnvelope(), 'area deg2', round(g.GetArea(),1))
wkt=g.ExportToWkt()
# rivers inside basin
riv=ogr.Open('raw/hydrorivers_eu/HydroRIVERS_v10_eu_shp/HydroRIVERS_v10_eu.shp'); L=riv.GetLayer()
L.SetSpatialFilter(g)
best=None; n=0; mains={}
for f in L:
    n+=1; mains[f['MAIN_RIV']]=mains.get(f['MAIN_RIV'],0)+1
    if best is None or f['UPLAND_SKM']>best[0]: best=(f['UPLAND_SKM'],f['MAIN_RIV'],f['HYRIV_ID'],f['DIS_AV_CMS'])
print('reaches in bbox-filter',n,'best',best)
m=best[1]
out=gdal.VectorTranslate('data/rivers.gpkg','raw/hydrorivers_eu/HydroRIVERS_v10_eu_shp/HydroRIVERS_v10_eu.shp',
    where=f'MAIN_RIV={m}', layerName='rivers', format='GPKG'); out=None
r=ogr.Open('data/rivers.gpkg').GetLayer(); print('danube system reaches', r.GetFeatureCount())
