from osgeo import gdal
gdal.UseExceptions()
PROJ='+proj=laea +lat_0=46 +lon_0=19 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs'
B=[3,38,36,55]
for src,name in [('ne_10m_ocean','ocean'),('ne_10m_lakes','lakes'),('ne_10m_lakes_europe','lakes_eu'),('ne_10m_rivers_lake_centerlines','rivers_ne'),
                 ('ne_10m_rivers_europe','rivers_ne_eu'),('ne_10m_admin_0_boundary_lines_land','borders'),('ne_10m_admin_0_countries','countries'),('ne_10m_populated_places','places')]:
    o=gdal.VectorTranslate(f'data/{name}.gpkg',f'raw/ne/{src}/{src}.shp',clipSrc=B,dstSRS=PROJ,format='GPKG',layerName=name,
                           geometryType='PROMOTE_TO_MULTI', makeValid=True); o=None
    print(name)
