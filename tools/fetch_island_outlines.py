import json,time,urllib.request,urllib.parse
names={"sao_miguel":"Sao Miguel island Azores","santa_maria":"Santa Maria island Azores","terceira":"Terceira island Azores","graciosa":"Graciosa island Azores","sao_jorge":"Sao Jorge island Azores","pico":"Pico island Azores","faial":"Faial island Azores","flores":"Flores island Azores","corvo":"Corvo island Azores"}
els=[];log={}
wid=1
for k,q in names.items():
    u="https://nominatim.openstreetmap.org/search?"+urllib.parse.urlencode({"q":q,"format":"json","polygon_geojson":1,"polygon_threshold":0.00002,"limit":5})
    r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"ets2-azores-map-research/0.0.3"}),timeout=60))
    r=[x for x in r if x["type"]=="island" and x["geojson"]["type"] in("Polygon","MultiPolygon")]
    if not r: log[k]="NONE";continue
    x=r[0];g=x["geojson"]
    polys=[g["coordinates"]] if g["type"]=="Polygon" else g["coordinates"]
    n=0
    for p in polys:
        ring=p[0]
        if len(ring)<8: continue
        els.append({"type":"way","id":wid,"tags":{"place":"island","name":k},"geometry":[{"lat":c[1],"lon":c[0]} for c in ring]});wid+=1;n+=len(ring)
    log[k]=(x["display_name"][:28],x["osm_type"],len(polys),n)
    time.sleep(2)
json.dump({"version":0.6,"generator":"Nominatim polygon_geojson (OSM, ODbL)","elements":els},open("C:/dev/dev/ets2-map-editor-mcp/data/geo/azores_islands.json","w"))
print(log,len(els))
