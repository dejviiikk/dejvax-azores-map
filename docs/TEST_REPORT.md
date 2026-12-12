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

## 0.0.1a – první vlastní sektor (2026-12-12, přes ETS2 MCP + izolovaný editor)
Sektor `sec-0043+0011.{base,data,aux,desc,snd}` vygenerován nástrojem `place_map_items` (silnice `look0` ze 2 segmentů, model `shr_0j001` betonová zábrana, model `4j002` sklad). Poloha světová x −170000, z 46000 (sektor −43/+11; volný podle inventáře).

| Test | Výsledek (zdroj: `editor.log.txt` izolovaného prostředí) |
|---|---|
| Samostatná mapa s draftem v editoru | PASS – „Map loaded" za <1 s, bez chyby sektoru |
| Zjištění platných modelů | `blkw_2t004`, `2t00w`, `5428`, `2g008`, `tx_1e00a`, `mt_1d00v`, `ne_15002` → „Unknown variant name 'default'" (vyřazeny); `shr_0j001`, `4j002` a silnice `look0` bez chyby |
| Manifest | Opraveno: `mod_package : .package_name` (předtím „unit name ... wrong format" → balíček se nepřipojil). Odstraněn odkaz na neexistující ikonu |
| `.scs` připojen spolu s 16 ProMods | PASS – „Mod "Dejvax Azores Map (DEV)" has been mounted", „Active 18 mods" (16 ProMods + náš + user_map) |
| `-edit europe` s naším sektorem | PASS – „Map loaded", „Sectors' trees finished"; žádná chyba u UID našich položek |
| Pozitivní kontrola | Dočasný balíček se záměrně chybnou variantou modelu → log „Unknown variant name 'zzcontrol' ... (uid:0x42F81502BC44B29A)" ⇒ sektor z balíčku se v europe opravdu načítá. Poté vrácen skutečný balíček |
| Checker | R1 PASS, R2 PASS (žádná kolize s 1469), R3 PASS, R4/R5 PASS, R6 PASS |
| Vizuální ověření | NEPROVEDENO (viewport při snímku okna černý) |
| Načtení v herním ETS2 (ne editor) a jízda | NEPROVEDENO |
| Terén | NEVYTVOŘEN (nástroj umí jen modely a silnice) |

## 0.0.1 Foundation – finální ověření (2026-12-12)
Balíček `dejvax-azores-map-0.0.1.scs`, SHA-256 `1098900487e7d2908f2d333a0a60eb0286c16c704ed3cc521ac6c794c9934f37` (stejný obsah byl načten v editoru jako `0.0.1b-dev`).

| Test | Výsledek |
|---|---|
| `python -I tools/validate.py` | PASS – 25 unit testů, checker R1–R7 (+R2b), součty sektoru, build, determinismus (dvojí build = stejný SHA-256), checker na `.scs` |
| Editor `-edit europe`, 16 ProMods + náš balíček (`verify_promods.py`) | PASS – Europe 8/8, Middle-East 2/2, Maghreb 4/4, The Great Steppe 2/2; náš balíček namountován; „Map loaded“; 0 chyb odkazujících na náš balíček/sektor |
| Validace editoru | 12 položek s chybou, všechny v cizích sektorech (ProMods); žádná v `sec-0043+0011` |
| Log před/po (`compare_logs.py`) | bez nových chyb u našich položek; opraven terén (`profile0` → `terrain_mat.2`) |
| `inconsistent linkage` 0x47E4C11095800001 | předexistující ProMods (je i v logu před našimi změnami) |
| Recompute map (`edit_build`) | NEPROVEDENO |
| Kolize, výška vozovky v jízdě | NEPROVEDENO (vozovka y = 0 dle dat draftu) |
| Herní režim, jízda kamionem | NEPROVEDENO |
| Viewport editoru | NEVYŘEŠENO (šedá/černá plocha, kresba mapy nepotvrzena) |
| Kalibrace polohy São Miguel | NEPROVEDENO (jen odhad) |

Data: `data/promods_verification.json`.
