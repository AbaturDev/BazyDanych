# Raport pomiarów

Czas transakcji to suma czasów jej instrukcji w przebiegu; `ROLLBACK` jest pominięty.
Koszt to `Cost` całej instrukcji (wiersz 0 planu) tego samego kursora co `plan_hash`.

| Zestaw | Seria |
|---|---|
| e1_pokrywajacy | 2026-12-18_00-15-33 |

## Czasy: zestaw `e1_pokrywajacy`

| Transakcja | Uruchomienia | Min [ms] | Max [ms] | Średnia [ms] |
|---|---:|---:|---:|---:|
| T1 | 5 | 11211.0 | 12368.3 | 11614.2 |
| T2 | 5 | 1938.3 | 2036.9 | 1989.7 |
| T3 | 5 | 1508.0 | 1594.0 | 1544.2 |
| T4 | 5 | 3660.1 | 3998.1 | 3762.5 |
| T5 | 5 | 507.8 | 572.6 | 541.1 |
| T6 | 5 | 9696.1 | 10385.8 | 9949.4 |
| Całe obciążenie | 5 | 28635.8 | 30853.2 | 29401.1 |

## Koszt instrukcji (różne wartości w serii rozdzielone `/`)

| Instrukcja | e1_pokrywajacy |
|---|---:|
| T1 | 778535 / 788696 / 1192351 / 1198364 |
| T2 | 18051 / 18056 / 18071 / 18076 |
| T3 | 124317 / 125703 / 125858 / 125861 |
| T4.1 | 70100 / 70898 / 71495 |
| T4.2 | 4118 / 4126 / 4131 |
| T4.3 | 628 |
| T5 | 5740 / 5743 / 5744 |
| T6 | 8386 / 8388 / 8390 / 8392 |

## Powtarzalność planów (liczba różnych `plan_hash` w serii)

| Instrukcja | e1_pokrywajacy |
|---|---:|
| T1 | 2 |
| T2 | 1 |
| T3 | 1 |
| T4.1 | 1 |
| T4.2 | 1 |
| T4.3 | 1 |
| T5 | 1 |
| T6 | 1 |
