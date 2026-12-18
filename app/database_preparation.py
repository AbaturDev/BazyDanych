from app.buffer_flusher import BufferFlusher
from app.container_control import ContainerControl
from app.index_sets import IndexSets
from app.state_checker import StateChecker


class DatabasePreparation:
    def __init__(self, config, gather_statistics=False):
        self.config = config
        self.gather_statistics = gather_statistics
        self.container_control = ContainerControl(config.container_name)
        self.buffer_flusher = BufferFlusher(config)
        self.state_checker = StateChecker(config)
        self.index_sets = IndexSets(config)

    def prepare(self, index_set):
        self.container_control.recreate_database()

        self.state_checker.check()
        self.index_sets.apply(index_set)
        self.configure_optimizer()
        self.lock_optimizer_stats()

        self.buffer_flusher.flush()
        self.container_control.drop_os_cache()

    def label(self, index_set):
        return index_set + "+stat" if self.gather_statistics else index_set

    def configure_optimizer(self):
        import oracledb
        level = self.config.optimizer_dynamic_sampling
        connection = oracledb.connect(user="system", password=self.config.admin_password,
                                      dsn=self.config.dsn)
        try:
            cursor = connection.cursor()
            cursor.execute(f"ALTER SYSTEM SET optimizer_dynamic_sampling = {level}")
            cursor.execute("SELECT value FROM v$parameter WHERE name = 'optimizer_dynamic_sampling'")
            current = int(cursor.fetchone()[0])
            cursor.close()
        finally:
            connection.close()
        if current != level:
            raise RuntimeError(f"optimizer_dynamic_sampling = {current}, expected {level}")
        print(f"  optimizer_dynamic_sampling = {current}")

    def lock_optimizer_stats(self):
        import time
        import oracledb
        connection = oracledb.connect(user="system", password=self.config.admin_password,
                                      dsn=self.config.dsn)
        try:
            cursor = connection.cursor()
            cursor.execute("ALTER SESSION SET CONTAINER = FREEPDB1")
            if self.gather_statistics:
                start = time.perf_counter()
                cursor.execute("BEGIN DBMS_STATS.GATHER_SCHEMA_STATS('APTEKA'); END;")
                print(f"  optimizer statistics gathered ({time.perf_counter() - start:.0f} s)")
            cursor.execute("BEGIN DBMS_STATS.LOCK_SCHEMA_STATS('APTEKA'); END;")
            cursor.close()
        finally:
            connection.close()
