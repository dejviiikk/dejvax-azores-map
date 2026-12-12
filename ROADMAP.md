# Roadmap
- **0.0.1 DEV** – základ: nástroje, inventář, checker, dokumentace. Hotovo částečně; dokončení vyžaduje první sektor vytvořený v editoru a ověřené načtení ve hře.
- 0.0.2 DEV – (nezačato, čeká na zadání)
- Dále: kalibrace polohy São Miguel na reálných souřadnicích měst, terén, silnice, první uzavřený okruh. Celý ostrov a vlastní 3D modely zatím neplánovány.

## 0.0.1b DEV – nedostatky z auditu (k opravě)
- R6 přijímá prázdné mapové sektory (musí kontrolovat neprázdné soubory a úplnou sadu přípon).
- Build přijímá SKIP u kontroly kolizí (SKIP musí build zablokovat).
- R4/R5 nekontrolují skutečné SII identifikátory (parsovat `def/` a ověřit prefix uvnitř souborů).
- Manifest odkazuje na neexistující `mod_icon.jpg` (přidat ikonu nebo odstranit klíč).
- Inventář obsahuje Iberia Rework (vyloučit; referenční konfigurace ji už nemá).
- Geografické umístění São Miguel není ověřeno (kalibrovat v editoru podle měst).
- Doplnit HashFS inventář oficiálním SCS Game Archive Extractorem (není na stroji; stažení čeká na souhlas uživatele). Zatím jen počty záznamů z logu.
