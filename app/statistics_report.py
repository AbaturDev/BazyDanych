"""Build per-transaction and whole-workload summaries for one CSV series."""
import argparse
import csv
import os
from collections import defaultdict


def build_report(csv_path, output_path, series=None):
    runs = defaultdict(lambda: defaultdict(float))
    plans = defaultdict(lambda: defaultdict(set))
    rows = []
    try:
        source = open(csv_path, newline="", encoding="utf-8")
    except FileNotFoundError as error:
        raise FileNotFoundError(
            f"Brak pliku pomiarów: {csv_path}. Najpierw uruchom pomiary w aplikacji "
            "(python3 -m app.main); CSV powstanie po zapisaniu pierwszej transakcji."
        ) from error
    with source as file:
        for row in csv.DictReader(file, delimiter=";"):
            rows.append(row)
    if series is None and rows:
        # Series IDs use sortable timestamp format YYYY-MM-DD_HH-MM-SS.
        series = max(row["seria"] for row in rows)
    for row in rows:
        if row["seria"] != series:
            continue
        key = (int(row["przebieg"]), row["transakcja"])
        runs[key[0]][key[1]] += float(row["czas_ms"])
        if row.get("plan_hash"):
            plans[key[1]][row["instrukcja"]].add(row["plan_hash"])
    if not runs:
        raise ValueError(f"No measurements found for series {series!r} in {csv_path}")

    values = defaultdict(list)
    for run_no, transactions in runs.items():
        for transaction, elapsed in transactions.items():
            values[transaction].append(elapsed)
        values["Całe obciążenie"].append(sum(transactions.values()))

    lines = [f"# Raport pomiarów: {series}", "", "Czasy są sumą czasu instrukcji w transakcji; `ROLLBACK` jest pominięty.", "",
             "| Transakcja | Uruchomienia | Min [ms] | Max [ms] | Średnia [ms] |",
             "|---|---:|---:|---:|---:|"]
    for name in sorted(values, key=lambda x: (x == "Całe obciążenie", x)):
        samples = values[name]
        lines.append(f"| {name} | {len(samples)} | {min(samples):.1f} | {max(samples):.1f} | {sum(samples)/len(samples):.1f} |")
    lines += ["", "## Powtarzalność planów", "", "Liczba różnych plan_hash na instrukcję w tej serii:", ""]
    lines.append("| Transakcja | Instrukcja | Różne plany |")
    lines.append("|---|---|---:|")
    for transaction in sorted(plans):
        for statement, hashes in sorted(plans[transaction].items()):
            lines.append(f"| {transaction} | {statement} | {len(hashes)} |")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")
    return output_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("seria", nargs="?", help="series identifier from pomiary.csv (default: latest)")
    parser.add_argument("--csv", default="app/wyniki/pomiary.csv")
    parser.add_argument("--output", default="app/wyniki/raport.md")
    args = parser.parse_args()
    print(f"Report saved to {build_report(args.csv, args.output, args.seria)}")
