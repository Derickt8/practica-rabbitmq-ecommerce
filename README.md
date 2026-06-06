# E-Commerce RabbitMQ Microservices - Senior Clean Architecture

This project is a senior-level, modular, and SOLID-compliant simulation of an e-commerce platform using RabbitMQ for asynchronous microservices communication and SQLite databases for persistence. It features an interactive console CLI (`menu.py`) for triggering multiple use cases, managing configurations without default credentials, and reading from the databases.

---

## Directory Structure

The project follows a clean architectural layout:

```
practica-rabbitmq-ecommerce-main/
│
├── .env                            # Environment variables (no default credentials)
├── requirements.txt                # Python dependencies
├── docker-compose.yml              # Multi-container microservices orchestration
│
├── core/                           # Domain / Core Business Layer (pure Python)
│   ├── config.py                   # Environment configuration loader
│   ├── interfaces.py               # Abstract interfaces (Broker, Repositories)
│   └── models.py                   # Pure domain dataclass entities (LogEvent, PurchaseEvent)
│
├── infrastructure/                 # Adapters Layer (external systems implementation)
│   ├── sqlite_repository.py        # SQLite database engines
│   ├── rabbitmq_broker.py          # RabbitMQ integration (with auto-reconnect loops)
│   └── web_server.py               # Flask REST API engine
│
├── usecases/                       # Application Orchestration Layer (usecase interactions)
│   ├── audit_usecase.py            # Log auditing usecases
│   └── operative_usecase.py        # Inventory and notification usecases
│
├── Consumidor_Auditoria.py         # Entrypoint for Audit Service
├── Consumidor_operativo.py         # Entrypoint for Operational Service
├── productor_tienda.py             # Script to send mock messages programmatically
└── menu.py                         # Senior Control Panel (Interactive Console CLI)
```

---

## SOLID Principles Applied

1. **Single Responsibility Principle (SRP)**: Each class has a single task. For example, database operations are isolated in repositories, web routes in `FlaskWebServer`, and business flows in use case classes.
2. **Open/Closed Principle (OCP)**: Interfaces define interactions. Adding a new database (e.g., PostgreSQL) only requires writing a new adapter implementing `AuditRepositoryInterface` without changing use cases or core code.
3. **Liskov Substitution Principle (LSP)**: Inheriting classes can be swapped without breaking application behaviour.
4. **Interface Segregation Principle (ISP)**: Database functions are split into specialized interfaces (`AuditRepositoryInterface` and `OperationalRepositoryInterface`) so classes don't depend on methods they don't use.
5. **Dependency Inversion Principle (DIP)**: Use cases and applications depend only on abstract interfaces. Implementations (SQLite, Pika/RabbitMQ) are injected dynamically at runtime.

---

## Configuration

All configuration is managed through a central environment file to avoid hardcoding or using default credentials:

- **File**: `.env`
- **Settings**:
  - `RABBITMQ_HOST`: Hostname of the RabbitMQ server (`rabbitmq` inside Docker, `localhost` for local run).
  - `RABBITMQ_PORT`: Port for RabbitMQ (default `5672`).
  - `RABBITMQ_USER`: Custom RabbitMQ username (e.g., `ecom_user`).
  - `RABBITMQ_PASSWORD`: Custom RabbitMQ password (e.g., `ecom_secure_password`).
  - `API_PORT`: Port for the Flask REST API (default `5000`).

---

## Deployment & Execution

### Prerequisites

- Docker and Docker Compose installed.
- Python 3.10+ installed on host (for running `menu.py`).

### Step 1: Deploy Microservices (Self-Deploying)

Spin up the system by running:
```bash
docker compose up --build
```
This command automatically:
- Builds and configures RabbitMQ with custom credentials defined in `.env`.
- Runs a healthcheck to ensure RabbitMQ is fully initialized.
- Launches the operational and audit consumer microservices.
- Executes the productor script once to populate mock logs, then exits.
- Creates the local database files `auditoria.db` and `operativo.db` in the workspace directory.

### Step 2: Run the Control Panel CLI

In a separate terminal window on your host machine, install CLI dependencies and run the control panel:
```bash
pip install -r requirements.txt
python menu.py
```

---

## Control Panel Features (Console Menu)

The interactive CLI allows you to execute and test multiple use cases:

1. **Simulate Custom Product Purchase**: Prompt for product name, price, quantity, and customer email. Generates three synchronized events:
   - Broadcast stock update (Fanout exchange).
   - System log notification (Topic exchange, e.g., `ecommerce.compra.exito`).
   - Customer email notification (Direct exchange, e.g., `notif_cliente`).
2. **Publish Custom System Log**: Prompt for log level (INFO, WARNING, ERROR), key suffix, and message to publish onto `ecommerce_logs` exchange.
3. **View Audit Logs**: Queries the Flask REST API directly (`http://localhost:5000/api/messages`) and displays log events in a structured table.
4. **View Operational Database**: Directly queries `operativo.db` and prints the last 10 stock events and customer notifications.
5. **Exit**.

---

## REST API Documentation

Exposed by the Audit Consumer (SOC) microservice.

### GET /api/messages

Retrieves all consumed system audit log events.

- **URL**: `http://localhost:5000/api/messages`
- **Method**: `GET`
- **Headers**: `Content-Type: application/json`
- **Response Format**: List of JSON objects containing ID, timestamp, routing key, and message.
- **Example Call**:
  ```bash
  curl http://localhost:5000/api/messages
  ```
