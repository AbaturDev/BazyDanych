# Faza 6: aplikacja testowa

Konsolowa aplikacja w Pythonie. Mierzy czasy wykonania transakcji T1–T6 z plików `db/scripts/workload/tN.sql`.
Budujemy ją małymi krokami. Po każdym kroku aplikacja się uruchamia, a krok trafia do osobnego commita.

## Podział pracy

**Osoba A: aplikacja.** Łączenie z bazą, wykonywanie transakcji, pomiar czasu, menu w konsoli, zapis CSV, odtwarzanie bazy od zera i opróżnianie buforów przed każdym przebiegiem.

**Osoba B: kontrola, plany i statystyki.** Kontrola stanu bazy ze wzorcem, blokada statystyk optymalizatora, plany wykonania, statystyki czasów do raportu.

**Razem:** seria pomiarów, sprawdzenie powtarzalności, wnioski.

## Kroki

### Osoba A

- [x] **Krok 1. Wykonanie transakcji z pomiarem czasu.**
  Połączenie z bazą (dane z `.env`), wczytanie `t1.sql`…`t6.sql`, wykonanie każdej instrukcji, wypisanie czasu w ms.
  Pliki: `config.py`, `transaction_loader.py`, `transaction_runner.py`, `main.py`.
- [x] **Krok 2. Menu w konsoli.**
  Wybór: jedna transakcja albo wszystkie; liczba powtórzeń. Przed każdym przebiegiem wywołanie `prepare()` (na razie puste) i nowe połączenie. Czas ROLLBACK jest wypisywany, ale nie wlicza się do czasu transakcji.
  Pliki: `main.py`, `menu.py`, `benchmark.py`, `database_preparation.py` (pusty szkielet dla B).
- [x] **Krok 3. Zapis wyników do CSV.**
  Każda instrukcja w każdym przebiegu to jeden wiersz w `app/wyniki/pomiary.csv` (format niżej). Plik jest tylko dopisywany, więc zostaje historia wszystkich serii. Zapis następuje od razu po każdej transakcji.
  Pliki: `results_writer.py` (nowy), `transaction_runner.py` (zwraca listę wyników zamiast samej sumy), `benchmark.py`, `config.py`.
- [x] **Krok 4. Nowa baza i puste bufory przed każdym przebiegiem.**
  `prepare()` przed każdym przebiegiem:
  1. `docker compose down -v` i `docker compose up -d`: baza tworzona od zera skryptami z `db/init/` i `db/startup/` (schemat, dane, stała data). Aplikacja czeka na `DATABASE IS READY TO USE!` w logu (ok. 35 s).
  2. `ALTER SYSTEM CHECKPOINT`, `FLUSH BUFFER_CACHE`, `FLUSH SHARED_POOL` jako SYSTEM.
  3. Czyszczenie pamięci podręcznej plików maszyny wirtualnej Dockera (`drop_caches`), bo dane wczytane przed chwilą tam zostają.

  Każdy przebieg jest więc „pierwszym” przebiegiem na świeżej bazie.
  Pliki: `container_control.py`, `buffer_flusher.py`, `database_preparation.py`, `config.py`.

### Osoba B

- [x] **Krok 5. Kontrola stanu bazy przed przebiegiem.**
  Odtwarzanie bazy robi już krok 4. B sprawdza, czy po odtworzeniu stan jest taki sam jak wzorcowy: liczba wierszy, `MAX(ID)` i suma kontrolna każdej tabeli, `SYSDATE` = 2026-11-21, brak statystyk optymalizatora i dyrektyw planu. Wzorzec zapisany raz do pliku (np. `app/wyniki/stan_wzorcowy.json`). Jeśli stan się nie zgadza, `raise Exception(...)` i pomiar się nie wykona.
  Miejsce w kodzie: TODO w `database_preparation.py` (między odtworzeniem bazy a flush).
  Plik: `state_checker.py`.
- [x] **Krok 6. Blokada statystyk.**
  Nowa baza nie ma statystyk ani dyrektyw planu, więc plany są takie same w każdym przebiegu. Ryzyko: nocne zadanie Oracle (dni robocze od 22:00) może zebrać statystyki w trakcie długiej serii. Zabezpieczenie: `DBMS_STATS.LOCK_SCHEMA_STATS('APTEKA')` po odtworzeniu bazy albo nie mierzyć wieczorem. Kontrola z kroku 5 i tak wykryje zmianę.
