import pika
import logging
import time
from core.interfaces import QueueBrokerInterface

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RabbitMQBroker(QueueBrokerInterface):
    """
    RabbitMQ adapter for QueueBrokerInterface.
    Manages connections, publishers, and subscribers to RabbitMQ.
    """
    
    def __init__(self, host: str, port: int, user: str, password: str):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.connection = None
        self.canal = None

    def connect(self) -> None:
        credentials = pika.PlainCredentials(self.user, self.password)
        parameters = pika.ConnectionParameters(
            host=self.host,
            port=self.port,
            credentials=credentials
        )
        
        # Connection retry loop with backoff
        max_retries = 15
        retry_delay = 2 # Start with 2 seconds
        
        for attempt in range(1, max_retries + 1):
            try:
                logger.info(f"Connecting to RabbitMQ at {self.host}:{self.port} (Attempt {attempt}/{max_retries})...")
                self.connection = pika.BlockingConnection(parameters)
                self.canal = self.connection.channel()
                logger.info("Successfully connected to RabbitMQ.")
                return
            except pika.exceptions.AMQPConnectionError as e:
                logger.warning(f"Connection failed: {e}. Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
                retry_delay = min(retry_delay * 1.5, 30) # Exponential backoff capped at 30 seconds
                
        logger.critical("Failed to connect to RabbitMQ after maximum retries.")
        raise ConnectionError("RabbitMQ broker is unreachable.")

    def publish(self, exchange: str, routing_key: str, message: str) -> None:
        if not self.canal or self.canal.is_closed:
            self.connect()
            
        try:
            self.canal.basic_publish(
                exchange=exchange,
                routing_key=routing_key,
                body=message.encode()
            )
            logger.info(f"Message published to exchange '{exchange}' with routing key '{routing_key}'.")
        except Exception as e:
            logger.error(f"Error publishing message to RabbitMQ: {e}")
            raise

    def subscribe(self, exchange: str, exchange_type: str, queue_name: str, routing_key: str, callback) -> None:
        if not self.canal or self.canal.is_closed:
            self.connect()
            
        try:
            # Declare exchange
            self.canal.exchange_declare(exchange=exchange, exchange_type=exchange_type)
            
            # Declare queue. Exclusive queues are created if queue name is empty
            is_exclusive = (queue_name == '')
            is_durable = not is_exclusive
            resultado = self.canal.queue_declare(queue=queue_name, exclusive=is_exclusive, durable=is_durable)
            actual_queue_name = resultado.method.queue
            
            # Bind queue to exchange
            self.canal.queue_bind(exchange=exchange, queue=actual_queue_name, routing_key=routing_key)
            
            # Consume messages
            self.canal.basic_consume(queue=actual_queue_name, on_message_callback=callback, auto_ack=True)
            logger.info(f"Subscribed to queue '{actual_queue_name}' bound to exchange '{exchange}' on routing key '{routing_key}'.")
        except Exception as e:
            logger.error(f"Error subscribing to queue: {e}")
            raise

    def start_consuming(self) -> None:
        if not self.canal or self.canal.is_closed:
            raise RuntimeError("Cannot start consuming; connection is not established or channel is closed.")
            
        try:
            logger.info("Started blocking consumption loop...")
            self.canal.start_consuming()
        except KeyboardInterrupt:
            logger.info("Consumption interrupted by user.")
            self.close()
        except Exception as e:
            logger.error(f"Error during message consumption loop: {e}")
            raise

    def close(self) -> None:
        try:
            if self.canal and not self.canal.is_closed:
                self.canal.close()
            if self.connection and not self.connection.is_closed:
                self.connection.close()
            logger.info("RabbitMQ connection closed.")
        except Exception as e:
            logger.error(f"Error while closing connection: {e}")
