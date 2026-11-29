# Raport pomiarów: 2026-11-29_14-51-43

Czasy są sumą czasu instrukcji w transakcji; `ROLLBACK` jest pominięty.

| Transakcja | Uruchomienia | Min [ms] | Max [ms] | Średnia [ms] |
|---|---:|---:|---:|---:|
| T1 | 3 | 286604.9 | 291990.5 | 290082.1 |
| T2 | 3 | 3358.6 | 3659.8 | 3522.1 |
| T3 | 3 | 2717.4 | 2862.7 | 2795.5 |
| T4 | 3 | 6318.1 | 6458.1 | 6405.6 |
| T5 | 3 | 2034.4 | 2136.3 | 2091.9 |
| T6 | 3 | 72046.8 | 73352.1 | 72721.9 |
| Całe obciążenie | 3 | 373639.3 | 379732.6 | 377619.1 |

## Powtarzalność planów

Liczba różnych plan_hash na instrukcję w tej serii:

| Transakcja | Instrukcja | Różne plany |
|---|---|---:|
| T1 | T1 | 1 |
| T2 | T2 | 1 |
| T3 | T3 | 1 |
| T4 | T4.1 | 2 |
| T4 | T4.2 | 1 |
| T4 | T4.3 | 1 |
| T5 | T5 | 2 |
| T6 | T6 | 2 |
