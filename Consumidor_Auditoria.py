import threading
import logging
from core.config import RABBITMQ_HOST, RABBITMQ_PORT, RABBITMQ_USER, RABBITMQ_PASSWORD, API_PORT
from infrastructure.sqlite_repository import SQLiteAuditRepository
from infrastructure.rabbitmq_broker import RabbitMQBroker
from infrastructure.web_server import FlaskWebServer
from usecases.audit_usecase import AuditUseCase

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Instantiate infrastructure components (adapters)
repository = SQLiteAuditRepository()
broker = RabbitMQBroker(
    host=RABBITMQ_HOST,
    port=RABBITMQ_PORT,
    user=RABBITMQ_USER,
    password=RABBITMQ_PASSWORD
)

# Instantiate the usecase and inject dependencies
usecase = AuditUseCase(repository=repository, broker=broker)

# Function to run message consumption in a background thread
def run_consumption_loop():
    logger.info("Initializing Audit Queue consumption...")
    usecase.execute_consumption()

# Spawn background thread for RabbitMQ
consumption_thread = threading.Thread(target=run_consumption_loop)
consumption_thread.daemon = True
consumption_thread.start()

# Instantiate and start the API web server in the main thread
web_server = FlaskWebServer(repository=repository, port=API_PORT)

if __name__ == '__main__':
    logger.info("Starting Audit Service...")
    web_server.run()