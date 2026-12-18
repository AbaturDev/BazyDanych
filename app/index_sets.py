import os
import re
import time

import oracledb

NO_INDEXES = "bez"


class IndexSets:
    """Index sets from db/scripts/indeksy/<name>.sql; "bez" means no extra indexes."""

    def __init__(self, config):
        self.config = config
        self.folder = config.index_sets_folder

    def names(self):
        files = sorted(name[:-4] for name in os.listdir(self.folder) if name.endswith(".sql"))
        return [NO_INDEXES] + files

    def statements(self, name):
        if name == NO_INDEXES:
            return []
        with open(os.path.join(self.folder, name + ".sql"), encoding="utf-8") as file:
            lines = [line for line in file if not line.strip().startswith("--")]
        return [sql.strip() for sql in "".join(lines).split(";") if sql.strip()]

    def expected_indexes(self, name):
        names = set()
        for sql in self.statements(name):
            match = re.match(r"CREATE\s+(?:BITMAP\s+|UNIQUE\s+)?INDEX\s+(\w+)", sql, re.IGNORECASE)
            if match is None:
                raise ValueError(f"Not a CREATE INDEX statement in set {name}: {sql[:60]}")
            names.add(match.group(1).upper())
        return names

    def apply(self, name):
        connection = oracledb.connect(user=self.config.app_user, password=self.config.app_password,
                                      dsn=self.config.dsn)
        try:
            cursor = connection.cursor()
            for sql in self.statements(name):
                start = time.perf_counter()
                cursor.execute(sql)
                index_name = re.search(r"INDEX\s+(\w+)", sql, re.IGNORECASE).group(1)
                print(f"  created {index_name} ({time.perf_counter() - start:.1f} s)")
            self.verify(cursor, name)
            cursor.close()
        finally:
            connection.close()

    def verify(self, cursor, name):
        cursor.execute("""SELECT index_name FROM user_indexes
                          WHERE  index_name NOT IN (SELECT index_name FROM user_constraints
                                                    WHERE  index_name IS NOT NULL)""")
        actual = {row[0] for row in cursor.fetchall()}
        expected = self.expected_indexes(name)
        if actual != expected:
            raise RuntimeError(f"Indexes differ from set {name}: expected {sorted(expected)}, "
                               f"found {sorted(actual)}")
        print(f"  index set {name}: {len(actual)} extra indexes, as expected")
