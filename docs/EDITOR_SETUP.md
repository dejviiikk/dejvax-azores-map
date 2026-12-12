# Editor setup
Stav na tomto stroji: žádný samostatný SCS Map Editor ani `editor*.exe` nenalezen; hra je `1.62.3.3s` v `D:\SteamLibrary\steamapps\common\Euro Truck Simulator 2`. Editor jsem nespouštěl.

## Co zbývá udělat ručně (podle dokumentace SCS modding komunity, na tomto stroji neověřeno)
1. **Nepoužívej profil `dejvax2` ani stávající `config.cfg`** (244 aktivních modů, auditní zálohy z 2026-12-12). Vytvoř samostatný čistý profil.
2. V čistém profilu aktivuj jen ProMods EU 2.85, Middle-East 2.85, Maghreb 1.05, The Great Steppe 1.71 (a jejich assets/models balíčky). Třetí strany (např. Iberia RW) nepřidávej.
3. Zapni vývojářský režim (`g_developer 1`, `g_console 1` v `config.cfg`) – u čistého profilu zálohuj soubor před úpravou.
4. V hlavním menu otevři konzoli a spusť `edit` (vestavěný map editor). Načti mapu `europe` s ProMods mody.
5. Vytvoř jeden nový sektor v odhadované oblasti z `docs/SECTOR_REGISTRY.md` (jen 1 sektor: silnice, terén, 1 objekt). Nesahej do existujících sektorů.
6. Ulož mimo ProMods; do `src/mod/map/europe/` zkopíruj jen nové soubory `sec±XXXX±YYYY.*` a **ne** `europe.mbd`. Přesný postup uložení (včetně toho, zda editor zapíše i `.mbd`) ověř v editoru.
7. Spusť `python -I tools/validate.py` a `python -I tools/build.py`.
