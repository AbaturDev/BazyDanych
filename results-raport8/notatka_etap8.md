# Etap 8 – notatka z badań indeksów

Materiał roboczy do sprawozdania (18.12.2026). Notatka zbiera przebieg prac, decyzje, odkrycia i wyniki etapu 8. Nie jest sprawozdaniem: ma wystarczyć do napisania `reports/etap8.tex` bez czytania kodu ani logów. Wszystkie liczby pochodzą z serii pomiarowych w tym folderze (`results-raport8/`), chyba że opisano je jako test wstępny.

## 1. Wymagania etapu (z `docs/project.pdf`)

- implementacja indeksów;
- czasy bez i z indeksami dla każdej transakcji i całego obciążenia: liczba uruchomień, min, max, średnia;
- porównanie planów przed i po dla wybranych zapytań;
- wnioski z porównania typów indeksów (etap 7 premiuje B-drzewa, bitmapy, indeksy funkcyjne i porównania typów „dla tych samych zastosowań”);
- powtarzalność czasów. Etap 6 pozwala też stroić konfigurację bazy.

## 2. Przyjęte zasady

- **Nie zmieniamy SQL transakcji**: bez hintów, SQL patchy i baseline'ów planów. Poprawiamy wyłącznie indeksami, statystykami albo konfiguracją.
- Jeden **zestaw bazowy** dobrany jak w prawdziwym systemie: realnie przyspiesza, niczego nie psuje. Dopuszczalna mała, uzasadniona strata (rzędu sekundy na T4), niedopuszczalna duża regresja.
- Do tego kilka **eksperymentów** pokazujących mechanizmy, także takich, które potwierdzają, że coś nie ma sensu.
- Każdy zestaw: **5 przebiegów całego obciążenia T1–T6**.
- Analizujemy też `Cost` z planu, nie tylko czas.

## 3. Warunki pomiaru

Aplikacja (`python -m app.main`, opcja 2 „run whole workload”) przed **każdym** przebiegiem:

1. odtwarza kontener bazy (Oracle 23 Free, PDB `FREEPDB1`) i sprawdza stan danych ze wzorcem;
2. zakłada wybrany zestaw indeksów i sprawdza, że w bazie jest dokładnie oczekiwana liczba dodatkowych indeksów;
3. ustawia `optimizer_dynamic_sampling = 7` (`ALTER SYSTEM`, kontrola w `v$parameter`);
4. opcjonalnie (flaga `--statystyki`) zbiera `DBMS_STATS.GATHER_SCHEMA_STATS('APTEKA')`;
5. blokuje statystyki (`LOCK_SCHEMA_STATS`), czyści bufory i shared pool, czyści cache plików systemu.

Domyślnie baza działa **bez statystyk**, a optymalizator opiera się na próbkowaniu dynamicznym. Zestaw i `Cost` trafiają do CSV (kolumny `zestaw`, `koszt`), a plan każdej instrukcji z każdego przebiegu zapisuje się do `plany.txt`.

## 4. Kluczowe odkrycie: próbkowanie dynamiczne i T4.2

**Objaw.** Przy domyślnym poziomie próbkowania (2) **każdy** zestaw z indeksem zaczynającym się od `PozycjaZamowienia(LekID)` psuł T4.2: zamiast ok. 1,7 s ponad 10 minut.

**Przyczyna.**

- T4.1 w tej samej transakcji wstawia 21 nowych zamówień, a T4.2 je odczytuje.
- Poziom 2 próbkuje 64 bloki tabeli bez statystyk. `Zamowienie` ma 256 bloków, więc próbka zwykle omija nowe wiersze i optymalizator szacuje **1 wiersz zamiast 21**.
- Przy szacunku 1 wybiera wepchnięcie predykatu złączenia (`VIEW PUSHED PREDICATE`) do widoku `ostatnia_dostawa`. Agregacja `wiarygodni_dostawcy` wykonuje się wtedy ok. 8 337 razy.

