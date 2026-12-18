# Raport pomiarów

Czas transakcji to suma czasów jej instrukcji w przebiegu; `ROLLBACK` jest pominięty.
Koszt to `Cost` całej instrukcji (wiersz 0 planu) tego samego kursora co `plan_hash`.

| Zestaw | Seria |
|---|---|
| e2_a_btree_lekid | 2026-12-18_00-22-15 |

## Czasy: zestaw `e2_a_btree_lekid`

| Transakcja | Uruchomienia | Min [ms] | Max [ms] | Średnia [ms] |
|---|---:|---:|---:|---:|
| T1 | 5 | 21033.2 | 23593.6 | 22025.0 |
| T2 | 5 | 2040.3 | 2152.8 | 2102.0 |
| T3 | 5 | 1492.6 | 1606.8 | 1544.1 |
| T4 | 5 | 3494.9 | 3655.0 | 3582.5 |
| T5 | 5 | 522.8 | 586.4 | 554.4 |
| T6 | 5 | 9732.9 | 9935.8 | 9821.8 |
| Całe obciążenie | 5 | 38692.7 | 40950.9 | 39630.0 |

## Koszt instrukcji (różne wartości w serii rozdzielone `/`)

| Instrukcja | e2_a_btree_lekid |
|---|---:|
| T1 | 4699933 / 5542339 / 7135458 |
| T2 | 18071 / 18076 / 18080 |
| T3 | 125858 / 125861 / 125865 |
| T4.1 | 261914 / 267279 |
| T4.2 | 4605 / 4618 |
| T4.3 | 687 |
| T5 | 5799 / 5802 |
| T6 | 8507 / 8511 / 8512 |

## Powtarzalność planów (liczba różnych `plan_hash` w serii)

| Instrukcja | e2_a_btree_lekid |
|---|---:|
| T1 | 2 |
| T2 | 1 |
| T3 | 1 |
| T4.1 | 1 |
| T4.2 | 1 |
| T4.3 | 1 |
| T5 | 1 |
| T6 | 1 |
