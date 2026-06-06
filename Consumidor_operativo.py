import logging
from core.config import RABBITMQ_HOST, RABBITMQ_PORT, RABBITMQ_USER, RABBITMQ_PASSWORD
from infrastructure.sqlite_repository import SQLiteOperationalRepository
from infrastructure.rabbitmq_broker import RabbitMQBroker
from usecases.operative_usecase import OperativeUseCase

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Instantiate infrastructure components (adapters)
repository = SQLiteOperationalRepository()
broker = RabbitMQBroker(
    host=RABBITMQ_HOST,
    port=RABBITMQ_PORT,
    user=RABBITMQ_USER,
    password=RABBITMQ_PASSWORD
)

# Instantiate the usecase and inject dependencies
usecase = OperativeUseCase(repository=repository, broker=broker)

if __name__ == '__main__':
    logger.info("Starting Operational Consumer Service...")
    usecase.execute_consumption()