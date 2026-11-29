"""Read plan hashes from the cursor Oracle just executed."""
import subprocess

import oracledb


class PlanCollector:
    def __init__(self, config):
        self.config = config

    def plan_hash(self, sql):
        # Match a stable leading token sequence inside SQL_FULLTEXT. SQL text in
        # V$SQL can preserve line breaks differently from the source file.
        prefix = " ".join(sql.split()[:3])
        connection = oracledb.connect(user="system", password=self.config.admin_password,
                                      dsn=self.config.dsn)
        try:
            cursor = connection.cursor()
            cursor.execute("""SELECT plan_hash_value FROM v$sql
                             WHERE parsing_schema_name='APTEKA'
                             AND DBMS_LOB.INSTR(sql_fulltext, :p) > 0
                             ORDER BY last_active_time DESC FETCH FIRST 1 ROW ONLY""",
                           p=prefix)
            row = cursor.fetchone()
            return row[0] if row else None
        finally:
            connection.close()

    def collect_workload_plans(self):
        command = ["docker", "exec", self.config.container_name, "bash", "-lc",
                   'sqlplus -L -s "system/$ORACLE_PASSWORD@localhost/FREEPDB1" @/scripts/plany/zbierz_plany.sql']
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(f"Plan collection failed:\n{result.stdout}\n{result.stderr}")
        print("Plans saved to db/scripts/plany/wyniki/plany.txt")
