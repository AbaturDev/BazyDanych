# Raport pomiarów

Czas transakcji to suma czasów jej instrukcji w przebiegu; `ROLLBACK` jest pominięty.
Koszt to `Cost` całej instrukcji (wiersz 0 planu) tego samego kursora co `plan_hash`.

| Zestaw | Seria |
|---|---|
| e3_bitmapa_zlaczeniowa | 2026-12-18_00-47-29 |

## Czasy: zestaw `e3_bitmapa_zlaczeniowa`

| Transakcja | Uruchomienia | Min [ms] | Max [ms] | Średnia [ms] |
|---|---:|---:|---:|---:|
| T1 | 5 | 17567.6 | 19894.3 | 18465.4 |
| T2 | 5 | 1937.6 | 2084.1 | 1985.6 |
| T3 | 5 | 1528.4 | 1731.2 | 1601.4 |
| T4 | 5 | 3666.7 | 3809.6 | 3737.6 |
| T5 | 5 | 507.2 | 615.9 | 567.2 |
| T6 | 5 | 9683.6 | 10441.3 | 9920.1 |
| Całe obciążenie | 5 | 34930.2 | 37540.2 | 36277.3 |

## Koszt instrukcji (różne wartości w serii rozdzielone `/`)

| Instrukcja | e3_bitmapa_zlaczeniowa |
|---|---:|
| T1 | 1236650 / 1594167 |
| T2 | 18076 / 18080 |
| T3 | 125861 / 125865 |
| T4.1 | 122463 |
| T4.2 | 4352 |
| T4.3 | 687 |
| T5 | 5802 |
| T6 | 8395 / 8396 |

## Powtarzalność planów (liczba różnych `plan_hash` w serii)

| Instrukcja | e3_bitmapa_zlaczeniowa |
|---|---:|
| T1 | 2 |
| T2 | 1 |
| T3 | 1 |
| T4.1 | 1 |
| T4.2 | 1 |
| T4.3 | 1 |
| T5 | 1 |
| T6 | 1 |
