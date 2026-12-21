import numpy as np, sys
from osgeo import gdal, ogr
gdal.UseExceptions()
STOPS=[(-50,(198,214,196)),(0,(190,210,180)),(80,(186,207,170)),(200,(212,221,178)),(400,(232,226,184)),(700,(226,206,160)),
       (1100,(205,178,138)),(1600,(184,156,124)),(2200,(170,152,140)),(2800,(200,196,192)),(3500,(240,240,240)),(4600,(255,255,255))]
Z=np.array([s[0] for s in STOPS],float); C=np.array([s[1] for s in STOPS],float)
SEA=np.array((206,221,231),float)
def mask_from(vec, ref, where=None, srs=None):
    d=gdal.GetDriverByName('MEM').Create('',ref.RasterXSize,ref.RasterYSize,1,gdal.GDT_Byte)
    d.SetGeoTransform(ref.GetGeoTransform()); d.SetProjection(ref.GetProjection())
    o=gdal.VectorTranslate('/vsimem/v.gpkg',vec,dstSRS=ref.GetProjection(),format='GPKG',layerName='v',
        spatFilter=None); o=None
    v=ogr.Open('/vsimem/v.gpkg'); gdal.RasterizeLayer(d,[1],v.GetLayer(),burn_values=[1],options=['ALL_TOUCHED=FALSE'])
    a=d.GetRasterBand(1).ReadAsArray().astype(bool); gdal.Unlink('/vsimem/v.gpkg'); return a
def render(dem_p, hs_p, out_p, basin=None, ocean=None, z=Z, c=C, mute=True, block=1024):
    dem=gdal.Open(dem_p); hs=gdal.Open(hs_p)
    X,Y=dem.RasterXSize,dem.RasterYSize
    bm=mask_from(basin,dem) if basin else np.ones((Y,X),bool)
    om=mask_from(ocean,dem) if ocean else np.zeros((Y,X),bool)
    out=gdal.GetDriverByName('GTiff').Create(out_p,X,Y,3,gdal.GDT_Byte,['COMPRESS=DEFLATE','TILED=YES','BIGTIFF=YES','PHOTOMETRIC=RGB','NUM_THREADS=ALL_CPUS'])
    out.SetGeoTransform(dem.GetGeoTransform()); out.SetProjection(dem.GetProjection())
    for y0 in range(0,Y,block):
        h=min(block,Y-y0)
        e=dem.GetRasterBand(1).ReadAsArray(0,y0,X,h).astype('float32')
        s=hs.GetRasterBand(1).ReadAsArray(0,y0,X,h).astype('float32')/255.
        rgb=np.stack([np.interp(e,z,c[:,i]) for i in range(3)],-1)
        rgb*= (0.32+0.68*s)[...,None]
        m=bm[y0:y0+h]
        if mute:
            g=rgb.mean(-1,keepdims=True); mu=(0.22*rgb+0.78*g)*0.52+255*0.48
            rgb=np.where(m[...,None],rgb,mu)
        o=om[y0:y0+h]; rgb[o]=SEA
        rgb=np.clip(rgb,0,255).astype('uint8')
        for i in range(3): out.GetRasterBand(i+1).WriteArray(rgb[...,i],0,y0)
    out.BuildOverviews('AVERAGE',[2,4,8,16,32]); out=None
    print('done',out_p,X,Y)
if sys.argv[1]=='basin':
    render('data/proc/dem_laea.tif','data/proc/hs_multi.tif','data/proc/relief_rgb.tif',
           basin='data/basin.gpkg',ocean='data/ocean.gpkg')
else:
    # Đerdap: local ramp stretched to 30-1100 m, no muting
    z2=np.array([30,60,120,250,400,600,800,1100],float)
    c2=np.array([(186,207,170),(200,216,174),(222,224,180),(232,220,176),(224,200,156),(205,178,138),(186,160,128),(176,158,146)],float)
    render('data/proc/derdap_dem.tif','data/proc/derdap_hs.tif','data/proc/derdap_rgb.tif',z=z2,c=c2,mute=False)
