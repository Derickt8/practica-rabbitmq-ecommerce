from dataclasses import dataclass

@dataclass
class LogEvent:
    """
    Domain entity representing an audit log event.
    """
    id: int
    timestamp: str
    routing_key: str
    message: str


@dataclass
class PurchaseEvent:
    """
    Domain entity representing a mock purchase transaction event.
    """
    product_name: str
    price: float
    quantity: int
    email: str
