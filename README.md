# Danube basin map

These are the scripts behind my map of the Danube basin. It's a 100 × 58 cm poster made for print, and a 3D map in the browser where you can follow the river from the Black Forest to the Black Sea.

[3D map](https://stevedfq.github.io/danube/) · [more about the project](https://stevedfq.github.io/#danube)

![The Danube basin poster](img/poster.jpg)

I wanted one map that shows the whole basin at once, with the mountains that shape it and the rivers that feed it. The wider a river is on the map, the more water it carries.

## How to run it

I ran everything with the Python that comes with QGIS 3.44 (GDAL 3.13). The downloaded data goes in `raw/`, and the scripts write to `data/` and `out/`.

1. `find_basin.py` looks up which HydroBASINS area holds Vienna, Belgrade and the river mouth
2. `prep_vectors.py` saves the outline of that basin and all the rivers that drain into the Danube
3. `tiles.py` lists the elevation tiles under the basin. The poster frame is bigger, so I added the tiles around it too, 339 in total
4. `check_tiles.py` finds broken downloads
5. `process_dem.py` joins the tiles, reprojects them to 100 m cells (Lambert equal-area, centred on 46° N, 19° E) and makes the hillshade and the slope
6. `derdap.py` does the same at 30 m for the Iron Gates gorge, the small map on the poster
7. `clip_ne.py` cuts seas, lakes, borders and places from Natural Earth
8. `osm_water.py` turns OpenStreetMap water into polygons for the gorge
9. `preview.py` makes a smaller picture, to check the colours before the long render
10. `render_relief.py` renders the full relief and greys out the land that drains elsewhere
11. `prep_labels.py` prepares the labels for cities, mountains, seas, countries and rivers
12. `poster.py` builds the QGIS project and the print layout and exports it, for example `python-qgis-ltr.bat poster.py 300 out/poster pdf`
13. `web_data.py` packs the rivers and the basin into one PMTiles file for the 3D map

The scripts for my Novi Sad style used to be here. They are now in [novi-sad-map-style](https://github.com/SteveDFQ/novi-sad-map-style).

## Data

Elevation: Copernicus DEM GLO-90 and GLO-30, © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA; all rights reserved. Basin and rivers: HydroBASINS and HydroRIVERS (HydroSHEDS). Seas, borders and places: Natural Earth. Water in the gorge: © OpenStreetMap contributors.
