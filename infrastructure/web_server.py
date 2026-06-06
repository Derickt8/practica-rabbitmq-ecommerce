from flask import Flask, jsonify
import logging
from core.interfaces import AuditRepositoryInterface

logger = logging.getLogger(__name__)

class FlaskWebServer:
    """
    Flask adapter for web interface.
    Exposes APIs to retrieve consumed audit log messages.
    """
    
    def __init__(self, repository: AuditRepositoryInterface, port: int):
        self.repository = repository
        self.port = port
        self.app = Flask(__name__)
        self._setup_routes()

    def _setup_routes(self) -> None:
        
        @self.app.route('/api/messages', methods=['GET'])
        def get_messages():
            try:
                logs = self.repository.get_logs()
                return jsonify(logs)
            except Exception as e:
                logger.error(f"Error serving messages: {e}")
                return jsonify({"error": "Failed to retrieve logs"}), 500

    def run(self) -> None:
        logger.info(f"Starting Flask API Server on port {self.port}...")
        self.app.run(host='0.0.0.0', port=self.port)
