# Changelog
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
