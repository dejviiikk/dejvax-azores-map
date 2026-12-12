# Test report
## 0.0.1 (2026-12-12)
5 unit testů checkeru PASS; checker na prázdném `src/mod` R6 FAIL; build odmítnut.

## 0.0.1a – spuštění editoru (2026-12-12 ~19:00, skutečný běh)
Příkaz: `eurotrucks2.exe -homedir C:\dev\dev\dejvax-azores-env\home -noworkshop -unlimitedlog -nointro -edit europe` (Steam spustil proces znovu, jiné PID než Start-Process – běžné).

| Kontrola | Výsledek (zdroj) |
|---|---|
| Okno editoru | PASS – titulek „Map editor - /map/europe.mbd", viditelný toolbar/menu (screenshot) |
| 16 modů aktivních a připojených | PASS – `editor.log.txt`: „Active 16 mods", 16× „has been mounted"; žádná Iberia |
| Mapa europe načtena | PASS – log: „Map base sectors successfully loaded", „Map sectors loading finished" (1:42), „Map loaded", „Sectors' trees finished" |
| Viewport | NEJASNÉ – screenshot (PrintWindow) ukázal černou plochu; vykreslení mapy nepotvrzeno |
| Chyby v logu | 215 `<ERROR>`, 62 warnings – převážně chyby obsahu ProMods/DLC (např. 51× `[unit] File ...`, 28× oversize trajectory, terrain point count, ferry links). Žádná nesouvisí s naším balíčkem (ten nebyl načten). 1× `Failed to open /home/editor/europe.mbd` (neexistující autosave při prvním běhu) |
| Vlastní sektor / .scs | NEPROVEDENO |
| Načtení naší mapy v ETS2 | NEPROVEDENO |

Analýza: `python -I tools/analyze_log.py <editor.log.txt>` → `data/log_analysis.json`, `data/hashfs_entries.csv` (počty záznamů 116 HashFS archivů z validace hry).