- [x] **Krok 7. Plany wykonania.**
  Tak jak w `zbierz_plany.sql`: zapytanie, pomiar czasu, od razu plan tego samego kursora, dopiero potem następne zapytanie. Kursor jest szukany po `SQL_ID` liczonym przez Oracle z pełnego tekstu zapytania (`DBMS_SQL_TRANSLATOR.SQL_ID`), a nie po fragmencie tekstu. Pobieranie planu nie wlicza się do czasu.
  Wynik: `plan_hash` w `pomiary.csv` i pełne plany (`DBMS_XPLAN.DISPLAY_CURSOR`, `TYPICAL +OUTLINE`) w `app/wyniki/plany/<seria>.txt`.
  Opcja 3 w menu: odtworzenie bazy (`prepare()`) i `db/scripts/plany/zbierz_plany.sql` z rzeczywistymi liczbami wierszy (A-Rows). Ten skrypt włącza `STATISTICS_LEVEL = ALL`, który spowalnia zapytania, dlatego jest osobną opcją i jego czasy nie są pomiarami.
  Pliki: `plan_collector.py`, `detailed_plans.py`.
- [x] **Krok 8. Statystyki i tabela do raportu.**
  Wczytanie `app/wyniki/pomiary.csv` dla wybranej serii. Dla każdej transakcji i całego obciążenia: liczba uruchomień, min, max, średnia. Wynik w `app/wyniki/raport.md`.
  Plik: `statistics_report.py`.

#### Konfiguracja kontroli stanu (jednorazowo)

Po utworzeniu świeżej bazy i jej pełnej inicjalizacji zapisz stan referencyjny:

```bash
docker compose down -v
docker compose up -d
# poczekaj w logach na DATABASE IS READY TO USE!
.venv/bin/python -m app.state_checker --record
```

Plik `app/wyniki/stan_wzorcowy.json` należy zachować wraz z projektem. Pomiar
przerwie się, jeśli snapshot tabel, data, statystyki lub dyrektywy różnią się od
wzorca. Kontrola wymaga braku statystyk optymalizatora; liczbę dyrektyw
porównuje ze wzorcem. Liczone są tylko dyrektywy na tabelach APTEKA, bo Oracle
tworzy przy starcie zmienną liczbę dyrektyw na własnych obiektach (4 albo 5 na
identycznej bazie), przez co kontrola losowo przerywała pomiar. Każde przygotowanie odtwarza bazę, sprawdza stan, blokuje
statystyki schematu APTEKA, a następnie czyści bufory. W menu opcja 3 zapisuje plany.
Raport dla najnowszej serii można wygenerować poleceniem:

```bash
.venv/bin/python -m app.statistics_report
```

Można też podać identyfikator serii jako argument, aby wygenerować raport dla
konkretnego uruchomienia.

Raport powstaje w `app/wyniki/raport.md`. Samo dodanie kodu nie tworzy jeszcze
plików wzorcowych ani raportu z pomiarów; raport należy wygenerować po zebraniu
serii na docelowym komputerze.

### Razem

- [ ] **Krok 9. Pomiary i wnioski.**
  Porównanie, czy czasy i plany się powtarzają. Wnioski w raporcie.

### Format `app/wyniki/pomiary.csv`

Separator `;`. Jeden wiersz to jedna instrukcja w jednym przebiegu (T4 ma 3 wiersze: T4.1, T4.2, T4.3). ROLLBACK nie jest zapisywany.

| Kolumna | Przykład | Znaczenie | Kto wypełnia |
|---|---|---|---|
| `seria` | `2026-11-28_17-26-04` | jeden wybór w menu, identyfikator to czas startu | A |
| `przebieg` | `2` | numer powtórzenia w serii | A |
| `transakcja` | `T4` | | A |
| `instrukcja` | `T4.2` | | A |
| `czas_ms` | `1617.0` | wykonanie + pobranie wszystkich wierszy | A |
| `wiersze` | `26` | zwrócone (SELECT) lub zmienione (INSERT/UPDATE/DELETE) | A |
| `plan_hash` | `3895532130` | identyfikator planu z `V$SQL` | B |

Przykład:

