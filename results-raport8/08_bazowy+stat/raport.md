# Raport pomiarów

Czas transakcji to suma czasów jej instrukcji w przebiegu; `ROLLBACK` jest pominięty.
Koszt to `Cost` całej instrukcji (wiersz 0 planu) tego samego kursora co `plan_hash`.

| Zestaw | Seria |
|---|---|
| bazowy+stat | 2026-12-18_01-16-59 |

## Czasy: zestaw `bazowy+stat`

| Transakcja | Uruchomienia | Min [ms] | Max [ms] | Średnia [ms] |
|---|---:|---:|---:|---:|
| T1 | 5 | 19566.1 | 20219.5 | 19807.1 |
| T2 | 5 | 1841.4 | 2155.2 | 1959.9 |
| T3 | 5 | 1727.5 | 1871.3 | 1804.5 |
| T4 | 5 | 1092.2 | 1296.2 | 1149.2 |
| T5 | 5 | 400.6 | 448.1 | 415.7 |
| T6 | 5 | 17237.6 | 17989.2 | 17578.7 |
| Całe obciążenie | 5 | 42338.1 | 43282.6 | 42715.2 |

## Koszt instrukcji (różne wartości w serii rozdzielone `/`)

| Instrukcja | bazowy+stat |
|---|---:|
| T1 | 429642 / 503217 / 649053 |
| T2 | 195927 |
| T3 | 843254 |
| T4.1 | 4904 |
| T4.2 | 4768 |
| T4.3 | 687 |
| T5 | 4655 |
| T6 | 366525 |

## Powtarzalność planów (liczba różnych `plan_hash` w serii)

| Instrukcja | bazowy+stat |
|---|---:|
| T1 | 1 |
| T2 | 1 |
| T3 | 1 |
| T4.1 | 1 |
| T4.2 | 1 |
| T4.3 | 1 |
| T5 | 1 |
| T6 | 1 |
