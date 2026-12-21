# Danube basin: processing and layout scripts

Run with the Python that ships with QGIS 3.44 LTR (GDAL 3.13). Run order:

1. `prep_vectors.py`: Danube basin outline (HydroBASINS level 3) and river network (HydroRIVERS, Europe).
2. `process_dem.py`: Copernicus GLO-90 mosaic, reprojected to LAEA (46° N, 19° E) at 100 m, plus hillshade and slope.
3. `derdap.py`: Copernicus GLO-30 for the Iron Gates inset (UTM 34N).
4. `clip_ne.py`: Natural Earth context layers clipped and reprojected.
5. `render_relief.py`: hypsometric tint × hillshade, basin mask, sea mask (NumPy, block-wise).
6. `prep_labels.py`: cities, landform, sea and country annotations, and river label lines.
7. `osm_water.py`: OpenStreetMap water polygons (Overpass JSON) for the inset.
8. `poster.py`: PyQGIS. Builds the QGIS project and print layout, then exports PNG/PDF (`python-qgis-ltr.bat poster.py 300 out/poster pdf`).
9. `web_data.py`: PMTiles vector package for the web map.
