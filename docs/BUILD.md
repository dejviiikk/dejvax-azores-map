# Build
`python -I tools/build.py` spustí checker a zapíše `dist/dejvax-azores-map-0.0.1-dev.scs` (ZIP). Pokud checker selže, build skončí kódem 1. Build je deterministický a zapíše i `.scs.sha256`; SKIP i FAIL ho blokují. Archiv se nesmí nahrávat do repozitáře.
Instalace: zkopírovat do `Documents\Euro Truck Simulator 2\mod` v čistém testovacím profilu, v pořadí načítání pod ProMods.
