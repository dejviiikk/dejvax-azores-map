# Dejvax Azores Map

Mapový mod pro Euro Truck Simulator 2 přidávající souostroví Azory (první cíl: São Miguel), kompatibilní s ProMods (EU, Middle-East, Maghreb, The Great Steppe).

**Stav: 0.0.1 Foundation (pre-release, technický prototyp, ne veřejná mapa).** Jeden zkušební sektor ověřený v editoru s ProMods; herní režim a jízda neověřeny. Instalace: [docs/INSTALL.md](docs/INSTALL.md). Viz [PROJECT_STATUS.md](PROJECT_STATUS.md).

## Co repozitář obsahuje
- `tools/inventory_sectors.py` – read-only inventář sektorů nainstalovaných ProMods balíčků (jen výpis zip adresářů, nic se nekopíruje).
- `tools/hashfs_inventory.py` – read-only inventář sektorů základní hry a DLC (HashFS, bez extrakce).
- `tools/check_compat.py` – Compatibility Checker R1–R7 (manifest, kolize s ProMods i hrou/DLC, `europe.mbd`, cizí soubory, parsování SII, úplnost a struktura sektorů).
- `tools/sector_tool.py` – SHA-256 součty, zálohy sektorů, evidence draftů.
- `tools/compare_logs.py` – porovnání logů před/po.
- `tools/build.py` – sestaví `dist/*.scs`; odmítne, dokud neexistuje skutečný sektor.
- `tools/validate.py` – unit testy + checker.
- `data/` – souřadnice obsazených sektorů (jen čísla, žádný obsah ProMods).
- `docs/` – MCP,  editor, kompatibilita, registr sektorů, build, testy, známé problémy.

## Rychlý start
```powershell
python -I tools/inventory_sectors.py
python -I tools/hashfs_inventory.py
python -I tools/validate.py
python -I tools/build.py
```
Repozitář nikdy neobsahuje soubory ProMods, základní hry ani DLC (`*.scs` je v `.gitignore`).
