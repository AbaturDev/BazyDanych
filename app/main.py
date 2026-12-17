import argparse

from app.benchmark import Benchmark
from app.config import Config
from app.database_preparation import DatabasePreparation
from app.menu import Menu
from app.results_writer import ResultsWriter
from app.transaction_loader import TRANSACTIONS, TransactionLoader
from app.detailed_plans import DetailedPlans
from app.index_sets import IndexSets


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--statystyki", action="store_true",
                        help="gather optimizer statistics before every run (experiment E3)")
    args = parser.parse_args()

    config = Config()
    loader = TransactionLoader(config.workload_folder)
    preparation = DatabasePreparation(config, gather_statistics=args.statystyki)
    if args.statystyki:
        print("Optimizer statistics will be gathered before every run (index set saved as <set>+stat)")
    results_writer = ResultsWriter(config.results_file)
    benchmark = Benchmark(config, loader, preparation, results_writer)
    menu = Menu()

    while True:
        menu.show()
        option = menu.ask_option()

        if option == "0":
            break

        index_set = menu.ask_index_set(IndexSets(config).names())

        if option == "1":
            transaction = menu.ask_transaction()
            repetitions = menu.ask_repetitions()
            benchmark.run([transaction], repetitions, index_set)

        if option == "2":
            repetitions = menu.ask_repetitions()
            benchmark.run(list(TRANSACTIONS), repetitions, index_set)

        if option == "3":
            preparation.prepare(index_set)
            DetailedPlans(config).collect(preparation.label(index_set))


try:
    main()
except KeyboardInterrupt:
    # Ctrl+C: uncommitted changes are rolled back when the connection closes
    print("\nInterrupted.")
