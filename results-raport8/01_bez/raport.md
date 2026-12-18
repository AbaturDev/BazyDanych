# Raport pomiarów

Czas transakcji to suma czasów jej instrukcji w przebiegu; `ROLLBACK` jest pominięty.
Koszt to `Cost` całej instrukcji (wiersz 0 planu) tego samego kursora co `plan_hash`.

| Zestaw | Seria |
|---|---|
| bez | 2026-12-17_23-48-14 |

## Czasy: zestaw `bez`

| Transakcja | Uruchomienia | Min [ms] | Max [ms] | Średnia [ms] |
|---|---:|---:|---:|---:|
| T1 | 5 | 140588.3 | 143398.1 | 142336.5 |
| T2 | 5 | 1929.5 | 2020.1 | 1989.7 |
| T3 | 5 | 1500.1 | 1665.7 | 1560.0 |
| T4 | 5 | 2938.3 | 3265.3 | 3052.6 |
| T5 | 5 | 976.4 | 1243.0 | 1041.4 |
| T6 | 5 | 39503.2 | 40163.5 | 39842.1 |
| Całe obciążenie | 5 | 188253.2 | 190962.3 | 189822.3 |

## Koszt instrukcji (różne wartości w serii rozdzielone `/`)

| Instrukcja | bez |
|---|---:|
| T1 | 40522569 / 47516719 / 61236643 / 61548251 |
| T2 | 18031 / 18054 / 18056 / 18076 |
| T3 | 124456 / 125703 / 125768 / 125861 |
| T4.1 | 9270 / 9276 / 9282 / 9283 |
| T4.2 | 9583 / 9588 / 9595 / 9596 |
| T4.3 | 687 |
| T5 | 6611 / 6620 / 6623 / 6624 |
| T6 | 12710 / 12715 / 12717 / 12719 |

## Powtarzalność planów (liczba różnych `plan_hash` w serii)

| Instrukcja | bez |
|---|---:|
| T1 | 2 |
| T2 | 1 |
| T3 | 1 |
| T4.1 | 1 |
| T4.2 | 1 |
| T4.3 | 1 |
| T5 | 1 |
| T6 | 1 |
