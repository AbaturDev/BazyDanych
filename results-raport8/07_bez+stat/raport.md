# Raport pomiarów

Czas transakcji to suma czasów jej instrukcji w przebiegu; `ROLLBACK` jest pominięty.
Koszt to `Cost` całej instrukcji (wiersz 0 planu) tego samego kursora co `plan_hash`.

| Zestaw | Seria |
|---|---|
| bez+stat | 2026-12-18_00-54-38 |

## Czasy: zestaw `bez+stat`

| Transakcja | Uruchomienia | Min [ms] | Max [ms] | Średnia [ms] |
|---|---:|---:|---:|---:|
| T1 | 5 | 138499.5 | 139962.3 | 139211.4 |
| T2 | 5 | 1806.1 | 1997.1 | 1886.5 |
| T3 | 5 | 1714.3 | 1765.3 | 1746.7 |
| T4 | 5 | 1348.4 | 1517.0 | 1421.9 |
| T5 | 5 | 222.0 | 237.6 | 228.5 |
| T6 | 5 | 71625.5 | 72447.8 | 72025.3 |
| Całe obciążenie | 5 | 215636.6 | 216862.1 | 216520.2 |

## Koszt instrukcji (różne wartości w serii rozdzielone `/`)

| Instrukcja | bez+stat |
|---|---:|
| T1 | 4356958 / 5629602 |
| T2 | 207089 |
| T3 | 843254 |
| T4.1 | 7391 |
| T4.2 | 7660 |
| T4.3 | 687 |
| T5 | 5797 |
| T6 | 10436 |

## Powtarzalność planów (liczba różnych `plan_hash` w serii)

| Instrukcja | bez+stat |
|---|---:|
| T1 | 1 |
| T2 | 1 |
| T3 | 1 |
| T4.1 | 1 |
| T4.2 | 1 |
| T4.3 | 1 |
| T5 | 1 |
| T6 | 1 |
