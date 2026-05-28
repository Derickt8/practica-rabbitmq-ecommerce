# ============================================================
#   CONSUMIDOR OPERATIVO - E-Commerce Simulado con RabbitMQ
#   Archivo: consumidor_operativo.py
#   Rol: Gestiona inventario (Fanout) y notif. cliente (Direct)
# ============================================================

import pika

# ------------------------------------------------------------
# CONEXIÓN AL BROKER
# ------------------------------------------------------------
conexion = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
canal = conexion.channel()

# ------------------------------------------------------------
# DECLARAR EXCHANGES (deben coincidir con el productor)
# ------------------------------------------------------------
canal.exchange_declare(exchange='ecommerce_broadcast',      exchange_type='fanout')
canal.exchange_declare(exchange='ecommerce_notificaciones', exchange_type='direct')

# ------------------------------------------------------------
# COLA 1 — Fanout Exchange (descuento de inventario)
# Cola exclusiva: se crea y destruye con esta conexión
# ------------------------------------------------------------
resultado_fanout  = canal.queue_declare(queue='', exclusive=True)
cola_inventario   = resultado_fanout.method.queue

canal.queue_bind(
    exchange='ecommerce_broadcast',
    queue=cola_inventario
)

# ------------------------------------------------------------
# COLA 2 — Direct Exchange (notificaciones al cliente)
# Cola durable: sobrevive a reinicios del broker
# ------------------------------------------------------------
resultado_direct = canal.queue_declare(queue='cola_notif_cliente', durable=True)
cola_notif       = resultado_direct.method.queue

canal.queue_bind(
    exchange='ecommerce_notificaciones',
    queue=cola_notif,
    routing_key='notif_cliente'
)

# ------------------------------------------------------------
# CALLBACK 1 — Procesar eventos de inventario (Fanout)
# ------------------------------------------------------------
def procesar_inventario(ch, method, properties, body):
    mensaje = body.decode()
    print(f"\n{'=' * 55}")
    print(f"  [OPERATIVO - INVENTARIO] Evento broadcast recibido")
    print(f"{'=' * 55}")
    print(f"  Mensaje : {mensaje}")
    print(f"  Acción  : Verificando stock y descontando unidades...")
    print(f"{'=' * 55}")

# ------------------------------------------------------------
# CALLBACK 2 — Procesar notificaciones al cliente (Direct)
# ------------------------------------------------------------
def procesar_notificacion_cliente(ch, method, properties, body):
    mensaje = body.decode()
    print(f"\n{'=' * 55}")
    print(f"  [OPERATIVO - NOTIFICACIONES] Mensaje directo recibido")
    print(f"{'=' * 55}")
    print(f"  Mensaje : {mensaje}")
    print(f"  Acción  : Enviando notificación al cliente...")
    print(f"{'=' * 55}")

# ------------------------------------------------------------
# SUSCRIPCIÓN A LAS DOS COLAS
# ------------------------------------------------------------
canal.basic_consume(
    queue=cola_inventario,
    on_message_callback=procesar_inventario,
    auto_ack=True
)

canal.basic_consume(
    queue=cola_notif,
    on_message_callback=procesar_notificacion_cliente,
    auto_ack=True
)

# ------------------------------------------------------------
# INICIO DE ESCUCHA
# ------------------------------------------------------------
print("=" * 55)
print("   CONSUMIDOR OPERATIVO ACTIVO")
print("=" * 55)
print("  Escuchando:")
print("    - Fanout : ecommerce_broadcast  (inventario)")
print("    - Direct : notif_cliente        (notificaciones)")
print("\n  Esperando mensajes... (Ctrl+C para salir)")
print("=" * 55)

canal.start_consuming()