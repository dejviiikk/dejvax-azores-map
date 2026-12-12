# Instalace – Dejvax Azores Map 0.0.1 (technický prototyp)
**Toto není hratelná mapa.** Balíček obsahuje jediný zkušební sektor (`sec-0043+0011`) daleko na západ od ProMods; slouží k ověření toolchainu. Nesnažte se ho instalovat do hlavního herního profilu.

## Požadavky
- Euro Truck Simulator 2 **1.62.x** (balíček deklaruje `compatible_versions: 1.62.*`; testováno na 1.62.3.3).
- ProMods (volitelné, ale to je ověřená konfigurace): Europe 2.85, Middle-East 2.85, Maghreb 1.05 + Europe connector, The Great Steppe 1.71. Seznam souborů: `tools/promods_reference.txt`.
- Balíček **neobsahuje** žádný obsah hry, DLC ani ProMods a nedodává `europe.mbd`.

## Postup
1. Stáhněte `dejvax-azores-map-0.0.1.scs` a `.sha256` z GitHub pre-release.
2. Ověřte součet (PowerShell): `(Get-FileHash dejvax-azores-map-0.0.1.scs -Algorithm SHA256).Hash` musí odpovídat souboru `.sha256` (`1098900487e7d2908f2d333a0a60eb0286c16c704ed3cc521ac6c794c9934f37`).
3. Doporučeno: izolované prostředí, ne váš hlavní domov. Z repozitáře `tools/setup_env.ps1` vytvoří izolovaný domov s 16 oficiálními ProMods balíčky; `tools/launch_editor.ps1 -Edit` spustí Map Editor (`-homedir`, `-edit europe`). Steam při tom vyžádá potvrzení „Spuštění hry s vlastními parametry“.
4. Zkopírujte `.scs` do `<domov>\Euro Truck Simulator 2\mod\`. Balíček je ZIP bez HashFS.
5. V editoru ověřte načtení: v `editor.log.txt` musí být `Mod "Dejvax Azores Map (DEV)" has been mounted` a `Map loaded`; `python -I tools/verify_promods.py editor.log.txt` ověří všechny čtyři ProMods mapy i náš balíček.

## Odinstalace
Smažte `.scs` z `mod`. Do uložených her ani profilů balíček nic nezapisuje.

## Známá omezení
Viz [KNOWN_ISSUES.md](KNOWN_ISSUES.md) a [TEST_REPORT.md](TEST_REPORT.md): herní načtení, Recompute map, kolize a jízda kamionem **nebyly ověřeny**; poloha vůči reálným Azorám není zkalibrována.