**Rozwiązanie.** Poziom 7 próbkuje 512 bloków, czyli całą tabelę `Zamowienie`. Szacunek wynosi 21 (zgodny z rzeczywistością), plan używa złączeń haszowych, T4.2 trwa ok. 1,8 s. Sprawdzone poziomy:

- 7–10 dają ten sam dobry plan;
- 11 (automatyczny) naprawia T4.2, ale psuje T2 (11,9 s zamiast 2 s);
- samo zebranie statystyk przy poziomie 2 **nie** naprawia T4.2 (nadal ponad 60 s).

**Decyzja.** `optimizer_dynamic_sampling = 7` dla wszystkich zestawów, także `bez`, żeby porównanie było uczciwe. To strojenie konfiguracji z etapu 6, nie zmiana SQL. Mechanizm warto opisać w sprawozdaniu: pokazuje, że indeks może zaszkodzić przez zły szacunek liczności, a nie przez sam indeks.

**Pułapka metodyczna.** Pierwszy test „statystyki nie pomagają” był nieważny: statystyki były zablokowane po wcześniejszym przygotowaniu bazy (`stattype_locked = ALL`), a `GATHER` po cichu pomija takie tabele. Po `UNLOCK` wynik się potwierdził. Wyniki próbkowania są też buforowane w shared pool, więc pokaz poziomów wymaga jego czyszczenia między próbami.

## 5. Zestaw bazowy

| Indeks | Typ | Cel i użycie |
|---|---|---|
| I1 `PozycjaZamowienia(LekID, DataDostarczenia, ID)` | B-drzewo złożone | T1: ostatnia dostawa leku bez sortowania (`FETCH FIRST 1` czyta jeden wpis); używany też w T4.1, T4.2, T6 |
| I2 `PozycjaSprzedazy(LekID, SprzedazID, Ilosc)` | B-drzewo pokrywające | T6, T4, T5: odczyt tylko z indeksu (26 MB) zamiast tabeli z milionem wierszy |
| I3 `PozycjaZamowienia(TO_NUMBER(SUBSTR(KodPozycji,3)))` | funkcyjny | T4.2: `MAX` numeru pozycji jako `INDEX FULL SCAN (MIN/MAX)`, jeden wpis |

Bez indeksów celowo zostają T2, T3 i T4.3. T2 i T3 agregują całą historię, więc pełny skan jest właściwy, a T4.3 trwa ok. 0,05 s. Plik: `db/scripts/indeksy/bazowy.sql`.

## 6. Eksperymenty

### E1 – indeks pokrywający zamiast I1

`PozycjaZamowienia(LekID, DataDostarczenia, ID, CenaZakupu, ZamowienieID)` + I2 + I3.

- **Mechanizm:** T1 bierze z wiersza `CenaZakupu` i `ZamowienieID`. Gdy są w indeksie, znika odczyt tabeli dla każdej z ok. 200 tys. sprzedaży: `TABLE ACCESS BY INDEX ROWID` zamienia się w samo `INDEX RANGE SCAN`.
- **Wynik:** T1 18,8 s → 11,6 s (**−38%**), całe obciążenie 36,5 s → 29,4 s. Koszt: indeks 8 MB zamiast 6 MB i jego utrzymanie przy INSERT. T4 bez istotnej zmiany.
- **Wniosek:** najlepszy wariant z badanych. Do rozważenia jako zestaw docelowy, jeśli T1 jest ważne.

### E2 – ten sam cel, różne typy indeksu na `PozycjaZamowienia(LekID)`

E2-A: B-drzewo `(LekID)` + I2 + I3. E2-B: bitmapa `(LekID)` + I2 + I3. Porównujemy z I1.

- **Mechanizm:**
  - I1 zwraca wpisy ułożone po dacie, więc `FETCH FIRST 1` kończy się po jednym wpisie.
  - B-drzewo `(LekID)` znajduje ok. 22 pozycje leku, ale musi je pobrać z tabeli i posortować.
  - Bitmapa nie przechowuje kolejności. Służy do łączenia warunków (AND/OR) na kolumnach o małej liczbie wartości, nie do wyszukiwania pojedynczych wierszy w pętli. Do tego tabela jest modyfikowana w T4.
