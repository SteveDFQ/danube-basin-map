import numpy as np
from osgeo import gdal, ogr
gdal.UseExceptions()
W=3000
def rd(p,res='average'):
    d=gdal.Open(p); h=int(d.RasterYSize*W/d.RasterXSize)
    t=gdal.Translate('/vsimem/t.tif',d,width=W,height=h,resampleAlg=res)
    a=t.GetRasterBand(1).ReadAsArray().astype('float32'); gt=t.GetGeoTransform(); return a,gt,h
dem,gt,H=rd('data/proc/dem_laea.tif')
hs,_,_=rd('data/proc/hs_multi.tif'); hs/=255.
sl,_,_=rd('data/proc/slope.tif')
# basin mask
md=gdal.GetDriverByName('MEM').Create('',W,H,1,gdal.GDT_Byte); md.SetGeoTransform(gt)
md.SetProjection(gdal.Open('data/proc/dem_laea.tif').GetProjection())
b=ogr.Open('data/basin_laea.gpkg'); gdal.RasterizeLayer(md,[1],b.GetLayer(),burn_values=[1])
mask=md.GetRasterBand(1).ReadAsArray().astype(bool)
# hypsometric ramp (m, rgb)
stops=[(-30,(198,214,196)),(0,(198,214,196)),(80,(186,207,170)),(200,(212,221,178)),(400,(232,226,184)),(700,(226,206,160)),
       (1100,(205,178,138)),(1600,(184,156,124)),(2200,(170,152,140)),(2800,(200,196,192)),(3500,(240,240,240)),(4600,(255,255,255))]
z=np.array([s[0] for s in stops],float); c=np.array([s[1] for s in stops],float)
rgb=np.stack([np.interp(dem,z,c[:,i]) for i in range(3)],-1)
shade=0.35+0.65*hs   # soft multiply
rgb=rgb*shade[...,None]
# outside basin: desaturate + lighten
g=rgb.mean(-1,keepdims=True); out=0.25*rgb+0.75*g; out=out*0.55+255*0.45
rgb=np.where(mask[...,None],rgb,out)
# sea (Black Sea / Adriatic ~0 m flat): simple mask
sea=(dem<=0.5)&(sl<0.05)
rgb[sea]=(208,222,232)
img=np.clip(rgb,0,255).astype('uint8')
o=gdal.GetDriverByName('MEM').Create('',W,H,3,gdal.GDT_Byte)
for i in range(3): o.GetRasterBand(i+1).WriteArray(img[...,i])
gdal.Translate('preview_basin.png',o,format='PNG')
print('ok',W,H)
