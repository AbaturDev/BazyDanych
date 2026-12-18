import time


class StatementResult:
    def __init__(self, statement, elapsed_ms, rows, plan_hash=None, cost=None):
        self.statement = statement
        self.elapsed_ms = elapsed_ms
        self.rows = rows
        self.plan_hash = plan_hash
        self.cost = cost


class TransactionRunner:
    def __init__(self, connection, plan_collector=None):
        self.connection = connection
        self.plan_collector = plan_collector

    def run(self, statements):
        cursor = self.connection.cursor()
        results = []

        for statement in statements:
            start = time.perf_counter()

            cursor.execute(statement.sql)
            if statement.returns_rows():
                rows = len(cursor.fetchall())
            else:
                rows = cursor.rowcount

            elapsed_ms = (time.perf_counter() - start) * 1000

            if statement.is_rollback():
                print(f"  {statement.name:<12} {elapsed_ms:10.1f} ms   (not counted)")
                continue

            plan_hash = None
            cost = None
            if self.plan_collector is not None:
                plan_hash, cost = self.plan_collector.collect(statement)

            results.append(StatementResult(statement, elapsed_ms, rows, plan_hash, cost))
            print(f"  {statement.name:<12} {elapsed_ms:10.1f} ms   rows: {rows}   "
                  f"plan: {plan_hash}   cost: {cost}")

        cursor.close()
        return results
