# ============================================================
#   CONSUMIDOR AUDITORÍA - E-Commerce Simulado con RabbitMQ
#   Archivo: consumidor_auditoria.py
#   Rol: Registra TODOS los eventos del sistema (Topic Exchange)
# ============================================================

import pika
from datetime import datetime

# ------------------------------------------------------------
# CONEXIÓN AL BROKER
# ------------------------------------------------------------
conexion = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
canal = conexion.channel()

# ------------------------------------------------------------
# DECLARAR EL TOPIC EXCHANGE
# ------------------------------------------------------------
canal.exchange_declare(exchange='ecommerce_logs', exchange_type='topic')

# ------------------------------------------------------------
# COLA EXCLUSIVA — Topic Exchange con patrón amplio
# El patrón "ecommerce.#" captura absolutamente todo:
#   ecommerce.compra.exito
#   ecommerce.pago.error
#   ecommerce.envio.info  ... etc.
# ------------------------------------------------------------
resultado      = canal.queue_declare(queue='', exclusive=True)
cola_auditoria = resultado.method.queue

canal.queue_bind(
    exchange='ecommerce_logs',
    queue=cola_auditoria,
    routing_key='ecommerce.#'
)

# ------------------------------------------------------------
# CALLBACK — Registrar y clasificar cada evento
# ------------------------------------------------------------
def registrar_auditoria(ch, method, properties, body):
    timestamp   = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    mensaje     = body.decode()
    routing_key = method.routing_key

    # Clasificar por nivel de severidad según la routing key
    if 'error' in routing_key:
        nivel  = "!!! ERROR  "
        borde  = "!" * 55
    elif 'warning' in routing_key:
        nivel  = "  * WARNING"
        borde  = "*" * 55
    else:
        nivel  = "    INFO   "
        borde  = "-" * 55

    print(f"\n{borde}")
    print(f"  [AUDITORÍA | {nivel}]  {timestamp}")
    print(f"{borde}")
    print(f"  Ruta    : {routing_key}")
    print(f"  Mensaje : {mensaje}")
    print(f"{borde}")

# ------------------------------------------------------------
# SUSCRIPCIÓN A LA COLA
# ------------------------------------------------------------
canal.basic_consume(
    queue=cola_auditoria,
    on_message_callback=registrar_auditoria,
    auto_ack=True
)

# ------------------------------------------------------------
# INICIO DE ESCUCHA
# ------------------------------------------------------------
print("=" * 55)
print("   CONSUMIDOR AUDITORÍA ACTIVO")
print("=" * 55)
print("  Exchange : ecommerce_logs  (topic)")
print("  Patrón   : ecommerce.#  (captura todo)")
print("\n  Esperando mensajes... (Ctrl+C para salir)")
print("=" * 55)

canal.start_consuming()