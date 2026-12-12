# Dejvax Azores Map

Mapový mod pro Euro Truck Simulator 2 přidávající souostroví Azory (první cíl: São Miguel), kompatibilní s ProMods (EU, Middle-East, Maghreb, The Great Steppe).

**Stav: 0.0.1 DEV – ROZPRACOVÁNO.** Neexistuje zatím žádný mapový sektor ani instalovatelný `.scs`. Viz [PROJECT_STATUS.md](PROJECT_STATUS.md).

## Co repozitář obsahuje
- `tools/inventory_sectors.py` – read-only inventář sektorů nainstalovaných ProMods balíčků (jen výpis zip adresářů, nic se nekopíruje).
- `tools/check_compat.py` – Compatibility Checker (kolize sektorů, `europe.mbd`, cizí soubory, manifest).
- `tools/build.py` – sestaví `dist/*.scs`; odmítne, dokud neexistuje skutečný sektor.
- `tools/validate.py` – unit testy + checker.
- `data/` – souřadnice obsazených sektorů (jen čísla, žádný obsah ProMods).
- `docs/` – editor, kompatibilita, registr sektorů, build, testy, známé problémy.

## Rychlý start
```powershell
python -I tools/inventory_sectors.py
python -I tools/validate.py
python -I tools/build.py
```
Repozitář nikdy neobsahuje soubory ProMods, základní hry ani DLC (`*.scs` je v `.gitignore`).
