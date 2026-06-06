import sqlite3
import logging
from core.interfaces import AuditRepositoryInterface, OperationalRepositoryInterface

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SQLiteAuditRepository(AuditRepositoryInterface):
    """
    SQLite adapter for AuditRepositoryInterface.
    Handles persistence of system audit logs.
    """
    
    def __init__(self, db_path: str = "auditoria.db"):
        self.db_path = db_path
        self._initialize_db()

    def _initialize_db(self) -> None:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        routing_key TEXT NOT NULL,
                        message TEXT NOT NULL
                    )
                ''')
                conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Failed to initialize SQLite Audit DB: {e}")
            raise

    def save_log(self, timestamp: str, routing_key: str, message: str) -> None:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO logs (timestamp, routing_key, message) VALUES (?, ?, ?)",
                    (timestamp, routing_key, message)
                )
                conn.commit()
                logger.info(f"Successfully saved audit log: {routing_key}")
        except sqlite3.Error as e:
            logger.error(f"Failed to save log in SQLite DB: {e}")
            raise

    def get_logs(self) -> list:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, timestamp, routing_key, message FROM logs ORDER BY id DESC")
                rows = cursor.fetchall()
                return [
                    {
                        "id": row[0],
                        "timestamp": row[1],
                        "routing_key": row[2],
                        "message": row[3]
                    }
                    for row in rows
                ]
        except sqlite3.Error as e:
            logger.error(f"Failed to query logs from SQLite DB: {e}")
            raise


class SQLiteOperationalRepository(OperationalRepositoryInterface):
    """
    SQLite adapter for OperationalRepositoryInterface.
    Handles persistence of inventory transactions and notifications.
    """
    
    def __init__(self, db_path: str = "operativo.db"):
        self.db_path = db_path
        self._initialize_db()

    def _initialize_db(self) -> None:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS inventario (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        message TEXT NOT NULL
                    )
                ''')
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS notificaciones (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        message TEXT NOT NULL
                    )
                ''')
                conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Failed to initialize SQLite Operational DB: {e}")
            raise

    def save_inventory(self, message: str) -> None:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO inventario (message) VALUES (?)", (message,))
                conn.commit()
                logger.info("Successfully saved inventory broadcast event")
        except sqlite3.Error as e:
            logger.error(f"Failed to save inventory event: {e}")
            raise

    def get_inventory(self) -> list:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, message FROM inventario ORDER BY id DESC")
                rows = cursor.fetchall()
                return [{"id": row[0], "message": row[1]} for row in rows]
        except sqlite3.Error as e:
            logger.error(f"Failed to query inventory events: {e}")
            raise

    def save_notification(self, message: str) -> None:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO notificaciones (message) VALUES (?)", (message,))
                conn.commit()
                logger.info("Successfully saved notification event")
        except sqlite3.Error as e:
            logger.error(f"Failed to save notification event: {e}")
            raise

    def get_notifications(self) -> list:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, message FROM notificaciones ORDER BY id DESC")
                rows = cursor.fetchall()
                return [{"id": row[0], "message": row[1]} for row in rows]
        except sqlite3.Error as e:
            logger.error(f"Failed to query notification events: {e}")
            raise
