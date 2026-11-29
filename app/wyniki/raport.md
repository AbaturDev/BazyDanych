# Raport pomiarów: 2026-11-29_17-47-57

Czasy są sumą czasu instrukcji w transakcji; `ROLLBACK` jest pominięty.

| Transakcja | Uruchomienia | Min [ms] | Max [ms] | Średnia [ms] |
|---|---:|---:|---:|---:|
| T1 | 5 | 139198.3 | 144419.2 | 142345.3 |
| T2 | 5 | 1832.4 | 2390.9 | 2081.9 |
| T3 | 5 | 1535.2 | 1709.5 | 1601.2 |
| T4 | 5 | 2888.1 | 3565.6 | 3076.6 |
| T5 | 5 | 899.5 | 1101.3 | 977.0 |
| T6 | 5 | 39231.1 | 40211.7 | 39671.6 |
| Całe obciążenie | 5 | 185706.5 | 192551.9 | 189753.8 |

## Powtarzalność planów

Liczba różnych plan_hash na instrukcję w tej serii:

| Transakcja | Instrukcja | Różne plany |
|---|---|---:|
| T1 | T1 | 1 |
| T2 | T2 | 1 |
| T3 | T3 | 1 |
| T4 | T4.1 | 1 |
| T4 | T4.2 | 1 |
| T4 | T4.3 | 1 |
| T5 | T5 | 2 |
| T6 | T6 | 1 |