```
seria;przebieg;transakcja;instrukcja;czas_ms;wiersze;plan_hash
2026-11-28_17-26-04;1;T4;T4.1;1695.1;14;
2026-11-28_17-26-04;1;T4;T4.2;1567.9;26;
2026-11-28_17-26-04;1;T4;T4.3;35.7;14;
```

Czas transakcji w przebiegu = suma `czas_ms` jej instrukcji. Czas całego obciążenia = suma T1–T6 w przebiegu.

## Uruchomienie

Wszystkie polecenia wykonujemy w katalogu głównym projektu (`BD`), bo tam jest `docker-compose.yml` i `.env`.

Jednorazowo, na nowym komputerze:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt  # sterownik oracledb
cp .env.example .env                       # uzupełnić hasła
docker compose up -d                       # pierwsze utworzenie bazy
```

Uruchomienie:

```bash
.venv/bin/python -m app.main
```

- Docker Desktop musi być włączony. Kontenera nie trzeba uruchamiać ręcznie, bo aplikacja przed każdym przebiegiem sama robi `docker compose down -v` i `up -d`.
- **`down -v` usuwa bazę razem z danymi.** Dane wracają z CSV, ale ręczne zmiany w bazie przepadną.
- Za pierwszym razem Docker pobierze mały obraz `alpine` (do czyszczenia pamięci plików), więc potrzebny jest internet.
- `python app/main.py` nie zadziała (błąd `No module named 'app'`). Trzeba użyć `-m app.main`.

## Rzeczy, które już wiemy (z prób)

- **T1 trwa ok. 2 min, T6 ok. 30 s, reszta po 1–3 s.** Pełna próbka to ok. 3 min, a z odtworzeniem bazy ok. 4 min. Seria 5 przebiegów to ok. 20 min.
- **Odtworzenie bazy (`down -v` + `up -d`) trwa ok. 35 s** i daje identyczne dane (to samo CSV). Uwaga: usuwa wszystko, co było w bazie.
- **Przy wczytywaniu `tN.sql` nie wolno wycinać linii zaczynających się od `SET`.** `SET TIMING ON` to polecenie SQL*Plus i trzeba je pominąć, ale w `t5.sql` linia `SET l.CenaDetaliczna = ...` jest częścią UPDATE. Pomijamy tylko polecenia SQL*Plus: `SET TIMING`, `SET LINESIZE`, `SET PAGESIZE`.
- **Instrukcje w plikach kończą się `;`, ale do Oracle wysyłamy je bez średnika.**
- **T4–T6 kończą się `ROLLBACK`.** Dane się nie zmieniają, ale sekwencje ID tak, dlatego bazę odtwarzamy od zera (krok 4).
- **Czas transakcji nie obejmuje końcowego `ROLLBACK`** (2–15 ms). Prawdziwa aplikacja kończyłaby transakcję przez COMMIT, a ROLLBACK służy tylko do przywrócenia danych po teście. Aplikacja wypisuje go z dopiskiem `(not counted)`.
- **Bez opróżniania buforów kolejne przebiegi się różnią.** Przykład z testu T5: przebieg 1 trwał 1317 ms, przebieg 2 985 ms, bo dane były już w pamięci Oracle.
- **Sam flush nie wystarczał.** T5 trzy razy z flush, bez odtwarzania bazy: 1668, 1178, 1242 ms. Pierwszy przebieg był wolniejszy od kolejnych. Prowadzący uznaje za rzeczywisty tylko pierwszy pomiar, dlatego każdy przebieg zaczyna się od nowej bazy (krok 4).
- **Z odtwarzaniem bazy przed każdym przebiegiem czasy są równe.** T5 dwa razy: 1534 i 1485 ms (różnica 3%), za każdym razem 797 wierszy.
- **Do flush i `V$SQL` potrzebny jest SYSTEM** (`ORACLE_PASSWORD` z `.env`). Transakcje wykonuje użytkownik APTEKA.
- **Nowa baza nie ma statystyk optymalizatora**, a nocne zadanie Oracle może je zebrać i zmienić plany. Aplikacja blokuje statystyki po kontroli stanu.
- **Baza ma stałą datę: `SYSDATE` = 2026-11-21 00:00:00** (parametr `FIXED_DATE`, skrypt `db/init/03_fixed_date.sql`). T1 i T3–T6 liczą okna dat od `SYSDATE`. Bez stałej daty każdego dnia zmieniały się wyniki i czasy, np. T5 zmieniał 750 wierszy 27.11 i 749 wierszy 28.11. Ze stałą datą T5 zawsze zmienia 797 wierszy. 21.11 to dzień zebrania planów z fazy 5.
  - Nowa baza (`docker compose down -v` i `up -d`): skrypt wykona się sam.
  - Aplikacja odtwarza bazę przed każdym przebiegiem, więc data jest zawsze ustawiona.
  - Istniejąca baza poza aplikacją: raz uruchomić `docker exec -i apteka-db sqlplus -L -s / as sysdba < db/init/03_fixed_date.sql`. Ustawienie przetrwa restart kontenera.
  - Sprawdzenie: `SELECT SYSDATE FROM dual` musi zwrócić 21.11.2026.

## Faza 8: zestawy indeksów

Przed każdym pomiarem (opcje 1–3) aplikacja pyta o zestaw indeksów: `bez` albo plik z `db/scripts/indeksy/` (`bazowy`, `e1_pokrywajacy`, `e2_a_btree_lekid`, `e2_b_bitmapa_lekid`, `e3_bitmapa_zlaczeniowa`). Plik zawiera tylko instrukcje `CREATE [BITMAP] INDEX` zakończone średnikiem.

W `prepare()` indeksy powstają po kontroli stanu, a przed blokadą statystyk i opróżnieniem buforów, więc czas ich tworzenia nie wlicza się do pomiaru. Potem aplikacja porównuje `USER_INDEXES` (bez indeksów kluczy głównych i `UNIQUE`) z indeksami z pliku. Przy niezgodności przerywa pomiar.

`pomiary.csv` ma kolumny `zestaw` i `koszt` (`Cost` z wiersza 0 planu tego samego kursora co `plan_hash`). Serie sprzed fazy 8 mają `zestaw = bez` i pusty koszt. `app.statistics_report` bierze domyślnie najnowszą serię każdego zestawu i dodaje tabele porównawcze czasów, kosztów i liczby planów. Można też podać serie jawnie:

```bash
.venv/bin/python -m app.statistics_report 2026-11-29_17-47-57 <seria_bazowa>
```

Opcja 3 zapisuje szczegółowe plany do `db/scripts/plany/wyniki/plany_<zestaw>.txt`.

### Próbkowanie dynamiczne: poziom 7

Po utworzeniu indeksów `prepare()` ustawia `ALTER SYSTEM SET optimizer_dynamic_sampling = 7` (wartość w `Config.optimizer_dynamic_sampling`) i sprawdza ją w `v$parameter`. Przy innej wartości przerywa pomiar. Ustawienie dotyczy wszystkich zestawów, także `bez`, więc różnice czasów wynikają tylko z indeksów.

Powód: tabele nie mają statystyk, a domyślny poziom 2 próbkuje tylko 64 bloki. W T4.2 próbka nie trafia w 21 zamówień wstawionych przez T4.1 (szacunek 1 zamiast 21). Przy indeksie na `PozycjaZamowienia(LekID…)` optymalizator wybiera wtedy wpychanie predykatu do widoku `ostatnia_dostawa` i T4.2 trwa ponad 10 minut zamiast ok. 2 s. Poziom 7 (512 bloków) czyta całą tabelę `Zamowienie` i daje poprawny szacunek. Poziomy od 7 do 10 dają ten sam plan, a poziom 11 psuje plan T2.

### Eksperyment E4: statystyki optymalizatora

E4 nie ma pliku zestawu: to flaga uruchamiana z zestawami `bez` i `bazowy`.

```bash
.venv/bin/python -m app.main --statystyki
```

Z flagą `--statystyki` `prepare()` po utworzeniu indeksów zbiera statystyki schematu (`DBMS_STATS.GATHER_SCHEMA_STATS('APTEKA')` z domyślnymi parametrami) i dopiero potem je blokuje. Porównujemy to z pomiarami bez statystyk, w których optymalizator korzysta z próbkowania dynamicznego. W CSV zestaw zapisuje się jako `<zestaw>+stat`, np. `bazowy+stat`. Bez flagi aplikacja działa jak wcześniej: tabele nie mają statystyk.
