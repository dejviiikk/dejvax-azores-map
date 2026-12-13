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
Ověřeno ve zdroji MCP (`geo-data.mjs`): čte OSM XML i Overpass JSON a u cest použije `geometry` z `out geom`, jinak uzly přes `nodes`. Max 500 000 elementů. Cesty s `bridge`, `tunnel` a `area=yes` se přeskočí, kategorie podle `highway`. Záložní varianta: `out body; >; out skel qt;`.

## DEM Copernicus GLO-30 (AWS Open Data, bez přihlášení)
Ověřeno (HEAD požadavek, nic nestaženo, 2026-12-13): `https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N37_00_W026_00_DEM/Copernicus_DSM_COG_10_N37_00_W026_00_DEM.tif` → HTTP 200, 3 862 065 B; `…_W025_00_DEM` → HTTP 200, 92 562 B (jen malý východní pruh ostrova). Dlaždice je 1°×1° (≈3600×3600 buněk, tedy > 4 mil. buněk), proto se musí ořezat.
Omezení nástroje (`geo-data.mjs`): jeden soubor, GeoTIFF jen EPSG:4326 north-up, 1 pásmo, max 4 000 000 buněk; alternativně Esri ASCII (`.asc`, max 4 mil. buněk). Odtud skript `tools/dem_crop.mjs` (bez GDAL, který na stroji není): spojí dlaždice a ořízne do `.asc`. **Skript je zatím nevyzkoušený na reálných datech.**
```powershell
$g="$env:USERPROFILE\Documents\Codex\2026-12-12\muz\work\ets2\geo"
foreach($t in 'W026','W025'){ $n="Copernicus_DSM_COG_10_N37_00_${t}_00_DEM"; Invoke-WebRequest "https://copernicus-dem-30m.s3.amazonaws.com/$n/$n.tif" -OutFile "$g\$n.tif" }
$env:ETS2_MCP_DIR="$env:USERPROFILE\Documents\Codex\2026-12-12\muz\outputs\ets2-mcp"
node tools/dem_crop.mjs "$g\sao_miguel_dem.asc" 37.65 37.95 -25.9 -25.1 "$g\Copernicus_DSM_COG_10_N37_00_W026_00_DEM.tif" "$g\Copernicus_DSM_COG_10_N37_00_W025_00_DEM.tif"
```
Výsledek 2880×1080 ≈ 3,1 mil. buněk. Pokud spojení nebo čtení COG selže, alternativa je `gdalwarp -te -25.9 37.65 -25.1 37.95 -of GTiff` (vyžaduje instalaci GDAL).
Parametr `dem` pro `preview_geo_import`: `{file:"sao_miguel_dem.asc", attribution:"Contains modified Copernicus data. © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.", license:"Copernicus DEM licence (free, attribution)", licenseUrl:"https://spacedata.copernicus.eu/documents/20126/0/CSCDA_ESA_Mission-specific+Annex.pdf", sourceUrl:"https://registry.opendata.aws/copernicus-dem/"}` (URL licence ověřit před použitím).

## Referenční body pro `calibrate_geo_projection` (`scale` 1/19 = 0.0526316, `rotationDegrees` 0)
Do každého `anchors[]` patří skutečné `lat, lon` a změřené herní `x, z`. V editoru: najet kurzorem na místo (souřadnice ve stavovém řádku vlevo dole `[x, y, z]`; `x` a třetí číslo `z`, výška je prostřední) nebo v preview režimu přes `goto`. Měřit stejné místo, kterému odpovídají reálné souřadnice (křižovatka, přístav, letiště), ne střed štítku města.
| Bod | lat | lon | Poznámka |
|---|---|---|---|
| Cabo da Roca (maják) | 38.7804 | -9.4989 | nejzápadnější bod Evropy, výchozí kotva |
| Lisabon, Praça do Comércio | 38.7076 | -9.1366 | |
| Sines (přístav) | 37.9515 | -8.8760 | blízko západnímu pobřeží |
| Porto, Ribeira | 41.1406 | -8.6118 | |
| Faro (letiště) | 37.0144 | -7.9659 | |
| Vigo (přístav) | 42.2406 | -8.7267 | |
Souřadnice jsou z paměti (přesnost ~100 m) a mají se ověřit na mapě. Doporučeno 4 a více bodů; reziduum nad ~500 jednotek znamená, že mapa není čistá projekce → kotvu brát z nejbližších bodů (Cabo da Roca, Sines, Lisabon). Poloha Azor (sektor −43) je designové rozhodnutí, kalibrace určuje jen lokální transformaci.

