"""Capture and verify the freshly initialized APTEKA schema."""
import argparse
import json
import os

import oracledb


class StateChecker:
    EXPECTED_DATE = "2026-11-21 00:00:00"

    def __init__(self, config):
        self.config = config
        self.path = config.reference_state_file

    def _snapshot(self):
        connection = oracledb.connect(user="system", password=self.config.admin_password,
                                      dsn=self.config.dsn)
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT table_name FROM dba_tables WHERE owner='APTEKA' ORDER BY table_name")
            table_names = [row[0] for row in cursor.fetchall()]
            tables = {}
            for table_name in table_names:
                cursor.execute("SELECT COUNT(*) FROM APTEKA.\"" + table_name + "\"")
                count = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM dba_tab_columns WHERE owner='APTEKA' AND table_name=:t AND column_name='ID'",
                               t=table_name)
                has_id = cursor.fetchone()[0] > 0
                if has_id:
                    cursor.execute("SELECT MAX(ID), SUM(ID), SUM(ORA_HASH(ID)) FROM APTEKA.\"" + table_name + "\"")
                    max_id, sum_id, checksum = cursor.fetchone()
                else:
                    max_id = sum_id = checksum = None
                tables[table_name] = {"rows": count, "max_id": max_id,
                                      "sum_id": sum_id, "id_checksum": checksum}
            cursor.execute("SELECT TO_CHAR(SYSDATE, 'YYYY-MM-DD HH24:MI:SS') FROM dual")
            database_date = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM dba_tab_statistics WHERE owner='APTEKA' AND (stale_stats='YES' OR num_rows IS NOT NULL)")
            stats = cursor.fetchone()[0]
            # DBA_SQL_PLAN_DIRECTIVES in Oracle 23ai has no OWNER column.
            # The connection is already scoped to FREEPDB1, so count directives
            # visible in this database as a whole.
            cursor.execute("SELECT COUNT(*) FROM dba_sql_plan_directives")
            directives = cursor.fetchone()[0]
            return {"database_date": database_date, "tables": tables,
                    "optimizer_statistics": stats, "plan_directives": directives}
        finally:
            connection.close()

    def record_reference(self):
        snapshot = self._snapshot()
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump(snapshot, file, ensure_ascii=False, indent=2)
            file.write("\n")
        print(f"Reference database state saved to {self.path}")

    def check(self):
        if not os.path.exists(self.path):
            raise RuntimeError(f"Missing state reference {self.path}. Run: python -m app.state_checker --record")
        with open(self.path, encoding="utf-8") as file:
            expected = json.load(file)
        actual = self._snapshot()
        if actual["database_date"] != self.EXPECTED_DATE:
            raise RuntimeError(f"Unexpected SYSDATE: {actual['database_date']}; expected {self.EXPECTED_DATE}")
        if actual["optimizer_statistics"]:
            raise RuntimeError("Optimizer statistics exist: " +
                               f"statistics={actual['optimizer_statistics']}")
        if actual != expected:
            raise RuntimeError("Database state differs from reference. Expected/actual: " +
                               json.dumps({"expected": expected, "actual": actual}, ensure_ascii=False))
        print("  database state matches reference")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", action="store_true", help="record the current freshly initialized database as reference")
    args = parser.parse_args()
    from app.config import Config
    checker = StateChecker(Config())
    checker.record_reference() if args.record else checker.check()