- **Wynik T1:**

  | Indeks | Rozmiar | T1 |
  |---|---:|---:|
  | I1 złożony | 6 MB | 18,8 s |
  | B-drzewo `(LekID)` | 3 MB | 22,0 s |
  | bitmapa `(LekID)` | 0,8 MB | **142,0 s** (tyle co bez indeksu) |

- **Bitmapa w T1:** optymalizator jej nie używa. Dla każdego wiersza wybiera `TABLE ACCESS FULL POZYCJAZAMOWIENIA`, a plan jest identyczny jak w `bez`.
- **Wniosek:** kolejność kolumn i dopasowanie do `ORDER BY` / `FETCH FIRST` daje przewagę I1. Najmniejszy indeks okazał się bezużyteczny w tym zastosowaniu.

### E3 – bitmapowy indeks złączeniowy na statusie zamówienia

Bazowy + `CREATE BITMAP INDEX bjx_pz_status ON PozycjaZamowienia(Zamowienie.Status) FROM PozycjaZamowienia, Zamowienie WHERE PozycjaZamowienia.ZamowienieID = Zamowienie.ID`.

- **Mechanizm:** indeks na `PozycjaZamowienia` przechowuje wartość kolumny z innej tabeli, czyli zapisuje złączenie z góry. Status ma 5 wartości, co jest typowym zastosowaniem bitmapy.
- **Plan:** w pomiarach indeks jest używany w T4.1 i T4.2: `BITMAP OR` trzech statusów aktywnych zamówień, potem `BITMAP AND`. W testach wstępnych był też używany w T3, w seriach pomiarowych już nie.
- **Wynik:**
  - koszt T4.1 spada z ok. 172 tys. do 122 tys.;
  - czasy bez zmian: całość 36,3 s wobec 36,5 s, T4 3,74 s wobec 3,69 s;
  - indeks ma ok. 0,1 MB.
- **Wniosek:** niższy `Cost` to tylko szacunek, nie krótszy czas. Mała liczba wartości nie wystarcza: `ZREALIZOWANE` to 96% zamówień, a tabele są małe, więc indeks nie zmniejsza realnej pracy.

### E4 – statystyki optymalizatora (bez własnego pliku zestawu)

Zestawy `bez` i `bazowy` uruchomione z flagą `--statystyki` (w CSV: `bez+stat`, `bazowy+stat`). Przed pomiarem zbierane są zwykłe statystyki, poziom 7 bez zmian.

- **Pytanie:** czy pełne statystyki są lepsze od samego próbkowania dynamicznego.
- **Wynik:**
  - T4 wyraźnie szybsze: bazowy 3,69 s → 1,15 s (T4.1 1,87 → 0,52 s, T4.2 1,78 → 0,60 s). T5 też szybsze.
  - **T6 wolniejsze:** bazowy 9,8 → 17,6 s, `bez` 39,8 → 72,0 s.
  - Całość: bazowy 36,5 → 42,7 s, `bez` 189,8 → 216,5 s.
- **Dlaczego T6 zwalnia:** ze statystykami warunek `HAVING` dostaje selektywność domyślną (szacunek 18 wierszy zamiast ok. 400). Plan przechodzi z hash joinów na pętle zagnieżdżone po indeksach (`NESTED LOOPS SEMI`, `INDEX RANGE SCAN IX_PS_LEK_SPRZ_ILOSC`), a koszt rośnie z ok. 8 400 do 366 525.
- **Dodatkowo:** ze statystykami plan T1 jest stały (1 `plan_hash` w 5 przebiegach), bez nich są 2 (zob. rozdz. 9).
- **Wniosek:** statystyki nie są lepsze we wszystkim. Statystyki zebrane przed T4.1 nie wiedzą o nowych zamówieniach, a za to zmieniają plany innych zapytań. Wybór poziomu 7 bez statystyk jest uzasadniony całym obciążeniem.

