# ETS2 MCP – integrace (0.0.2, MCP 1.2.3)
Od 2026-12-14 MCP 1.2.3 (sdílené tečny, `corridorOnly`, cache Fast Recompute, `set_player_start`, `launch_game_preview`). Fast Recompute ověřen v praxi: Map > Recompute map + Save Map (okno editoru je třeba obnovit z hlavního panelu), export do `<job>/export`, 343 ms. Herní preview: viz `docs/KNOWN_ISSUES.md` (55 s timeout, Steam dialogy).

Server `ets2` je verze **1.2.1** (nově `start_fast_recompute` – jen vybrané sektory plus sousedé, automatický export po Save Map – a `fast_recompute_status`; podle autora start editoru ~32 s, Recompute+uložení ~1 s, výstup zatím NEOVĚŘEN proti plnému Recomputu ani ve hře). Dříve 1.2.0 (`outputs/ets2-mcp/package.json`). Nové nástroje použitelné v projektu: `calibrate_geo_projection`, `geo_to_ets2`, `preview_geo_import`/`import_geo_roads` (OSM+DEM), `prepare_editor_script` (edit_build/edit_save), `editor_startup_timing`, `select_map_items`, `edit_map_items`, `map_draft_history`, `stage_map_in_editor`. Původně ověřeno 2026-12-12 proti serveru `ets2` (`ets2_status`: hra i extractor nalezeny). Cesty MCP: hra `D:/SteamLibrary/.../Euro Truck Simulator 2`, domov v Dokumentech, pracovní složka MCP mimo repozitář.

## Použité nástroje a jejich role v projektu
| Nástroj | Použití |
|---|---|
| `list_map_drafts` | zdroj evidence draftů (24 draftů, 1 označený štítkem; ostatní jsou testovací `sec+0000+0000`) |
| `export_map_sectors` | export sektorů z draftu do `src/mod/map/europe`; **nejdřív vždy `checkOnly: true`**, nepřepisuje existující soubory (ověřeno: hlásí překryv u `sec-0043+0011`) |
| `list_archives` | seznam archivů hry/DLC (116 `.scs`), vstup pro HashFS inventář |
| `list_map_files` | sektory uložené editorem v `mod/user_map` (nyní prázdné) |
| `archive_map_draft` | odklizení hotového draftu po exportu (nic nemaže) |
| `read_editor_log` | vstup pro `tools/compare_logs.py` |

## Doporučený postup exportu
1. `python -I tools/sector_tool.py backup`
2. `export_map_sectors` s `checkOnly: true` a `occupiedDirectories` (rozbalené sektory, pokud existují)
3. export naostro (jen když cíl sektor neobsahuje)
4. `python -I tools/sector_tool.py register <draftId> "<štítek>" <sektor>` + `checksums`
5. `python -I tools/validate.py` (R1–R7) a `python -I tools/build.py`
6. po testu v editoru porovnat logy: `python -I tools/compare_logs.py before.log after.log`

## Geografická projekce
`tools/geo_projection.py --write` generuje `data/geo_projection.json` (kotva + měřítka); po změření měst v editoru kotvu přepočítat přes `calibrate_geo_projection`. Podrobnosti: `docs/SCALE_COMPARISON.md`.

## Omezení
MCP se z Pythonu volat nedá; proto je evidence draftů v `data/sector_registry.json` ručně zapsaná příkazem `register`. Serena MCP se v této relaci nepřipojila (`CONNECTION_CLOSED`), nepoužita.
