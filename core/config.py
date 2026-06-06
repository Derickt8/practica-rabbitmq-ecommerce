import os

def load_environment() -> None:
    """
    Reads variables from the .env file and injects them 
    into system environment variables if they are not already set.
    """
    env_path = '.env'
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                # Skip comments and empty lines
                if line and not line.startswith('#') and '=' in line:
                    key, val = line.split('=', 1)
                    key = key.strip()
                    val = val.strip()
                    # Do not overwrite already set variables
                    if key not in os.environ:
                        os.environ[key] = val

# Automatically load environmental configurations on import
load_environment()

RABBITMQ_USER = os.getenv('RABBITMQ_USER', 'ecom_user')
RABBITMQ_PASSWORD = os.getenv('RABBITMQ_PASSWORD', 'ecom_secure_password')
RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'localhost')
RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT', '5672'))
API_PORT = int(os.getenv('API_PORT', '5000'))
