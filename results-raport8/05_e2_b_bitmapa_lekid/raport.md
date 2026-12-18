# Raport pomiarów

Czas transakcji to suma czasów jej instrukcji w przebiegu; `ROLLBACK` jest pominięty.
Koszt to `Cost` całej instrukcji (wiersz 0 planu) tego samego kursora co `plan_hash`.

| Zestaw | Seria |
|---|---|
| e2_b_bitmapa_lekid | 2026-12-18_00-29-54 |

## Czasy: zestaw `e2_b_bitmapa_lekid`

| Transakcja | Uruchomienia | Min [ms] | Max [ms] | Średnia [ms] |
|---|---:|---:|---:|---:|
| T1 | 5 | 140597.5 | 143196.4 | 141964.6 |
| T2 | 5 | 2025.9 | 2185.1 | 2093.6 |
| T3 | 5 | 1501.8 | 1631.9 | 1561.5 |
| T4 | 5 | 3508.6 | 3585.5 | 3567.6 |
| T5 | 5 | 523.3 | 540.0 | 533.9 |
| T6 | 5 | 9628.9 | 9812.8 | 9736.2 |
| Całe obciążenie | 5 | 158109.3 | 160656.3 | 159457.5 |

## Koszt instrukcji (różne wartości w serii rozdzielone `/`)

| Instrukcja | e2_b_bitmapa_lekid |
|---|---:|
| T1 | 40545974 / 47822122 / 61236643 / 61547935 |
| T2 | 18056 / 18071 / 18073 / 18080 |
| T3 | 125703 / 125858 / 125865 |
| T4.1 | 186082 / 189876 |
| T4.2 | 4488 / 4501 |
| T4.3 | 687 |
| T5 | 5799 / 5802 / 5803 |
| T6 | 8507 / 8508 / 8509 / 8512 |

## Powtarzalność planów (liczba różnych `plan_hash` w serii)

| Instrukcja | e2_b_bitmapa_lekid |
|---|---:|
| T1 | 2 |
| T2 | 1 |
| T3 | 1 |
| T4.1 | 1 |
| T4.2 | 1 |
| T4.3 | 1 |
| T5 | 1 |
| T6 | 1 |
