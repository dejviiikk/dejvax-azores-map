# Roadmap
- **0.0.1 DEV** – základ: nástroje, inventář, checker, dokumentace. Hotovo částečně; dokončení vyžaduje první sektor vytvořený v editoru a ověřené načtení ve hře.
- 0.0.2 DEV – (částečně: offline část hotova – projekce, měřítka, kontrola duplicit SII, MCP 1.2.0; interaktivní ověření editor/hra zbývá) Recompute map, kolize, herní jízda, řešení viewportu editoru, kalibrace polohy São Miguel.
- Dále: kalibrace polohy São Miguel na reálných souřadnicích měst, terén, silnice, první uzavřený okruh. Celý ostrov a vlastní 3D modely zatím neplánovány.

## 0.0.1b DEV – nedostatky z auditu (opraveno kromě označených)
- ✅ R6 přijímá prázdné mapové sektory (musí kontrolovat neprázdné soubory a úplnou sadu přípon).
- ✅ Build přijímá SKIP u kontroly kolizí (SKIP musí build zablokovat).
- ✅ R4/R5 nekontrolují skutečné SII identifikátory (parsovat `def/` a ověřit prefix uvnitř souborů).
- ✅ (manifest `mod_icon.jpg` neodkazuje; R1 to hlídá) Manifest odkazuje na neexistující `mod_icon.jpg` (přidat ikonu nebo odstranit klíč).
- ✅ Inventář obsahuje Iberia Rework (vyloučit; referenční konfigurace ji už nemá).
- ⏳ (zbývá, ruční práce v editoru) Geografické umístění São Miguel není ověřeno (kalibrovat v editoru podle měst).
- ✅ HashFS inventář sektorů base/DLC hotov bez extraktoru (CityHash sondy); ProMods `assets/model` HashFS balíčky sektory nenesou a neinventarizují se.