## 7. Wyniki zbiorcze

Średnie z 5 przebiegów [s]; w nawiasie część czasu zestawu `bez`. Min/max dla każdej transakcji są w `porownanie.md` i w `raport.md` każdej serii.

| Zestaw | T1 | T2 | T3 | T4 | T5 | T6 | Całość |
|---|---:|---:|---:|---:|---:|---:|---:|
| bez | 142,3 | 1,99 | 1,56 | 3,05 | 1,04 | 39,8 | 189,8 |
| bazowy | 18,8 | 2,05 | 1,65 | 3,69 | 0,57 | 9,8 | 36,5 (19%) |
| E1 pokrywający | 11,6 | 1,99 | 1,54 | 3,76 | 0,54 | 9,9 | 29,4 (15%) |
| E2-A B-drzewo(LekID) | 22,0 | 2,10 | 1,54 | 3,58 | 0,55 | 9,8 | 39,6 (21%) |
| E2-B bitmapa(LekID) | 142,0 | 2,09 | 1,56 | 3,57 | 0,53 | 9,7 | 159,5 (84%) |
| E3 bitmapa złączeniowa | 18,5 | 1,99 | 1,60 | 3,74 | 0,57 | 9,9 | 36,3 (19%) |
| bez + statystyki | 139,2 | 1,89 | 1,75 | 1,42 | 0,23 | 72,0 | 216,5 (114%) |
| bazowy + statystyki | 19,8 | 1,96 | 1,80 | 1,15 | 0,42 | 17,6 | 42,7 (23%) |

**Strata na T4 w zestawie bazowym** (3,05 → 3,69 s) pochodzi głównie z T4.1 (1,36 → 1,87 s); T4.2 zmienia się mało (1,64 → 1,78 s). To dopuszczalna, mała cena wobec 5-krotnego przyspieszenia całości. Przyczyną jest zmiana planu i utrzymanie indeksów przy wstawianiu.

## 8. Plany przed i po (do wyboru do sprawozdania)

Pełne plany są w `<seria>/plany.txt`. Najczytelniejsze pary:

- **T1**, `01_bez` kontra `02_bazowy`: podzapytanie ostatniej dostawy (fragment niżej);
- **T1**, `03_e1_pokrywajacy`: samo `INDEX RANGE SCAN IX_PZ_LEK_POKR`, bez dostępu do tabeli;
- **T1**, `05_e2_b_bitmapa_lekid`: plan jak w `bez`, bitmapa pominięta;
- **T4.2**, `02_bazowy`: `INDEX FULL SCAN (MIN/MAX) IX_PZ_NR_KODU` (I3);
- **T6**, `02_bazowy` kontra `08_bazowy+stat`: hash joiny kontra pętle po indeksach (E4);
- **T4.1**, `06_e3_bitmapa_zlaczeniowa`: `BITMAP AND` / `BITMAP OR` na `BJX_PZ_STATUS`.

T1 bez indeksów: pełny skan `POZYCJAZAMOWIENIA` dla każdego wiersza (koszt podzapytania 311):

```
|  16 |          SORT ORDER BY STOPKEY           |                           |     1 |   140 |       |   311   (1)|
|  20 |              NESTED LOOPS                |                           |     1 |   118 |       |   309   (1)|
|* 21 |               TABLE ACCESS FULL          | POZYCJAZAMOWIENIA         |     1 |    61 |       |   308   (1)|
|* 22 |               TABLE ACCESS BY INDEX ROWID| ZAMOWIENIE                |     1 |    57 |       |     1   (0)|
```

T1 z zestawem bazowym: zakres I1 (koszt podzapytania 8):

