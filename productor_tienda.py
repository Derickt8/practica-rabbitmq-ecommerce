import time
import logging
from core.config import RABBITMQ_HOST, RABBITMQ_PORT, RABBITMQ_USER, RABBITMQ_PASSWORD
from infrastructure.rabbitmq_broker import RabbitMQBroker

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Instantiate and connect the RabbitMQ broker adapter
broker = RabbitMQBroker(
    host=RABBITMQ_HOST,
    port=RABBITMQ_PORT,
    user=RABBITMQ_USER,
    password=RABBITMQ_PASSWORD
)

def publish_mock_events() -> None:
    broker.connect()
    
    # Declare the exchanges before publishing
    broker.canal.exchange_declare(exchange='ecommerce_logs', exchange_type='topic')
    broker.canal.exchange_declare(exchange='ecommerce_broadcast', exchange_type='fanout')
    broker.canal.exchange_declare(exchange='ecommerce_notificaciones', exchange_type='direct')
    
    events = [
        ('ecommerce_broadcast',      '',                        'EVENTO: Compra realizada - Pedido #1042 por $75.00'),
        ('ecommerce_logs',           'ecommerce.compra.exito',  'LOG INFO: Pedido #1042 procesado correctamente'),
        ('ecommerce_notificaciones', 'notif_cliente',           'SMS: Estimado cliente, su pedido #1042 fue confirmado'),
        ('ecommerce_logs',           'ecommerce.pago.error',    'LOG ERROR: Fallo en pasarela de pago para pedido #1043'),
        ('ecommerce_broadcast',      '',                        'EVENTO: Stock actualizado - Producto SKU-88 ahora tiene 14 unidades'),
        ('ecommerce_notificaciones', 'notif_admin',             'ALERTA ADMIN: Error en pasarela de pago detectado'),
        ('ecommerce_logs',           'ecommerce.envio.info',    'LOG INFO: Pedido #1042 asignado a transportista DHL'),
        ('ecommerce_broadcast',      '',                        'EVENTO: Nuevo usuario registrado - user_5523'),
        ('ecommerce_logs',           'ecommerce.usuario.nuevo', 'LOG INFO: Usuario user_5523 creado exitosamente'),
        ('ecommerce_notificaciones', 'notif_cliente',           'EMAIL: Bienvenido a la tienda, user_5523!'),
    ]
    
    logger.info("Starting publication of mock events...")
    for exchange, routing_key, message in events:
        broker.publish(exchange=exchange, routing_key=routing_key, message=message)
        time.sleep(0.8) # Pause for real-time visualization
        
    logger.info("All simulated events have been published successfully.")
    broker.close()

if __name__ == '__main__':
    publish_mock_events()
