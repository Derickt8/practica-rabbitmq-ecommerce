from abc import ABC, abstractmethod

class QueueBrokerInterface(ABC):
    """
    Interface for interacting with a message broker queue.
    """
    
    @abstractmethod
    def connect(self) -> None:
        """Establish a connection to the broker."""
        pass
        
    @abstractmethod
    def publish(self, exchange: str, routing_key: str, message: str) -> None:
        """Publish a message to a specific exchange with a routing key."""
        pass
        
    @abstractmethod
    def subscribe(self, exchange: str, exchange_type: str, queue_name: str, routing_key: str, callback) -> None:
        """Bind a queue to an exchange and start listening for messages."""
        pass
        
    @abstractmethod
    def start_consuming(self) -> None:
        """Start the blocking loop to consume messages."""
        pass
        
    @abstractmethod
    def close(self) -> None:
        """Close connection to the broker."""
        pass


class AuditRepositoryInterface(ABC):
    """
    Interface for managing persistence of audit logs.
    """
    
    @abstractmethod
    def save_log(self, timestamp: str, routing_key: str, message: str) -> None:
        """Save a system audit log entry."""
        pass
        
    @abstractmethod
    def get_logs(self) -> list:
        """Retrieve all saved audit logs."""
        pass


class OperationalRepositoryInterface(ABC):
    """
    Interface for managing persistence of operational inventory and notifications.
    """
    
    @abstractmethod
    def save_inventory(self, message: str) -> None:
        """Save an inventory transaction log."""
        pass
        
    @abstractmethod
    def get_inventory(self) -> list:
        """Retrieve all inventory logs."""
        pass
        
    @abstractmethod
    def save_notification(self, message: str) -> None:
        """Save a customer notification log."""
        pass
        
    @abstractmethod
    def get_notifications(self) -> list:
        """Retrieve all notification logs."""
        pass
