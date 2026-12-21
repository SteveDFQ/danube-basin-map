# Builds label/annotation layers (EPSG:4326) for the poster
from osgeo import ogr, osr
ogr.UseExceptions()
W=osr.SpatialReference(); W.ImportFromEPSG(4326); W.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
basin=ogr.Open('data/basin.gpkg'); _bf=basin.GetLayer().GetNextFeature(); bg=_bf.GetGeometryRef().Clone()
drv=ogr.GetDriverByName('GPKG')
import os
if os.path.exists('data/annot.gpkg'): os.remove('data/annot.gpkg')
ds=drv.CreateDataSource('data/annot.gpkg')
def layer(name, gtype, fields):
    L=ds.CreateLayer(name,W,gtype)
    for n,t in fields: L.CreateField(ogr.FieldDefn(n,t))
    return L
def add(L, wkt, **a):
    f=ogr.Feature(L.GetLayerDefn()); f.SetGeometry(ogr.CreateGeometryFromWkt(wkt))
    for k,v in a.items(): f[k]=v
    L.CreateFeature(f)
# --- cities
_pds=ogr.Open('data/places.gpkg'); pl=_pds.GetLayer()
tr=osr.CoordinateTransformation(pl.GetSpatialRef(),W)
want={'Vienna':1,'Bratislava':1,'Budapest':1,'Belgrade':1,'Bucharest':1,'Sofia':1,'Zagreb':1,'Ljubljana':1,'Sarajevo':1,
 'Munich':2,'Novi Sad':2,'Linz':3,'Graz':3,'Ulm':3,'Regensburg':3,'Passau':3,'Salzburg':3,'Innsbruck':3,'Győr':3,'Osijek':3,'Szeged':3,
 'Debrecen':3,'Timișoara':2,'Cluj-Napoca':2,'Niš':3,'Craiova':3,'Ruse':3,'Košice':3,'Brno':3,'Iași':2,'Banja Luka':3,'Miskolc':3,
 'Brașov':3,'Pécs':3,'Klagenfurt':3,'Maribor':3,'Pristina':3,'Tuzla':3,'Pleven':3,'Ingolstadt':3,
 # outside-basin context
 'Prague':1,'Milan':2,'Venice':3,'Kraków':2,'Lviv':2,'Skopje':1,'Odessa':2,'Zürich':2,'Stuttgart':2,'Chișinău':1,'Podgorica':1,
 'Constanța':3,'Varna':3,'Trieste':3,'Split':3,'Nürnberg':3}
C=layer('cities',ogr.wkbPoint,[('name',ogr.OFTString),('rank',ogr.OFTInteger),('inbasin',ogr.OFTInteger)])
seen=set()
for f in pl:
    n=f['NAME']
    if n in want and n not in seen:
        seen.add(n); x,y=f['LONGITUDE'],f['LATITUDE']
        p=ogr.CreateGeometryFromWkt(f'POINT({x} {y})')
        add(C,f'POINT({x} {y})',name=n,rank=want[n],inbasin=int(bg.Contains(p)))
for n,x,y,r in [('Galați',28.05,45.44,3),('Tulcea',28.80,45.18,3),('Vidin',22.88,43.99,3)]:
    add(C,f'POINT({x} {y})',name=n,rank=r,inbasin=1); seen.add(n)
print('cities missing:',[k for k in want if k not in seen])
# --- physical / water / country / special annotations
A=layer('annot',ogr.wkbPoint,[('text',ogr.OFTString),('kind',ogr.OFTString),('rot',ogr.OFTReal),('size',ogr.OFTReal)])
for t,k,x,y,r,s in [
 ('ALPS','mount',12.4,47.15,0,17),('CARPATHIANS','mount',25.55,47.15,58,14),('SOUTHERN CARPATHIANS','mount',24.0,45.47,-3,10.5),
 ('DINARIC ALPS','mount',16.9,44.45,34,13),('BALKAN MOUNTAINS','mount',24.6,43.0,-2,10.5),('APUSENI','mount',22.75,46.45,0,8.5),
 ('TATRA','mount',20.05,49.05,0,8),('BOHEMIAN FOREST','mount',13.35,49.05,-32,8),
 ('GREAT HUNGARIAN PLAIN','plain',20.55,46.75,0,12),('WALLACHIAN PLAIN','plain',25.4,44.3,0,11),('TRANSYLVANIA','plain',24.25,46.62,0,9),
 ('BLACK\nSEA','sea',29.35,42.75,0,13),('ADRIATIC SEA','sea',15.2,43.25,33,14),
 ('Danube Delta','delta',29.0,45.55,0,9),
 ('GERMANY','country',10.7,49.95,0,10),('AUSTRIA','country',14.35,48.0,0,10),('CZECHIA','country',15.6,49.75,0,10),('SLOVAKIA','country',19.3,48.5,0,10),
 ('POLAND','country',20.8,50.45,0,10),('UKRAINE','country',24.7,49.2,0,10),('HUNGARY','country',17.9,46.95,0,10),('ROMANIA','country',24.35,46.2,0,10),
 ('MOLDOVA','country',28.55,47.25,0,10),('SERBIA','country',20.85,43.95,0,10),('CROATIA','country',16.6,45.3,0,10),('SLOVENIA','country',14.85,46.3,0,9),
 ('BOSNIA AND\nHERZEGOVINA','country',18.05,44.0,0,9),('MONTENEGRO','country',19.25,42.82,0,9),('BULGARIA','country',25.65,43.45,0,10),
 ('SWITZERLAND','country',8.6,46.8,0,9),('ITALY','country',11.6,45.55,0,10),('NORTH\nMACEDONIA','country',21.6,41.7,0,8.5)]:
    add(A,f'POINT({x} {y})',text=t,kind=k,rot=r,size=s)
