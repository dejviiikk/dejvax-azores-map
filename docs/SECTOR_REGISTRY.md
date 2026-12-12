# Sector registry
Generováno `tools/inventory_sectors.py` ze zip listingů (jen názvy sektorů, 6 balíčků). Sloupec v `data/occupied_sectors.csv`. Sektor = `map/europe/sec<x><y>.*`, mřížka po 4000 jednotkách.

- Unikátních obsazených sektorů: **1469**, bbox x −37…51, y −42…26.
- ProMods EU 1257, Middle-East 75, Maghreb 17 (+4 v connectoru), Great Steppe 123, Iberia RW 73.
- Překryvy: EU×(Maghreb/Iberia/connector) 76 sektorů; ME×TGS 0.

## Odhad polohy São Miguel (NEOVĚŘENO)
Západní pobřeží Portugalska je v datech kolem x = −24 (y ≈ 10…16). Při měřítku ETS2 ≈ 1:19 je ~1450 km k Azorám ≈ 76 km ve hře ≈ 19 sektorů na západ, tj. x ≈ −43…−45, y ≈ 9…13. Oblast x −46…−40 je v inventáři zcela volná. Skutečné souřadnice se musí zkalibrovat podle měst (Lisabon) přímo v editoru; směr osy y a velikost sektoru jsem z dat neověřil. Otevřené riziko: zda `europe.mbd` ProMods omezuje rozsah načítaných sektorů.

Inventář base/DLC: `data/hashfs_sectors.csv` (1148 sektorů). Iberia Rework je vyřazena z inventáře i referenční konfigurace.

## Vlastní sektory
| Sektor | Draft | SHA-256 |
|---|---|---|
| `sec-0043+0011` | `a203f07c-c510-4047-ba90-b26c2da6faeb` | `data/sector_checksums.json`, evidence `data/sector_registry.json` |
