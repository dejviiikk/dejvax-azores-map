# OSM + DEM vstupy pro São Miguel (příprava, nic nestaženo)

Cílová složka: `C:\Users\david\Documents\Codex\2026-12-12\muz\work\ets2\geo` (`ETS2_WORK/geo`). Názvy souborů musí odpovídat `^[\w.-]+\.(osm|xml|json|asc|tif|tiff)$`.

## OSM silnice (Overpass API, ODbL)
Dotaz (bbox `jih,západ,sever,východ`):
```
[out:json][timeout:120];
(way["highway"~"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|service)$"](37.68,-25.88,37.93,-25.12););
out geom;
```
Stažení (PowerShell, jen po schválení uživatelem):
```powershell
$q = Get-Content .\sao_miguel.overpassql -Raw
Invoke-RestMethod -Uri 'https://overpass-api.de/api/interpreter' -Method Post -Body @{data=$q} -OutFile "$env:USERPROFILE\Documents\Codex\2026-12-12\muz\work\ets2\geo\sao_miguel_roads.json"
```
Zdroj/licence/atribuce pro `preview_geo_import`: `sourceUrl` https://overpass-api.de/api/interpreter, licence ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1-0/), atribuce „© OpenStreetMap contributors“.
Pozn.: `preview_geo_import` čte OSM XML nebo Overpass JSON; zda zvládne `out geom` (bez `node` elementů), je třeba ověřit na malém bboxu. Při selhání použít `out body; >; out skel qt;`.

## DEM Copernicus GLO-30 (AWS Open Data, bez přihlášení)
São Miguel (lon −25.88…−25.12, lat 37.68…37.93) leží ve dvou dlaždicích 1°×1°: `N37_00_W026_00` a `N37_00_W025_00`.
```powershell
$g="$env:USERPROFILE\Documents\Codex\2026-12-12\muz\work\ets2\geo"
foreach($t in 'W026','W025'){ $n="Copernicus_DSM_COG_10_N37_00_${t}_00_DEM"; Invoke-WebRequest "https://copernicus-dem-30m.s3.amazonaws.com/$n/$n.tif" -OutFile "$g\$n.tif" }
```
Každá dlaždice má řádově desítky MB. Nástroj bere jeden DEM soubor (`dem.file`), proto dlaždice sloučit (např. `gdal_merge.py`/`gdalwarp` do `sao_miguel_dem.tif`) a ověřit, že čte WGS84 GeoTIFF; jinak převést na `.asc`.
Licence/atribuce pro `dem`: „Contains modified Copernicus data. © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.“, licenceUrl https://spacedata.copernicus.eu/documents/20126/0/CSCDA_ESA_Mission-specific+Annex.pdf (ověřit aktuální odkaz). URL AWS a názvy dlaždic jsou z paměti, před použitím ověřit.

## Referenční body pro `calibrate_geo_projection`
Měřit v editoru (Find / najetí kurzorem, souřadnice ve stavovém řádku) u ProMods Iberie, kde je mapa blízko měřítka 1:19; `scale` = 1/19 ≈ 0.05263, `rotationDegrees` 0:
- Lisabon (centrum), Porto (centrum), Faro, Vigo/A Coruña — nejzápadnější body a co nejdál od sebe; každý s přesným `lat, lon` skutečného místa a herním `x, z`.
- Nejlepší jsou 3–4 body; reziduum nad ~500 jednotek znamená, že mapa v daném místě není čistá projekce a kotvu brát jen z nejbližších bodů (Lisabon/Sines/Cabo da Roca).
- Pozor: poloha Azor (sektor −43) je designové rozhodnutí; kalibrace určí jen lokální transformaci, ne to, kde ostrovy v mapě leží.
