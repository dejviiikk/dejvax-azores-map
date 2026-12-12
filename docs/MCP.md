# ETS2 MCP – integrace (0.0.1b)
Ověřeno 2026-12-12 proti aktuálnímu MCP serveru `ets2` (`ets2_status`: hra i extractor nalezeny). Cesty MCP: hra `D:/SteamLibrary/.../Euro Truck Simulator 2`, domov v Dokumentech, pracovní složka MCP mimo repozitář.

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

## Omezení
MCP se z Pythonu volat nedá; proto je evidence draftů v `data/sector_registry.json` ručně zapsaná příkazem `register`. Serena MCP se v této relaci nepřipojila (`CONNECTION_CLOSED`), nepoužita.
