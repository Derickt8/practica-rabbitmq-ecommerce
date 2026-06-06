import sqlite3
import requests
import sys
from core.config import RABBITMQ_PORT, RABBITMQ_USER, RABBITMQ_PASSWORD, API_PORT
from infrastructure.rabbitmq_broker import RabbitMQBroker

def get_rabbitmq_broker() -> RabbitMQBroker:
    # Since this CLI script runs on the host, it targets localhost
    return RabbitMQBroker(
        host="localhost",
        port=RABBITMQ_PORT,
        user=RABBITMQ_USER,
        password=RABBITMQ_PASSWORD
    )

def show_menu() -> None:
    print("\n" + "=" * 50)
    print("   E-COMMERCE SYSTEM CONTROL PANEL (SENIOR CLI)   ")
    print("=" * 50)
    print("1. Simulate Custom Product Purchase (Multiple Events)")
    print("2. Publish Custom System Log (Topic Exchange)")
    print("3. View Audit Logs (Fetch from Flask REST API)")
    print("4. View Operational Database (Stock & Notifications)")
    print("5. Exit")
    print("=" * 50)

def simulate_purchase(broker: RabbitMQBroker) -> None:
    print("\n--- Simulate Custom Purchase ---")
    product = input("Enter product name: ").strip()
    if not product:
        print("Error: Product name cannot be empty.")
        return

    # Validate price input
    try:
        price = float(input("Enter price per unit ($): "))
        if price <= 0:
            print("Error: Price must be a positive number.")
            return
    except ValueError:
        print("Error: Invalid price format.")
        return

    # Validate quantity input
    try:
        qty = int(input("Enter quantity: "))
        if qty <= 0:
            print("Error: Quantity must be a positive integer.")
            return
    except ValueError:
        print("Error: Invalid quantity format.")
        return

    email = input("Enter customer email: ").strip()
    if not email or "@" not in email or "." not in email:
        print("Error: Invalid email address format.")
        return

    total = price * qty
    
    # Connect and publish events
    broker.connect()
    
    # Event 1: Broadcast purchase (Fanout)
    broadcast_msg = f"EVENTO: Compra realizada - {product} x{qty} por ${total:.2f}"
    broker.publish(exchange='ecommerce_broadcast', routing_key='', message=broadcast_msg)
    
    # Event 2: Audit log (Topic)
    audit_msg = f"LOG INFO: Compra exitosa de {qty}x {product} por cliente {email}"
    broker.publish(exchange='ecommerce_logs', routing_key='ecommerce.compra.exito', message=audit_msg)
    
    # Event 3: Notification (Direct)
    notification_msg = f"EMAIL: Estimado cliente, su compra de {qty}x {product} fue confirmada!"
    broker.publish(exchange='ecommerce_notificaciones', routing_key='notif_cliente', message=notification_msg)
    
    broker.close()
    print(f"\nPurchase simulation completed! Sent 3 events for {product} (Total: ${total:.2f}).")

def publish_custom_log(broker: RabbitMQBroker) -> None:
    print("\n--- Publish Custom Log ---")
    print("Select Log Level:")
    print("1. INFO")
    print("2. WARNING")
    print("3. ERROR")
    choice = input("Choice (1-3): ").strip()
    
    levels = {"1": "INFO", "2": "WARNING", "3": "ERROR"}
    if choice not in levels:
        print("Error: Invalid log level selection.")
        return
    level = levels[choice]
    
    suffix = input("Enter routing key suffix (e.g., pago.error, envio.info): ").strip().lower()
    if not suffix:
        print("Error: Routing key suffix cannot be empty.")
        return
        
    message_content = input("Enter log message details: ").strip()
    if not message_content:
        print("Error: Log message cannot be empty.")
        return
        
    routing_key = f"ecommerce.{suffix}"
    full_message = f"LOG {level}: {message_content}"
    
    broker.connect()
    broker.publish(exchange='ecommerce_logs', routing_key=routing_key, message=full_message)
    broker.close()
    print(f"\nLog message published with routing key: {routing_key}")

def view_audit_logs() -> None:
    print("\n--- System Audit Logs (REST API) ---")
    url = f"http://localhost:{API_PORT}/api/messages"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            logs = response.json()
            if not logs:
                print("No audit logs found in the database.")
                return
            print(f"{'ID':<5} | {'Timestamp':<20} | {'Routing Key':<25} | {'Message'}")
            print("-" * 80)
            for log in logs:
                print(f"{log['id']:<5} | {log['timestamp']:<20} | {log['routing_key']:<25} | {log['message']}")
        else:
            print(f"Error: API returned status code {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the Audit REST API. Make sure the container/service is running.")

def view_operational_data() -> None:
    print("\n--- Operational Database ---")
    try:
        conn = sqlite3.connect("operativo.db")
        cursor = conn.cursor()
        
        # Query inventory
        print("\n[Inventory Logs]")
        cursor.execute("SELECT id, message FROM inventario ORDER BY id DESC LIMIT 10")
        inventory = cursor.fetchall()
        if not inventory:
            print("  No inventory events recorded yet.")
        for row in inventory:
            print(f"  {row[0]}. {row[1]}")
            
        # Query notifications
        print("\n[Customer Notifications]")
        cursor.execute("SELECT id, message FROM notificaciones ORDER BY id DESC LIMIT 10")
        notifications = cursor.fetchall()
        if not notifications:
            print("  No notification events recorded yet.")
        for row in notifications:
            print(f"  {row[0]}. {row[1]}")
            
        conn.close()
    except sqlite3.Error as e:
        print(f"Error querying SQLite database: {e}. Check if database exists.")

def main() -> None:
    broker = get_rabbitmq_broker()
    while True:
        show_menu()
        choice = input("Select an option (1-5): ").strip()
        if choice == "1":
            simulate_purchase(broker)
        elif choice == "2":
            publish_custom_log(broker)
        elif choice == "3":
            view_audit_logs()
        elif choice == "4":
            view_operational_data()
        elif choice == "5":
            print("Exiting control panel. Goodbye!")
            break
        else:
            print("Error: Invalid option. Please select between 1 and 5.")

if __name__ == '__main__':
    main()
