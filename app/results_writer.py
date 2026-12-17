import csv
import os

COLUMNS = ["seria", "przebieg", "zestaw", "transakcja", "instrukcja", "czas_ms", "wiersze",
           "plan_hash", "koszt"]


class ResultsWriter:
    def __init__(self, path):
        self.path = path

        folder = os.path.dirname(path)
        os.makedirs(folder, exist_ok=True)

        if not os.path.exists(path):
            with open(path, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file, delimiter=";")
                writer.writerow(COLUMNS)
        else:
            with open(path, newline="", encoding="utf-8") as file:
                header = next(csv.reader(file, delimiter=";"))
            if header != COLUMNS:
                raise RuntimeError(f"{path} has columns {header}, expected {COLUMNS}")

    def write(self, series, run_number, index_set, results):
        with open(self.path, "a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file, delimiter=";")
            for result in results:
                writer.writerow([
                    series,
                    run_number,
                    index_set,
                    result.statement.transaction,
                    result.statement.name,
                    round(result.elapsed_ms, 1),
                    result.rows,
                    result.plan_hash if result.plan_hash is not None else "",
                    result.cost if result.cost is not None else "",
                ])
