import os, time
from osgeo import gdal, ogr, osr
gdal.UseExceptions(); ogr.UseExceptions()
gdal.SetConfigOption('GDAL_NUM_THREADS','ALL_CPUS'); gdal.SetCacheMax(4*1024**3)
PROJ='+proj=laea +lat_0=46 +lon_0=19 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs'
os.makedirs('data/proc',exist_ok=True)
t=time.time()
import glob
vrt=gdal.BuildVRT('data/proc/dem90.vrt', sorted(glob.glob('raw/dem90/*.tif'))); vrt=None
# basin in LAEA
srs=osr.SpatialReference(); srs.ImportFromProj4(PROJ); srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
o=gdal.VectorTranslate('data/basin_laea.gpkg','data/basin.gpkg',dstSRS=PROJ,layerName='basin',format='GPKG'); o=None
o=gdal.VectorTranslate('data/rivers_laea.gpkg','data/rivers.gpkg',dstSRS=PROJ,layerName='rivers',format='GPKG'); o=None
ds=ogr.Open('data/basin_laea.gpkg'); f=ds.GetLayer().GetNextFeature(); x0,x1,y0,y1=f.GetGeometryRef().GetEnvelope()
m=60000; x0-=m; x1+=m; y0-=m; y1+=m
x0=round(x0,-3); x1=round(x1,-3); y0=round(y0,-3); y1=round(y1,-3)
print('extent km', (x1-x0)/1000, (y1-y0)/1000)
co=['COMPRESS=DEFLATE','PREDICTOR=3','TILED=YES','BIGTIFF=YES','NUM_THREADS=ALL_CPUS']
gdal.Warp('data/proc/dem_laea.tif','data/proc/dem90.vrt',dstSRS=PROJ,xRes=100,yRes=100,outputBounds=(x0,y0,x1,y1),
          resampleAlg='cubic',dstNodata=-9999,creationOptions=co,multithread=True,warpMemoryLimit=2048)
print('warp done', round(time.time()-t)); 
co2=['COMPRESS=DEFLATE','TILED=YES','BIGTIFF=YES','NUM_THREADS=ALL_CPUS']
gdal.DEMProcessing('data/proc/hs_multi.tif','data/proc/dem_laea.tif','hillshade',multiDirectional=True,zFactor=2.0,creationOptions=co2)
gdal.DEMProcessing('data/proc/hs_nw.tif','data/proc/dem_laea.tif','hillshade',azimuth=315,altitude=40,zFactor=2.0,combined=True,creationOptions=co2)
gdal.DEMProcessing('data/proc/slope.tif','data/proc/dem_laea.tif','slope',creationOptions=co2)
print('shading done', round(time.time()-t))
st=gdal.Info('data/proc/dem_laea.tif',stats=True,format='json')['bands'][0]
print('min/max', st.get('minimum'), st.get('maximum'))