```
|* 16 |          SORT ORDER BY STOPKEY                   |                           |     1 |   140 |       |     8  (1
|  20 |              NESTED LOOPS                        |                           |     1 |   118 |       |     6   (
|* 21 |               TABLE ACCESS BY INDEX ROWID BATCHED| POZYCJAZAMOWIENIA         |     1 |    61 |       |     5   (
|* 22 |                INDEX RANGE SCAN                  | IX_PZ_LEK_DATA            |     2 |       |       |     3   (
```

## 9. Powtarzalność

- Rozrzut czasów w serii zwykle mieści się w ±5% średniej.
- `plan_hash` każdej instrukcji jest stały we wszystkich 5 przebiegach każdego zestawu. Wyjątek to T1 bez statystyk: 2 różne plany w serii.
- Plany T1 różnią się tylko kolejnością złączeń w części głównej (najpierw `LEK` albo najpierw `SPRZEDAZ`), bo próbkowanie dynamiczne losuje inną próbkę i szacunki się zmieniają. Na czas wpływa to w małym stopniu (bazowy: 18,1–19,9 s). Ze statystykami plan T1 jest jeden.

## 10. Sprawdzone i odrzucone (testy wstępne, pojedynczy przebieg)

| Wariant | Wynik | Dlaczego odpada |
|---|---|---|
| `COMPRESS 1` na I1 i I2 | indeksy o 15% mniejsze, czasy bez zmian | przy tej wielkości danych oszczędność miejsca nie daje czasu |
| I1 malejący (`DESC`) | bez zmian | B-drzewo czyta się w obu kierunkach |
| indeksy na kluczach obcych | koszt T4.3 spada, czas nie | T4.3 trwa 0,05 s, reszta złącza dużymi porcjami (hash join) |
| `Sprzedaz(DataSprzedazy, ID)` | bez zmian | filtry po dacie wybierają dużą część tabeli |
| funkcyjny na `KodZamowienia` | bez zmian | `Zamowienie` ma tylko 256 bloków |
| indeks na `Zamowienie(Status)` | bez zmian | `ZREALIZOWANE` to 96% wierszy |

## 11. Zmiany w kodzie w tym etapie

- Menu: wybór zestawu indeksów przed pomiarem; pliki zestawów w `db/scripts/indeksy/` (tylko `CREATE [BITMAP] INDEX`).
- Kolumny `zestaw` i `koszt` w CSV; plan z `Cost` dla każdego przebiegu.
- Flaga `--statystyki` (domyślnie wyłączona) do eksperymentu E4.
- `optimizer_dynamic_sampling = 7` w `app/config.py`, ustawiane i sprawdzane w `database_preparation.py`.
- Opis w `app/README.md`.

## 12. Zawartość folderu `results-raport8/`

- `01_bez` … `08_bazowy+stat`: po jednym folderze na serię, a w każdym:
  - `terminal.log`: pełny zapis aplikacji;
  - `wynik.csv`: 5 przebiegów × 8 instrukcji;
  - `raport.md`: tabele min/max/średnia;
  - `plany.txt`: plany z każdego przebiegu.
- `wszystkie.csv`: wszystkie serie razem.
- `porownanie.md`: tabele czasów, porównanie średnich, koszty i powtarzalność planów.

## 13. Proponowany układ sprawozdania

1. Warunki pomiaru: krótko, z poziomem 7 i jego uzasadnieniem (T4.2).
2. Zestaw bazowy: tabela I1–I3 i uzasadnienie, czemu T2, T3, T4.3 zostają bez indeksów.
3. Wyniki `bez` kontra `bazowy`: tabele min/max/średnia; plany T1 i T4.2 przed i po.
4. Eksperymenty E1–E4: po akapicie z mechanizmem, wynikiem i wnioskiem.
5. Odrzucone warianty: jeden akapit albo tabela.
6. Wnioski ogólne:
   - indeks musi pasować do sposobu dostępu (kolejność, `FETCH FIRST`, pokrycie);
   - bitmapa nie nadaje się do dostępu punktowego w pętli;
   - `Cost` nie równa się czasowi;
   - jakość szacunków liczności (próbkowanie, statystyki) bywa ważniejsza niż sam indeks.
