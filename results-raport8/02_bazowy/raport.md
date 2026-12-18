# Raport pomiarów

Czas transakcji to suma czasów jej instrukcji w przebiegu; `ROLLBACK` jest pominięty.
Koszt to `Cost` całej instrukcji (wiersz 0 planu) tego samego kursora co `plan_hash`.

| Zestaw | Seria |
|---|---|
| bazowy | 2026-12-18_00-08-16 |

## Czasy: zestaw `bazowy`

| Transakcja | Uruchomienia | Min [ms] | Max [ms] | Średnia [ms] |
|---|---:|---:|---:|---:|
| T1 | 5 | 18110.4 | 19921.1 | 18772.0 |
| T2 | 5 | 1985.2 | 2111.8 | 2046.8 |
| T3 | 5 | 1514.2 | 1837.6 | 1645.1 |
| T4 | 5 | 3545.2 | 3822.7 | 3688.8 |
| T5 | 5 | 536.1 | 590.7 | 571.7 |
| T6 | 5 | 9602.4 | 9936.0 | 9759.6 |
| Całe obciążenie | 5 | 35750.8 | 37485.3 | 36484.1 |

## Koszt instrukcji (różne wartości w serii rozdzielone `/`)

| Instrukcja | bazowy |
|---|---:|
| T1 | 1049444 / 1586151 / 1594167 |
| T2 | 18056 / 18071 / 18076 |
| T3 | 125703 / 125858 / 125861 |
| T4.1 | 171307 / 174795 |
| T4.2 | 4340 / 4353 |
| T4.3 | 687 |
| T5 | 5799 / 5802 / 5803 |
| T6 | 8390 / 8393 / 8395 |

## Powtarzalność planów (liczba różnych `plan_hash` w serii)

| Instrukcja | bazowy |
|---|---:|
| T1 | 2 |
| T2 | 1 |
| T3 | 1 |
| T4.1 | 1 |
| T4.2 | 1 |
| T4.3 | 1 |
| T5 | 1 |
| T6 | 1 |
