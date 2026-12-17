import argparse
import csv
import os
from collections import defaultdict

WORKLOAD = "Całe obciążenie"


def read_rows(csv_path):
    try:
        with open(csv_path, newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file, delimiter=";"))
    except FileNotFoundError as error:
        raise FileNotFoundError(
            f"Brak pliku pomiarów: {csv_path}. Najpierw uruchom pomiary w aplikacji "
            "(python3 -m app.main); CSV powstanie po zapisaniu pierwszej transakcji."
        ) from error


def choose_series(rows, wanted):
    """Return {index set: series id}."""
    set_of_series = {row["seria"]: row["zestaw"] for row in rows}
    if wanted:
        chosen = {}
        for series in wanted:
            if series not in set_of_series:
                raise ValueError(f"No measurements for series {series!r}")
            chosen[set_of_series[series]] = series
        return chosen
    latest = {}
    for series, index_set in set_of_series.items():
        # Series ids are sortable timestamps YYYY-MM-DD_HH-MM-SS
        if series > latest.get(index_set, ""):
            latest[index_set] = series
    return latest


def order_sets(index_sets):
    first = [name for name in ("bez", "bazowy", "bez+stat", "bazowy+stat") if name in index_sets]
    return first + sorted(name for name in index_sets if name not in first)


def summarize(rows, series):
    """Times per transaction (sum of statements per run), plan hashes and costs per statement."""
    runs = defaultdict(lambda: defaultdict(float))
    plans = defaultdict(set)
    costs = defaultdict(set)
    for row in rows:
        if row["seria"] != series:
            continue
        runs[int(row["przebieg"])][row["transakcja"]] += float(row["czas_ms"])
        key = (row["transakcja"], row["instrukcja"])
        if row["plan_hash"]:
            plans[key].add(row["plan_hash"])
        statement_costs = costs[key]  # creates the entry also when the cost is unknown
        if row["koszt"]:
            statement_costs.add(int(row["koszt"]))
    times = defaultdict(list)
    for transactions in runs.values():
        for transaction, elapsed in transactions.items():
            times[transaction].append(elapsed)
        times[WORKLOAD].append(sum(transactions.values()))
    return times, plans, costs


def transaction_order(names):
    return sorted(names, key=lambda name: (name == WORKLOAD, name))


def format_costs(values):
    return " / ".join(str(value) for value in sorted(values)) if values else "–"


def build_report(csv_path, output_path, wanted_series=None):
    rows = read_rows(csv_path)
    chosen = choose_series(rows, wanted_series)
    if not chosen:
        raise ValueError(f"No measurements in {csv_path}")
    index_sets = order_sets(chosen)
    summaries = {name: summarize(rows, chosen[name]) for name in index_sets}

    lines = ["# Raport pomiarów", "",
             "Czas transakcji to suma czasów jej instrukcji w przebiegu; `ROLLBACK` jest pominięty.",
             "Koszt to `Cost` całej instrukcji (wiersz 0 planu) tego samego kursora co `plan_hash`.", "",
             "| Zestaw | Seria |", "|---|---|"]
    for name in index_sets:
        lines.append(f"| {name} | {chosen[name]} |")

    for name in index_sets:
        times = summaries[name][0]
        lines += ["", f"## Czasy: zestaw `{name}`", "",
                  "| Transakcja | Uruchomienia | Min [ms] | Max [ms] | Średnia [ms] |",
                  "|---|---:|---:|---:|---:|"]
        for transaction in transaction_order(times):
            samples = times[transaction]
            lines.append(f"| {transaction} | {len(samples)} | {min(samples):.1f} | {max(samples):.1f} | "
                         f"{sum(samples) / len(samples):.1f} |")

    if len(index_sets) > 1:
        base = index_sets[0]
        lines += ["", f"## Porównanie średnich czasów [ms] (w nawiasie: względem `{base}`)", "",
                  "| Transakcja | " + " | ".join(index_sets) + " |",
                  "|---|" + "---:|" * len(index_sets)]
        all_transactions = set()
        for name in index_sets:
            all_transactions |= set(summaries[name][0])
        for transaction in transaction_order(all_transactions):
            base_samples = summaries[base][0].get(transaction)
            base_mean = sum(base_samples) / len(base_samples) if base_samples else None
            cells = []
            for name in index_sets:
                samples = summaries[name][0].get(transaction)
                if not samples:
                    cells.append("–")
                    continue
                mean = sum(samples) / len(samples)
                if name == base or base_mean is None:
                    cells.append(f"{mean:.1f}")
                else:
                    cells.append(f"{mean:.1f} ({100 * mean / base_mean:.0f}%)")
            lines.append(f"| {transaction} | " + " | ".join(cells) + " |")

    statements = set()
    for name in index_sets:
        statements |= set(summaries[name][1]) | set(summaries[name][2])
    statements = sorted(statements)

    lines += ["", "## Koszt instrukcji (różne wartości w serii rozdzielone `/`)", "",
              "| Instrukcja | " + " | ".join(index_sets) + " |",
              "|---|" + "---:|" * len(index_sets)]
    for key in statements:
        cells = [format_costs(summaries[name][2].get(key, set())) for name in index_sets]
        lines.append(f"| {key[1]} | " + " | ".join(cells) + " |")

    lines += ["", "## Powtarzalność planów (liczba różnych `plan_hash` w serii)", "",
              "| Instrukcja | " + " | ".join(index_sets) + " |",
              "|---|" + "---:|" * len(index_sets)]
    for key in statements:
        cells = [str(len(summaries[name][1].get(key, set()))) for name in index_sets]
        lines.append(f"| {key[1]} | " + " | ".join(cells) + " |")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")
    return output_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("serie", nargs="*",
                        help="series ids from pomiary.csv (default: latest series of every index set)")
    parser.add_argument("--csv", default="app/wyniki/pomiary.csv")
    parser.add_argument("--output", default="app/wyniki/raport.md")
    args = parser.parse_args()
    print(f"Report saved to {build_report(args.csv, args.output, args.serie)}")