# special points (source)
S=layer('special',ogr.wkbPoint,[('text',ogr.OFTString)])
add(S,'POINT(8.50 47.95)',text='Source\nDonaueschingen')
add(S,'POINT(29.67 45.155)',text='Mouth\nSulina')
# --- river label lines (dissolved by display name, clipped to basin)
disp={'Danube':'Danube','Donau':'Danube','Tisza':'Tisza','Tisa':'Tisza','Sava':'Sava','Drau':'Drava','Inn':'Inn','Morava':'Morava','Mur':'Mura',
 'Mureș':'Mureș','Olt':'Olt','Prut':'Prut','Siret':'Siret','Drina':'Drina','Isar':'Isar','Jiu':'Jiu','Argeș':'Argeș','Váh':'Váh','Hron':'Hron',
 'Raab':'Rába','Timiş':'Timiș','Salzach':'Salzach','Enns':'Enns','Bosna':'Bosna','Vrbas':'Vrbas','Una':'Una','Kupa':'Kupa','Yantra':'Yantra',
 'Ialomița':'Ialomița','Lim':'Lim','Zagyva':'Zagyva','Dyje':'Thaya','Traun':'Traun','Bistrița':'Bistrița','Buzău':'Buzău','Hornád':'Hornád',
 'Crisul Alb':'Crișul Alb','Someșul Mare':'Someș','Lech':'Lech','Iller':'Iller','Ogosta':'Ogosta','Nišava':'Nišava','Ljubljanica':None,'Ipel':'Ipeľ'}
big={'Danube':3,'Tisza':2,'Sava':2,'Drava':2,'Inn':2,'Morava':1.5,'Mureș':1.5,'Olt':1.5,'Prut':1.5,'Siret':1.5}
geoms={}
for src in ('data/rivers_ne.gpkg','data/rivers_ne_eu.gpkg'):
    _rds=ogr.Open(src); L=_rds.GetLayer(); t2=osr.CoordinateTransformation(L.GetSpatialRef(),W)
    for f in L:
        n=disp.get(f['name'])
        if not n: continue
        g=f.GetGeometryRef().Clone(); g.Transform(t2)
        geoms.setdefault(n,ogr.Geometry(ogr.wkbMultiLineString))
        if g.GetGeometryType() in (ogr.wkbLineString,ogr.wkbLineString25D): geoms[n].AddGeometry(g)
        else:
            for i in range(g.GetGeometryCount()): geoms[n].AddGeometry(g.GetGeometryRef(i))
R=layer('river_labels',ogr.wkbMultiLineString,[('name',ogr.OFTString),('rank',ogr.OFTReal)])
for n,g in geoms.items():
    g=g.UnaryUnion()
    g=g.Intersection(bg)
    try: g=g.LineMerge()
    except Exception: pass
    g=ogr.ForceToMultiLineString(g)
    if g.IsEmpty(): continue
    f=ogr.Feature(R.GetLayerDefn()); f.SetGeometry(g); f['name']=n; f['rank']=big.get(n,1); R.CreateFeature(f)
print('river label lines', R.GetFeatureCount())
# --- Đerdap inset annotations
D=layer('derdap',ogr.wkbPoint,[('text',ogr.OFTString),('kind',ogr.OFTString),('rot',ogr.OFTReal)])
for t,k,x,y,r in [('Golubac','town',21.632,44.653,0),('Donji Milanovac','town',22.155,44.463,0),('Orșova','town',22.396,44.725,0),
 ('Kladovo','town',22.612,44.610,0),('Drobeta-Turnu Severin','town',22.656,44.631,0),('Đerdap I dam','dam',22.529,44.671,0),
 ('Kazan Gorge','feat',22.30,44.585,0),('S E R B I A','country',21.95,44.42,0),('R O M A N I A','country',21.95,44.86,0),
 ('Danube','water',21.88,44.668,0)]:
    add(D,f'POINT({x} {y})',text=t,kind=k,rot=r)
ds=None; print('ok')
