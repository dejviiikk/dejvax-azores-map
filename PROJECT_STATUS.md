# Project status – 0.0.1 Foundation (pre-release, 2026-12-12)

## 0.0.2 DEV – checklist (stav 2026-12-13)

Recompute map se dělá JEDNOU na konci, až bude hotové vše ostatní.

| Bod | Stav |
|---|---|
| MCP 1.2.1 (rychlý Recompute), geo nástroje | hotovo (verze zapsána; fast recompute zatím neověřen) |
| Projekce, měřítko 1:19 mimo města / 1:10 ve městech (`data/geo_projection.json`, `regions`) | hotovo, kotva `verified:false` (kalibrace odložena) |
| Porovnání měřítek (`docs/SCALE_COMPARISON.md`) | hotovo, schváleno uživatelem |
| Kontrola duplicit SII (R5), R7 hlavičky/obálka `.desc` | hotovo |
| Inventář sektorů (ProMods + base/DLC) | hotovo, bez kolize |
| OSM + DEM vstupy, `data/geo_import_params.json` | hotovo |
| Silnice 2ª Circular → draft be7b3771, sektor `sec-0042+0012` exportován do `src/mod/map`, `.desc` opraveno | hotovo (57 silnic, 4 mosty/tunely vynechány) |
| validate.py PASS, testy 53 OK, build | hotovo |
| Recompute map + Save pro `sec-0042+0012` (a případné další dávky) | ČEKÁ, až na konci |
| MCP 1.2.3, silnice jako jeden koridor, terén 0x42b846b7 smazán, Fast Recompute sec-0042+0012 (343 ms), sektor v repu, validate PASS | hotovo 2026-12-14 |
| Herní preview: mapa se načte, spawn kamionu na silnici, vozovka OK, bez chyb look/material | ověřeno 2026-12-14 |
| Jízda po silnici (uživatel řídil, preview 2026-12-14): zatáčky (S-křivka) projety plynule, povrch, značení a AI provoz v pořádku | ověřeno |
| 0.0.2 DEV Foundation Completion | UZAVŘENO 2026-12-14. Mimo rozsah (přesun do dalších verzí): kolize, napojení na ProMods, save/reload, kalibrace kotvy, mosty/tunely |
| Kalibrace kotvy na reálné body | odloženo |

0.0.1b: MCP integrace a validace hotovy (viz CHANGELOG, `docs/MCP.md`); herní načtení a kalibrace polohy nadále neověřeny.

Podmínka dokončení (vlastní sektor načtený v ETS2 spolu se 4 ProMods mapami) **NENÍ splněna**. Release ani tag nevznikly.

| Úkol | Stav |
|---|---|
| GitHub repozitář | hotovo (soukromý) |
| Struktura, skripty | hotovo |
| Verze ETS2 / ProMods | ověřeno (viz COMPATIBILITY.md) |
| SCS Map Editor | součást eurotrucks2.exe; spuštěn s `-edit europe`, mapa europe načtena (log + screenshot okna, viewport černý) |
| Izolované prostředí | `-homedir`, 16 oficiálních ProMods modů, bez Iberie; originály nedotčeny |
| HashFS inventář | hotovo: sektory base+11 DLC (1148) sondou CityHash |
| Inventář sektorů | zip balíčky + base/DLC; bez Iberia Rework |
| Geografická poloha São Miguel | jen odhad z dat, neověřeno |
| Compatibility Checker | hotovo, 5 unit testů prošlo |
| První testovací sektor | `sec-0043+0011` (silnice + 2 modely, bez terénu), načítá se v editoru s ProMods (log + pozitivní kontrola) |
| `.scs` balíček | `dist/dejvax-azores-map-0.0.1-dev.scs` (build + checker PASS) |
| Načtení ve hře | editor ANO; herní režim/jízda NEOVĚŘENO |

**Stále neplatí podmínka dokončení v plném znění:** sektor je ověřen v editoru, ne v herním ETS2; chybí terén. Release/tag nevznikly.
