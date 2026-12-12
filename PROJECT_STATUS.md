# Project status – 0.0.1a DEV: ROZPRACOVÁNO (2026-12-12)

Podmínka dokončení (vlastní sektor načtený v ETS2 spolu se 4 ProMods mapami) **NENÍ splněna**. Release ani tag nevznikly.

| Úkol | Stav |
|---|---|
| GitHub repozitář | hotovo (soukromý) |
| Struktura, skripty | hotovo |
| Verze ETS2 / ProMods | ověřeno (viz COMPATIBILITY.md) |
| SCS Map Editor | součást eurotrucks2.exe; spuštěn s `-edit europe`, mapa europe načtena (log + screenshot okna, viewport černý) |
| Izolované prostředí | `-homedir`, 16 oficiálních ProMods modů, bez Iberie; originály nedotčeny |
| HashFS inventář | jen počty záznamů z logu; Extractor nestažen |
| Inventář sektorů | částečný: zip balíčky ano, HashFS (base/DLC) ne |
| Geografická poloha São Miguel | jen odhad z dat, neověřeno |
| Compatibility Checker | hotovo, 5 unit testů prošlo |
| První testovací sektor | `sec-0043+0011` (silnice + 2 modely, bez terénu), načítá se v editoru s ProMods (log + pozitivní kontrola) |
| `.scs` balíček | `dist/dejvax-azores-map-0.0.1-dev.scs` (build + checker PASS) |
| Načtení ve hře | editor ANO; herní režim/jízda NEOVĚŘENO |

**Stále neplatí podmínka dokončení v plném znění:** sektor je ověřen v editoru, ne v herním ETS2; chybí terén. Release/tag nevznikly.
