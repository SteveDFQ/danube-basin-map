import glob,sys
from osgeo import gdal
gdal.UseExceptions()
bad=[]
for p in sorted(glob.glob(sys.argv[1])):
    try:
        d=gdal.Open(p); d.GetRasterBand(1).Checksum()
    except Exception as e: bad.append(p)
print('\n'.join(bad)); print('BAD',len(bad),file=sys.stderr)
