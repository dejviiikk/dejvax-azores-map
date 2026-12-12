# Compatibility
Ověřeno z `manifest.sii` v balíčcích (2026-12-12), hra ETS2 `1.62.3.3` (z `eurotrucks2.exe`):

| Balíček | Název | Verze | compatible_versions |
|---|---|---|---|
| promods-eu-map-v285 | ProMods Map Package | 2.85 | 1.62.* |
| promods-me-defmap-v285 | ProMods Middle-East Add-on | 2.85 | 1.62.* |
| promods-ma-defmap-v105 (+cnx-pm-eu) | ProMods Maghreb | 1.0.5 | 1.62.* |
| promods-tgs-defmap-v171 | ProMods The Great Steppe | 1.7.1 | 1.62.* |

Poznámky: `promods-eu-map` dodává `map/europe.mbd`; náš balíček ho dodávat nesmí (checker R3). Iberia Rework 1.41 je v mod složce, ale není součástí referenční konfigurace a inventář ji od 0.0.1b vynechává.

**Základní hra a DLC:** `tools/hashfs_inventory.py` ověřil 1148 sektorů v `base_map` a 11 DLC (rozsah x,y −70…70, samokontrola OK); sektor `-43/+11` ani okolí Azor (x −50…−30, y 0…25) není obsazen. ProMods `assets/model` HashFS balíčky mapové sektory nenesou.

Checker pravidla: R1 manifest+ikona, R2/R2b kolize s ProMods/hrou, R3 žádný `europe.mbd`, R4 jen vlastní soubory, R5 SII jednotky s prefixem `dejvax_azores`, R6 úplná neprázdná sada sektoru, R7 struktura sektoru. SKIP blokuje build.
