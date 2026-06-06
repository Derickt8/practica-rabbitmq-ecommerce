from datetime import datetime
from core.interfaces import AuditRepositoryInterface, QueueBrokerInterface

class AuditUseCase:
    """
    Coordinates business logic for system auditing and security logging.
    """
    
    def __init__(self, repository: AuditRepositoryInterface, broker: QueueBrokerInterface):
        self.repository = repository
        self.broker = broker

    def execute_consumption(self) -> None:
        """
        Subscribe to logs topic exchange and start listening.
        """
        self.broker.connect()
        
        def rabbitmq_callback(ch, method, properties, body):
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            message = body.decode()
            routing_key = method.routing_key
            
            # Delegate storage to repository
            self.repository.save_log(timestamp, routing_key, message)
            
        self.broker.subscribe(
            exchange='ecommerce_logs',
            exchange_type='topic',
            queue_name='', # Exclusive queue for audit logging
            routing_key='ecommerce.#',
            callback=rabbitmq_callback
        )
        
        self.broker.start_consuming()

    def get_all_logs(self) -> list:
        """
        Retrieve logs from audit database repository.
        """
        return self.repository.get_logs()
