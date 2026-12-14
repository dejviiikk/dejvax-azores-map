# 0.0.3 DEV (rozpracováno)
- MCP 1.3.0 ověřeno; obrysy 9 ostrovů (Nominatim/OSM) a světové náhledy ve 3 skupinách, viz `docs/ISLAND_GEOMETRY.md`. Zápis do draftu a kalibrace zatím ne.

# Changelog
## 0.0.2-dev (částečně)
- 2026-12-14: MCP 1.2.3. Silnice 2ª Circular přeimportovány jako JEDEN koridor (`corridorOnly` [8,6,5,2], 14 silnic `look1`, sdílené tečny; dřívějších 57 silnic byly překrývající se protisměrné pásy). Terén 0x42b846b7 (chybí `profile0`) smazán. Start kamionu nastaven (`set_player_start`, draft 727e5d4d). Fast Recompute sec-0042+0012: recompute 343 ms, save 225 ms, export OK; sektor v repu nahrazen, validate PASS (53 testů, součty přepočteny). Ve hře (preview): mapa se načte, v logu žádné `Unknown look`/`transition material`, kamion se spawnuje na nové silnici, vozovka se vykresluje správně. Jízda ~12 s (65 km/h) skončila převrácením kamionu mimo silnici (silnice je jen ~270 m); zatáčky po jedné, kolize, napojení a save/reload NEOVĚŘENY.
- MCP integrace přepsána na ets2-mcp 1.2.0 (`docs/MCP.md`). `tools/geo_projection.py` + `data/geo_projection.json`: projekce a srovnání měřítek 1:10/1:15/1:19, hranice 9 ostrovů (přibližné). R5 nově hlásí duplicitní SII jednotky (2 testy). Rozsah HashFS inventáře ověřen. Zastaralá dokumentace opravena.
- NEPROVEDENO: černý viewport, Recompute map, jízda, kolize, uložení/načtení, kalibrace podle měst, schválení měřítka (rozhoduje uživatel).
## 0.0.1 – Foundation Release (pre-release, technický prototyp)
- Sloučeno 0.0.1a–c: toolchain (checker R1–R7, HashFS inventář, build, součty, zálohy, porovnání logů), `tools/verify_promods.py` (ověření čtyř ProMods map z logu), `tools/validate.py` (testy + checker + součty + deterministický build), `docs/INSTALL.md`.
- Jediný sektor `sec-0043+0011`: T-křižovatka, okruh, terén, 4 domy, 9 stromů. SHA-256 balíčku `1098900487e7d2908f2d333a0a60eb0286c16c704ed3cc521ac6c794c9934f37`.
- Výsledky testů: `docs/TEST_REPORT.md`. NEOVĚŘENO (viz `docs/KNOWN_ISSUES.md`): Recompute map, kolize, herní načtení a jízda kamionem, vykreslení viewportu, kalibrace polohy.
- Toto NENÍ veřejná obsahová mapa.

## 0.0.1c-dev (součást 0.0.1)
- Sektor `sec-0043+0011` rozšířen přes ETS2 MCP (draft `351f3bda`): T-křižovatka (prefab `at_2o002`), uzavřený okruh (node 2 → smyčka → node 0 přes křižovatku), slepá odbočka na uzlu 1, terénní pás, 4 domy (`aca_4j004/4j005/4j001`), 9 stromů (`122`, `261`, `262`). Silnice y = 0 (rovina).
- Terén opraven na `terrain_mat.2` (původní `profile0` editor odmítl), draft `42a62ccd`. Editor s ProMods načetl mapu; validace editoru: 12 chyb, všechny v cizích sektorech (ProMods), žádná v `sec-0043+0011`. Checker R1–R7 a build PASS.
- NEOVĚŘENO: Recompute map, kolize, jízda kamionem, černý viewport (okno editoru zůstalo prázdné/šedé).
## 0.0.1b-dev (nevydáno)
- Checker: R2b (kolize se základní hrou/DLC), R5 parsuje SII jednotky, R6 vyžaduje úplnou neprázdnou sadu aux/base/data/desc/snd, R7 kontroluje hlavičky a velikost `.desc`, R1 ověřuje ikonu. SKIP nyní blokuje build.
- `tools/hashfs_inventory.py`: HashFS inventář (base_map + 11 DLC, 1148 sektorů; samokontrola `map/europe.mbd`). Iberia Rework vyřazena z inventáře (jen soubory z `promods_reference.txt`).
- `tools/sector_tool.py` (součty, zálohy, registr draftů), `tools/compare_logs.py`, deterministický build + `.sha256`, `docs/MCP.md`. 19 unit testů.
## 0.0.1a-dev (nevydáno)
- První vlastní sektor `sec-0043+0011`, opravený manifest, `.scs` sestaven a ověřen v editoru s 16 ProMods balíčky.
- Izolované prostředí (`-homedir`), skripty `setup_env.ps1`/`launch_editor.ps1`, referenční konfigurace 16 oficiálních ProMods balíčků, `analyze_log.py`, ověřené spuštění editoru a načtení mapy europe.

## 0.0.1-dev
- Přidán inventář sektorů ze zip listingů ProMods balíčků, Compatibility Checker, build/validate skripty, unit testy a dokumentace.
- Nepřidán žádný mapový sektor; build `.scs` je záměrně odmítnut.

## 0.0.2-dev (2026-12-13, pokračování)
- Ověřeno ve hře: sektor `sec-0043+0011` se vykreslí s ProMods po nahrazení souborů přepočítanými v editoru (Recompute + Save bez ProMods). Přidán volitelný `.layer`, kontrola R7 hlídá obálku `.desc` a hlavičku `.layer`.
- Rozhodnutí o měřítku: 1:19 mimo města, 1:10 ve městech.
- MCP issues: dejviiikk/ets2-map-editor-mcp#1 (`.desc`), #2 (`launch_editor` kód 53).
