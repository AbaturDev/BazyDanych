import os

import oracledb


class PlanCollector:
    def __init__(self, config, series, run_number):
        self.config = config
        self.run_number = run_number
        os.makedirs(config.plans_folder, exist_ok=True)
        # One file per series, plans of all runs are appended to it
        self.plans_file = os.path.join(config.plans_folder, series + ".txt")

    def collect(self, statement):
        connection = oracledb.connect(user="system",
                                      password=self.config.admin_password,
                                      dsn=self.config.dsn)
        try:
            cursor = connection.cursor()

            sql_id = self.find_sql_id(cursor, statement.sql)

            cursor.execute("""SELECT child_number, plan_hash_value
                              FROM   v$sql
                              WHERE  sql_id = :sql_id
                              ORDER  BY last_active_time DESC
                              FETCH  FIRST 1 ROW ONLY""", sql_id=sql_id)
            row = cursor.fetchone()
            if row is None:
                print(f"  {statement.name}: cursor {sql_id} not found in V$SQL")
                return None, None
            child_number = row[0]
            plan_hash = row[1]

            cursor.execute("""SELECT cost FROM v$sql_plan
                              WHERE  sql_id = :sql_id AND child_number = :child AND id = 0""",
                           sql_id=sql_id, child=child_number)
            cost_row = cursor.fetchone()
            cost = cost_row[0] if cost_row else None

            cursor.execute("""SELECT plan_table_output
                              FROM TABLE(DBMS_XPLAN.DISPLAY_CURSOR(:sql_id, :child, 'TYPICAL +OUTLINE'))""",
                           sql_id=sql_id, child=child_number)
            plan_lines = []
            for row in cursor.fetchall():
                plan_lines.append(row[0] or "")

            self.append_plan(statement.name, sql_id, child_number, plan_hash, cost, plan_lines)
            cursor.close()
            return plan_hash, cost
        finally:
            connection.close()

    def find_sql_id(self, cursor, sql_text):
        sql_id = cursor.var(str)
        cursor.execute("BEGIN :sql_id := DBMS_SQL_TRANSLATOR.SQL_ID(:sql_text); END;",
                       sql_id=sql_id, sql_text=sql_text)
        return sql_id.getvalue()

    def append_plan(self, statement_name, sql_id, child_number, plan_hash, cost, plan_lines):
        with open(self.plans_file, "a", encoding="utf-8") as file:
            file.write("#" * 70 + "\n")
            file.write(f"{statement_name} - run {self.run_number} - sql_id {sql_id}, "
                       f"child {child_number}, plan_hash {plan_hash}, cost {cost}\n")
            file.write("#" * 70 + "\n")
            for line in plan_lines:
                file.write(line + "\n")
            file.write("\n")
