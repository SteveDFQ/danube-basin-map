from osgeo import ogr, osr, gdal
import os, json
ogr.UseExceptions(); gdal.UseExceptions()
W=osr.SpatialReference(); W.ImportFromEPSG(4326); W.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
out='data/danube_web.gpkg'
if os.path.exists(out): os.remove(out)
ds=ogr.GetDriverByName('GPKG').CreateDataSource(out)
# rivers
rds=ogr.Open('data/rivers.gpkg'); rl=rds.GetLayer(); rl.SetAttributeFilter('DIS_AV_CMS >= 3')
L=ds.CreateLayer('rivers',W,ogr.wkbLineString)
for n,t in [('q',ogr.OFTReal),('up',ogr.OFTInteger),('ord',ogr.OFTInteger)]: L.CreateField(ogr.FieldDefn(n,t))
ds.StartTransaction(); n=0
for f in rl:
    o=ogr.Feature(L.GetLayerDefn()); o.SetGeometry(f.GetGeometryRef().Clone())
    o['q']=round(f['DIS_AV_CMS'],1); o['up']=int(f['UPLAND_SKM']); o['ord']=f['ORD_CLAS']; L.CreateFeature(o); n+=1
ds.CommitTransaction(); print('rivers',n)
# basin + mask
bds=ogr.Open('data/basin.gpkg'); bf=bds.GetLayer().GetNextFeature(); bg=bf.GetGeometryRef().Clone()
B=ds.CreateLayer('basin',W,ogr.wkbMultiPolygon); o=ogr.Feature(B.GetLayerDefn()); o.SetGeometry(ogr.ForceToMultiPolygon(bg)); B.CreateFeature(o)
box=ogr.CreateGeometryFromWkt('POLYGON((-5 33,45 33,45 58,-5 58,-5 33))')
M=ds.CreateLayer('mask',W,ogr.wkbMultiPolygon); o=ogr.Feature(M.GetLayerDefn()); o.SetGeometry(ogr.ForceToMultiPolygon(box.Difference(bg))); M.CreateFeature(o)
# river label lines
ads=ogr.Open('data/annot.gpkg'); al=ads.GetLayer('river_labels')
R=ds.CreateLayer('river_labels',W,ogr.wkbMultiLineString); R.CreateField(ogr.FieldDefn('name',ogr.OFTString)); R.CreateField(ogr.FieldDefn('rank',ogr.OFTReal))
for f in al:
    g=f.GetGeometryRef().Clone().SimplifyPreserveTopology(0.03)
    try: g=g.LineMerge()
    except Exception: pass
    o=ogr.Feature(R.GetLayerDefn()); o.SetGeometry(ogr.ForceToMultiLineString(g)); o['name']=f['name']; o['rank']=f['rank']; R.CreateFeature(o)
ds=None
conf={'rivers':{'minzoom':2,'maxzoom':10},'basin':{'minzoom':2,'maxzoom':10},'mask':{'minzoom':2,'maxzoom':8},'river_labels':{'minzoom':4,'maxzoom':8}}
json.dump(conf,open('data/pm_conf.json','w'))
p='site/danube/data/danube.pmtiles'
if os.path.exists(p): os.remove(p)
gdal.VectorTranslate(p,out,format='PMTiles',datasetCreationOptions=['MINZOOM=2','MAXZOOM=10','CONF=data/pm_conf.json','SIMPLIFICATION=4','SIMPLIFICATION_MAX_ZOOM=2','MAX_SIZE=600000','NAME=danube'])
print('pmtiles MB', round(os.path.getsize(p)/1e6,2))
