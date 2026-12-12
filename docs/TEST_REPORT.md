# Test report (2026-12-12)
| Test | Výsledek |
|---|---|
| `python -I tools/validate.py` – 5 unit testů checkeru | PASS (Ran 5 tests, OK) |
| Checker na `src/mod` | R1 PASS, R2 SKIP, R3 PASS, R4/R5 PASS, **R6 FAIL** (žádný sektor) |
| `tools/build.py` | odmítnuto (očekávané) |
| Inventář sektorů | proběhl, 1469 sektorů; 9 HashFS archivů přeskočeno |
| Načtení v ETS2 | **NEPROVEDENO** (není mapový sektor, není editor); nebyl vytvořen žádný výsledek ze hry |
