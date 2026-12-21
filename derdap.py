from osgeo import gdal
gdal.UseExceptions(); gdal.SetConfigOption('GDAL_NUM_THREADS','ALL_CPUS')
import glob
gdal.BuildVRT('data/proc/dem30.vrt',sorted(glob.glob('raw/dem30/*.tif'))).FlushCache()
co=['COMPRESS=DEFLATE','PREDICTOR=3','TILED=YES']
# Iron Gates: ~21.35-22.75E, 44.40-44.90N, UTM 34N
gdal.Warp('data/proc/derdap_dem.tif','data/proc/dem30.vrt',dstSRS='EPSG:32634',xRes=30,yRes=30,
          outputBounds=(21.35,44.38,22.75,44.92),outputBoundsSRS='EPSG:4326',resampleAlg='cubic',creationOptions=co)
gdal.DEMProcessing('data/proc/derdap_hs.tif','data/proc/derdap_dem.tif','hillshade',multiDirectional=True,zFactor=1.5,creationOptions=['COMPRESS=DEFLATE','TILED=YES'])
print(gdal.Info('data/proc/derdap_dem.tif',format='json')['size'])
