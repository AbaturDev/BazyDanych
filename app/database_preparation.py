from app.buffer_flusher import BufferFlusher
from app.container_control import ContainerControl
from app.state_checker import StateChecker


class DatabasePreparation:
    def __init__(self, config):
        self.config = config
        self.container_control = ContainerControl(config.container_name)
        self.buffer_flusher = BufferFlusher(config)
        self.state_checker = StateChecker(config)

    def prepare(self):
        self.container_control.recreate_database()

        self.state_checker.check()
        self.lock_optimizer_stats()

        self.buffer_flusher.flush()
        self.container_control.drop_os_cache()

    def lock_optimizer_stats(self):
        import oracledb
        connection = oracledb.connect(user="system", password=self.config.admin_password,
                                      dsn=self.config.dsn)
        try:
            cursor = connection.cursor()
            cursor.execute("ALTER SESSION SET CONTAINER = FREEPDB1")
            cursor.execute("BEGIN DBMS_STATS.LOCK_SCHEMA_STATS('APTEKA'); END;")
            cursor.close()
        finally:
            connection.close()
