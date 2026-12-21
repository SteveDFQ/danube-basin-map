from osgeo import ogr
ogr.UseExceptions()
ds=ogr.Open('data/basin.gpkg'); f=ds.GetLayer().GetNextFeature(); g=f.GetGeometryRef().Clone()
r=ogr.Open('data/rivers.gpkg'); print('rivers', r.GetLayer().GetFeatureCount())
out=[]
for lat in range(41,51):
  for lon in range(7,30):
    cell=ogr.CreateGeometryFromWkt(f'POLYGON(({lon} {lat},{lon+1} {lat},{lon+1} {lat+1},{lon} {lat+1},{lon} {lat}))')
    if cell.Buffer(0.15).Intersects(g):
      n=f'Copernicus_DSM_COG_30_N{lat:02d}_00_E{lon:03d}_00_DEM'
      out.append(f'https://copernicus-dem-90m.s3.amazonaws.com/{n}/{n}.tif')
open('raw/dem90_urls.txt','w').write('\n'.join(out)+'\n'); print('tiles',len(out))
o30=[]
for lat in (44,): 
  for lon in (21,22):
    n=f'Copernicus_DSM_COG_10_N{lat:02d}_00_E{lon:03d}_00_DEM'
    o30.append(f'https://copernicus-dem-30m.s3.amazonaws.com/{n}/{n}.tif')
open('raw/dem30_urls.txt','w').write('\n'.join(o30)+'\n')
