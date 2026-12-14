# 0.0.3 DEV – geometrie ostrovů (2026-12-14)

MCP 1.3.0 (`preview_world_import`, `import_world_plan`) je nainstalováno v `ets2-map-editor-mcp`.

## Vstupy
- Overpass (`overpass-api.de`) trvale blokuje stroj; zrcadla (kumi, private.coffee, mail.ru) selhala. Obrysy proto z Nominatim `polygon_geojson` (OSM, ODbL, © OpenStreetMap contributors): `tools/fetch_island_outlines.py` -> `ETS2_WORK/geo/azores_islands.json` (všech 9 ostrovů; Terceira má 6 polygonů). Pobřeží z relací `place=island`, ne ze surového `natural=coastline`; zjemnění `polygon_threshold` 0.00002.
- MCP omezuje kotvu na 250 km, proto 3 soubory/skupiny: `azores_east` (São Miguel, Santa Maria), `azores_central` (Terceira, Graciosa, São Jorge, Pico, Faial), `azores_west` (Flores, Corvo).
- Kotvy skupin = `geo_projection.project(lat, lon, 19)` (kotva Cabo da Roca, `verified:false`), `verticalScale` 0.0526316, `denominator` 19. DEM jen São Miguel (`sao_miguel_dem.asc`).

## Výsledky náhledů (spacing 100/100/50 m)
| Skupina | box x | box z | sektorů | pásů | bez DEM | příliš úzkých | ProMods 2.85 kamera |
|---|---|---|---|---|---|---|---|
| east | −168652…−164720 | 49089…54827 | 3 | 248 | 36 | 5 | uvnitř |
| central | −182235…−174018 | 42151…46328 | 5 | 210 | 0 | 13 | uvnitř |
| west | −193319…−192475 | 38467…40542 | 2 | 57 | 0 | 7 | uvnitř |
Tvary odpovídají (São Miguel protáhlý Z–V, Pico + São Jorge diagonála, Corvo/Flores sever–jih). Rozsah x ≥ −193319 je mimo obsazené sektory ProMods (x ≥ −37·4000 = −148000), ale uvnitř limitu kamery 240000.

## Nedokončeno / rizika
- Kalibrace kotvy zůstává odhad (rozhodnutí uživatele 2026-12-14); všechny souřadnice jsou na ní závislé.
- `import_world_plan` NEPROVEDEN: tokeny terénu `landAsset 0` / `waterAsset 2` nejsou ověřeny (moře a pobřeží ve hře), pásy jsou jen aproximace; Santa Maria nemá DEM (36 pásů bez výšky → `allowIncomplete`), mořský povrch a pobřežní look nejsou vyřešeny.
- Malé ostrovy (Corvo ~350×670 jednotek, 1 sektor) jsou v planu, viditelnost na mapě UI ve hře neověřena.
- Kontrola ProMods: jen geometrická (kamera, obsazené sektory), kompatibilita sektorů přes `tools/check_compat.py` až po exportu.
- Ponta Delgada/přístav (1:10): prostor viz `city_growth` v `geo_projection.py`, geometrie zatím neřešena.

## Drafty z `import_world_plan` (2026-12-14, `allowIncomplete`)
| Draft | Skupina | Sektory | Export `checkOnly` |
|---|---|---|---|
| 432db492-1ada-4a0e-9f82-7d1106abfe28 | east | sec-0042+0012, sec-0043+0012 | **KOLIZE** se `sec-0042+0012` (2ª Circular, silnice); nutné sloučit s draftem silnic 4ace9967, ne exportovat zvlášť |
| 156adc7d-7088-4622-bc0e-22a64075e8fb | central | sec-0044+0010/0011, sec-0045+0010/0011, sec-0046+0011 | bez kolize |
| 22477210-ea0f-438a-96e0-6d4a0c4a6c1e | west | sec-0049+0009, sec-0049+0010 | bez kolize |
- Do `src/mod` NIC neexportováno: sektory z MCP se ve hře nenačtou bez Recompute (viz KNOWN_ISSUES 2026-12-13) a výpis položek hlásí terén s `asset: null`, což je nutné ověřit v editoru před exportem.
- Poznámka: São Miguel leží v sektorech x −43…−42; sektor `sec-0043+0012` je nový, `sec-0043+0011` (testovací okruh 0.0.1) zůstává.
- Další krok: editor bez ProMods -> načíst drafty, zkontrolovat terrain_mat (země/moře), Recompute jednou pro všechny sektory, Save, kopie `base/aux/data/desc/layer`, poté `check_compat.py` a `validate.py`.

## Dokončení 2026-12-14 (vše přes ETS2 MCP)
- Materiál terénu ověřen přes `def/world/terrain_material.sii`: `terrain_mat.0` = hlína, `terrain_mat.2` = tráva (grass_main). Terén přegenerován s `landAsset 2`.
- Finální draft **c8c49ca9-ca50-4a6c-9aac-762ca6bd09b4** (řetěz: 2ª Circular 727e5d4d → São Miguel s DEM → Santa Maria → střed → západ), 11 sektorů.
- Fast Recompute ve 3 dávkách (jobs d2b1c5dc, f1dfd4b7, 9438102f), Recompute + Save v izolovaném editoru, export ověřen MCP. Silnice v `sec-0042+0012` beze změny (base 4634 B, data 8044 B), terén v `.aux`.
- Sektory zkopírovány do `src/mod/map/europe` (záloha v `backups/`), `validate.py` PASS, 54 testů. R7 upraveno: prázdný `.data` z editoru má 24 B (nový test).
- Hra (preview, ručně se stejnými argumenty kvůli 55s limitu `launch_game_preview`): `Map loaded`, kamion na São Miguel [-167770; 4.4; 49992], tráva ostrova kolem silnice viditelná (`docs/img/0.0.3-sao-miguel-ingame.png`).
- Zbývá: terén je stupňovitý (pásy po 100 jednotkách, DEM jen São Miguel), moře/pobřežní materiál, ostatní ostrovy ve hře a na UI mapě neověřeny, kalibrace kotvy, Ponta Delgada 1:10. ProMods: test s ProMods nespuštěn (preview běží bez ProMods); kolize sektorů R2 PASS.