## Kontrola měst (kód)
`tools/geo_projection.py`: `city_game_box` (box města v jednotkách při 1:10 se středem z projekce 1:19), `city_growth` (růst na stranu: Ponta Delgada ≈208×132, Angra ≈123×79, Horta ≈103×105 jednotek; o tolik se musí odsunout okolní terén 1:19, pásmo 600 m je při 1:10 jen ~60 jednotek), `city_sectors` a `region_problems(occupied=…)` (překryv s obsazenými sektory ProMods a mezi městy). S výchozí kotvou je Ponta Delgada v sektorech (−43,12), (−42,12): bez kolize.

## Výsledek stažení a testu `preview_geo_import` (2026-12-13)
- OSM: `sao_miguel_roads.json` 8,5 MB, 9081 cest (HTTP 200). DEM: obě dlaždice staženy (3 862 065 B a 92 562 B), `sao_miguel_dem.asc` 2880×1080 = 3 110 400 buněk, 0 prázdných, výška 0–1094,1 m.
- `preview_geo_import` celý ostrov odmítne (limit 500 silnic) → odvozený `sao_miguel_main_pd.json` (trunk+primary u Ponta Delgady, 296 cest). Kotva musí být do 250 km od dat, proto pro náhled kotva v Ponta Delgadě (−167803,2; 50081,79) odvozená z odhadu 1:19.
- Chyba, kterou jsme našli: s `verticalScale` 1 bylo všech 243 cest „strmých“. S `verticalScale = 1/19` je to 32 ze 259 (jen krátké šumové úseky 12–20 %), `sampleSpacing` 40. Parametry: `data/geo_import_params.json`.
- Zbývá namapovat `roadTypes` (kategorie `motorway` a `arterial` mají `asset: null`) na platné ID typů silnic ETS2, jinak `import_geo_roads` nemá co zapsat.

## Měření referenčních bodů v editoru (postup pro uživatele)
1. Zavřít hru (běžící hra blokuje editor) a spustit editor s ProMods: `powershell -File tools\launch_editor.ps1 -Edit` (prostředí `dejvax-azores-env`, mapa `europe`).
2. Skok na místo: `Ctrl+F` (Find) a zkusit zadat název místa; pokud Find města nenajde, přiblížit Top Camera (`C`) kolečkem k místu a najet kurzorem. Souřadnice se čtou ze stavového řádku vlevo dole `[x, y, z] sec±XXXX±YYYY`: `x` je první číslo, `z` třetí (prostřední je výška). Hodnoty ve stavovém řádku jsou v rámci sektoru? — ověřit: v našem sektoru `sec-0043+0011` musí x vycházet kolem −170000; pokud ukazuje jen offset v sektoru, přičíst `sx*4000`, `sz*4000`.
3. Měřit konkrétní fyzický objekt: maják Cabo da Roca, Praça do Comércio, přístav Sines, Ribeira v Portu, ranvej letiště Faro, přístav Vigo. Ne štítek města.
4. Zapsat `x, z` na 1 m přesně (dvakrát, ověřit), poslat ke kalibraci.

## Mapování `roadTypes` (2026-12-13)
Hodnota `roadTypes` jsou tokeny `road_look` z `def/world/road_look.sii` (rozbalený `def.scs`; 32 looků). Použito a ověřeno v `preview_geo_import` (259 cest, `unmappedCategories: []`): `motorway → look1` (dálnice, 2 pruhy + 2 m offset), `arterial → look0` (silnice 1 pruh dvousměrná, v testu 0.0.1a bez chyby), `local → look7` (bez středové čáry), `service → look10` (malá bez pruhů). Alternativy: `look11`/`look26` (užší dálnice), `look8`/`look20` (městská 2 pruhy), `look25` (úzká bez provozu). `look1/7/10` ve hře zatím neprověřeny. Šířka je v metrech pevná a neškáluje se 1:19.

## Stav kalibrace
`data/geo_projection.json`: kotva Cabo da Roca (38,7804; −9,4986) → (−94000; 44000), `verified: false`, žádná reziduální data. `calibrate_geo_projection` se spustí, až dodáte x, z referenčních bodů (viz výše): `anchors[]` = body, `scale` 0.0526316, `rotationDegrees` 0, `verticalScale` 0.0526316; při reziduu < ~500 jednotek zapsat do `anchor` nejbližší bod a `verified: true`.
