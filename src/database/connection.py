"""
Módulo para manejar conexiones a la base de datos SQL Server
"""
import os
import yaml
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class DatabaseConnection:
    """Clase para manejar conexiones a SQL Server"""
    
    def __init__(self, config_path: str = "config/database.yaml"):
        """
        Inicializa la conexión usando un archivo de configuración
        
        Args:
            config_path: Ruta al archivo de configuración YAML
        """
        self.config = self._load_config(config_path)
        self.engine: Optional[Engine] = None
    
    def _load_config(self, config_path: str) -> dict:
        """Carga la configuración desde un archivo YAML"""
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        return config
    
    def _build_connection_string(self) -> str:
        """Construye la cadena de conexión para SQL Server"""
        db_config = self.config['database']
        
        # Usar variables de entorno si están disponibles
        host = os.getenv('DATABASE_HOST', db_config.get('host'))
        port = os.getenv('DATABASE_PORT', db_config.get('port'))
        database = os.getenv('DATABASE_NAME', db_config.get('database'))
        username = os.getenv('DATABASE_USER', db_config.get('username'))
        password = os.getenv('DATABASE_PASSWORD', db_config.get('password'))
        
        driver = db_config.get('driver', 'ODBC Driver 17 for SQL Server')
        return (
            f"mssql+pyodbc://{username}:{password}@{host}:{port}/{database}"
            f"?driver={driver.replace(' ', '+')}"
        )
    
    def connect(self) -> Engine:
        """Establece la conexión a la base de datos"""
        if self.engine is None:
            connection_string = self._build_connection_string()
            self.engine = create_engine(connection_string, echo=False)
        return self.engine
    
    def get_engine(self) -> Engine:
        """Obtiene el engine de SQLAlchemy"""
        if self.engine is None:
            return self.connect()
        return self.engine
    
    def disconnect(self):
        """Cierra la conexión"""
        if self.engine:
            self.engine.dispose()
            self.engine = None

