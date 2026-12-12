# Editor setup (opraveno v 0.0.1a)
Map Editor je součást `eurotrucks2.exe` (ne samostatný program). Spouští se `-edit europe` (alternativně konzolí `edit`).

## Izolované prostředí (ověřeno 2026-12-12)
- `-homedir C:\dev\dev\dejvax-azores-env\home` ⇒ skutečný herní adresář je **`...\home\Euro Truck Simulator 2\`** (ne přímo `home`). Tam vzniká `config.cfg`, `game.log.txt`, `editor.log.txt`, `mod\`, `profiles\`, `steam_profiles\`.
- `tools/setup_env.ps1` vytvoří `home\Euro Truck Simulator 2\mod` z **hardlinků** na 16 oficiálních ProMods souborů (`tools/promods_reference.txt`). Originální složka modů se jen čte; Iberia Rework a ostatní neoficiální mapy jsou vyloučeny.
- `tools/launch_editor.ps1 -Edit` spustí hru s `-homedir -noworkshop -unlimitedlog -nointro -edit europe`.
- Editor si sám aktivuje všech 16 modů ze složky `mod` (profil není pro editor potřeba).
- Originální `config.cfg` a `game.log.txt` v Dokumentech mají čas poslední změny 18:50, tedy před našimi běhy (nezměněno).
- Upozornění: v izolovaném domovu se objevil `steam_profiles\64656A766178` (Steam Cloud). V izolovaném profilu nic neukládej/neměň.

## Zbývá ručně
V okně Map Editoru vytvořit jeden sektor (silnice, terén, objekt) ve volné oblasti, uložit, a nové `sec*` soubory zkopírovat do `src/mod/map/europe/` (bez `europe.mbd`). Poté `tools/validate.py`, `tools/build.py`.
