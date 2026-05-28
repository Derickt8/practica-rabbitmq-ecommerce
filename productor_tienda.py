import pika
import time
 
# Conexión al broker RabbitMQ en localhost
conexion = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
canal = conexion.channel()
 
# --- DECLARACIÓN DE LOS TRES EXCHANGES ---
 
# 1. Topic Exchange: para logs del sistema con patrones
canal.exchange_declare(exchange='ecommerce_logs', exchange_type='topic')
 
# 2. Fanout Exchange: difunde a TODOS los suscritos (inventario, analytics, etc.)
canal.exchange_declare(exchange='ecommerce_broadcast', exchange_type='fanout')
 
# 3. Direct Exchange: enruta por clave exacta (notificaciones específicas)
canal.exchange_declare(exchange='ecommerce_notificaciones', exchange_type='direct')
 
print("=== PRODUCTOR TIENDA INICIADO ===")
print("Enviando mensajes simulados al broker...")
print("-" * 40)
 
# --- SIMULACIÓN DE EVENTOS DEL E-COMMERCE ---
 
eventos = [
    # (exchange, routing_key, mensaje)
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
 
for exchange, routing_key, mensaje in eventos:
    canal.basic_publish(
        exchange=exchange,
        routing_key=routing_key,
        body=mensaje.encode()
    )
    print(f"[ENVIADO] Exchange: {exchange:<30} | Clave: {routing_key:<30} | {mensaje}")
    time.sleep(0.8)  # Pausa para visualizar el flujo en tiempo real
 
print("-" * 40)
print("Todos los mensajes fueron enviados correctamente.")
conexion.close()
 
