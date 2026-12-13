# 0.0.2 DEV – statické nálezy před dalším Recompute (2026-12-13)

## 1. Vzhled silnic
- Chyby `Unknown look name 'asph_new_01' / 'asp_rough_0x' / 'gravel_02' / 'metal_mesh' / '8_blkw'` a `Unable to find road transition material` v `editor.log.txt` se týkají šablon `/road_template/{un,fr,blkw}/*.pmd` z herních dat při Recompute celé mapy (10 řádků, žádný s UID našich položek). Nejsou způsobeny naší silnicí. Naše silnice používá look `look0`, který v logu žádnou chybu nevyvolal (TEST_REPORT 0.0.1a). Změna `look0` na „platné" názvy tedy není podložená.
- Dominantní chyba logu: `Void kdop volume detected! uid:0x…` (14 813×) – týká se položek z mapy, nikoli prokazatelně našich; nutno ověřit filtrem na UID sektoru před závěrem.
- Fialové plochy a rozbité polygony ve hře jsou proto nejspíš geometrie, ne materiál: dvousegmentová silnice z MCP s extrémními úhly/zakřivením a chybějící terén. Návrh: nejdřív prohlédnout geometrii v `preview_map_area` a přegenerovat silnici z `import_geo_roads` (OSM+DEM, MCP 1.2.0) s rozumným poloměrem, ne měnit look.
- Zdroj `look0`: žádný skript v repu jej nenastavuje; vzniká v `place_map_items` (MCP), tj. změna musí být ve vstupu volání nástroje (parametr roadLook).

## 2. Kotva a projekce
- `data/geo_projection.json`: kotva Cabo da Roca (38.7804, −9.4986) → (−94000, 44000), `verified:false`; ostrovy v lat/lon, `islands_game` zatím jen pro poměry 1:10/1:15/1:19 jednotně.
- Nesoulad: dva poměry (město 1:10 / mimo 1:19) nejsou v `islands_game` modelovány. Návrh struktury: `regions[]` s `{name, bbox_latlon, ratio, kind: city|rural}` a funkce, která bere poměr podle regionu; města (Ponta Delgada, Angra, Horta) jako 1:10 kruhy/obdélníky uvnitř ostrovního 1:19 rámce, s pásmem přechodu.
- Varování z logu: `Excessive sector boundary detected! (sec-0043+0011.desc, [172003, 48000])` – pochází z původního chybného `.desc`; po opravě ověřit, že se po Recompute neopakuje.
- `def/map_data.sii` (UI hranice minimapy/navigace) zatím neexistuje (`src/mod` má jen manifest a map); ostrov se přesto zobrazil na UI mapě.
- Kotvu kalibrovat až měřením skutečných bodů (`calibrate_geo_projection`), ne odhadem.

## 3. Inventář, SII, MCP 1.2.0
- Inventář: `data/sector_inventory_summary.json` – 1469 obsazených sektorů, 9 balíčků HashFS přeskočeno; cílová oblast x≈−170000 je volná (R2 PASS), potvrzeno ve hře.
- Duplicity SII: `duplicate_units` v `tools/check_compat.py` (R5) existuje a má testy; protože `src/mod/def` neexistuje, R5 se ve výsledku nijak neuplatní. Přidat až při vzniku `def/*.sii`.
- MCP 1.2.0: `docs/MCP.md` je aktuální; issues #1 (`.desc`), #2 (`launch_editor` kód 53), #3 (sektory nejsou herně hotové bez Recompute) otevřeny.

## Dávka před příštím Recompute (jedna)
1. Nová geometrie silnice okruhu (OSM+DEM nebo ruční) a terén; 2. všechny další sektory Azor v jedné dávce; 3. kotva/regiony 1:10 a 1:19 ve `geo_projection.json`; 4. `def/map_data.sii`; 5. až potom editor bez ProMods → Recompute (~3,9 h) → Save → kopie `base/aux/data/desc/layer`.

## Doplněno (2026-12-13, kolo 3)
- `tools/geo_projection.py`: `REGIONS` (rurální rámce ostrovů 1:19 + města Ponta Delgada, Angra, Horta 1:10 s `transition_m` 600), `ratio_at(lat, lon)` (interpolace 1/ratio v pásmu), `region_problems()` (město v rámci, překryv měst, poměr), `city_extent_sectors()` (města ~435–880 × 330–560 jednotek, tj. min. 1 sektor); `data/geo_projection.json` obsahuje `regions`. Testy `tests/test_geo_projection.py` (12), celkem 42 testů, validate PASS.
- Kontrola `Void kdop volume detected`: 14 813 různých UID v logu, bytový průchod `sec-0043+0011.{base,data,aux}` jako 8B LE hodnoty → 0 shod. Podporuje závěr, že nepatří nám (omezení: formát uložení UID v souboru není potvrzen).
- Postup OSM + DEM: `docs/GEO_INPUTS.md`.
