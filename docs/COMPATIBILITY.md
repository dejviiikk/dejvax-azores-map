# Compatibility
Ověřeno z `manifest.sii` v balíčcích (2026-12-12), hra ETS2 `1.62.3.3` (z `eurotrucks2.exe`):

| Balíček | Název | Verze | compatible_versions |
|---|---|---|---|
| promods-eu-map-v285 | ProMods Map Package | 2.85 | 1.62.* |
| promods-me-defmap-v285 | ProMods Middle-East Add-on | 2.85 | 1.62.* |
| promods-ma-defmap-v105 (+cnx-pm-eu) | ProMods Maghreb | 1.0.5 | 1.62.* |
| promods-tgs-defmap-v171 | ProMods The Great Steppe | 1.7.1 | 1.62.* |

Poznámky: `promods-eu-map` dodává `map/europe.mbd`; náš balíček ho dodávat nesmí (checker R3). Na stroji je navíc třetí mod Iberia RW 1.41 (také zapisuje do `map/europe` a nese `.mbd`) – v inventáři je zahrnut, ale není součástí podporované čtveřice.

**Nezkontrolováno:** sektory základní hry a DLC a ProMods `assets/model` balíčky jsou HashFS archivy, které inventář nečte. Kolize s nimi tedy není vyloučena, jen nepravděpodobná (Atlantik daleko západně od mapy).

Checker pravidla: R1 manifest, R2 kolize sektorů, R3 žádný `europe.mbd`, R4/R5 jen vlastní soubory a prefix `dejvax_azores`, R6 existuje skutečný sektor.
