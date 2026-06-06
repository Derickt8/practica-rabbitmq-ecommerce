from core.interfaces import OperationalRepositoryInterface, QueueBrokerInterface

class OperativeUseCase:
    """
    Coordinates business logic for store operational processes (inventory updates & customer notifications).
    """
    
    def __init__(self, repository: OperationalRepositoryInterface, broker: QueueBrokerInterface):
        self.repository = repository
        self.broker = broker

    def execute_consumption(self) -> None:
        """
        Subscribe to both inventory broadcast and customer notifications queues, and start consuming.
        """
        self.broker.connect()
        
        def inventory_callback(ch, method, properties, body):
            message = body.decode()
            self.repository.save_inventory(message)
            
        def notification_callback(ch, method, properties, body):
            message = body.decode()
            self.repository.save_notification(message)
            
        # Subscribe to inventory broadcast queue (Fanout)
        self.broker.subscribe(
            exchange='ecommerce_broadcast',
            exchange_type='fanout',
            queue_name='', # Exclusive temporary queue
            routing_key='',
            callback=inventory_callback
        )
        
        # Subscribe to client notifications queue (Direct)
        self.broker.subscribe(
            exchange='ecommerce_notificaciones',
            exchange_type='direct',
            queue_name='cola_notif_cliente', # Durable named queue
            routing_key='notif_cliente',
            callback=notification_callback
        )
        
        self.broker.start_consuming()
