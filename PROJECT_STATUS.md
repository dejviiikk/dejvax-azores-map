# Project status – 0.0.1 Foundation (pre-release, 2026-12-12)

0.0.2 (částečně): MCP 1.2.0, `data/geo_projection.json`, `docs/SCALE_COMPARISON.md`, kontrola duplicit SII (R5). Interaktivní body (viewport, Recompute, jízda, kolize, save/reload) NEPROVEDENY.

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
