"""
Módulo para tracking y almacenamiento de anomalías detectadas
"""
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd


class AnomalyTracker:
    """Clase para hacer tracking de anomalías detectadas"""
    
    def __init__(self, tracking_db_path: str = "data/tracking/anomalies_db.json"):
        """
        Inicializa el tracker
        
        Args:
            tracking_db_path: Ruta al archivo JSON de tracking
        """
        self.tracking_db_path = tracking_db_path
        self.db: Dict = self._load_db()
    
    def _load_db(self) -> Dict:
        """Carga la base de datos de tracking"""
        if os.path.exists(self.tracking_db_path):
            with open(self.tracking_db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            'anomalies': [],
            'metadata': {
                'created_at': datetime.now().isoformat(),
                'total_anomalies': 0
            }
        }
    
    def _save_db(self):
        """Guarda la base de datos de tracking"""
        os.makedirs(os.path.dirname(self.tracking_db_path), exist_ok=True)
        self.db['metadata']['last_updated'] = datetime.now().isoformat()
        self.db['metadata']['total_anomalies'] = len(self.db['anomalies'])
        
        with open(self.tracking_db_path, 'w', encoding='utf-8') as f:
            json.dump(self.db, f, indent=2, ensure_ascii=False, default=str)
    
    def track_anomaly(
        self,
        record_id: int,
        year: int,
        anomaly_data: Dict,
        detected_at: Optional[datetime] = None
    ) -> str:
        """
        Registra una anomalía detectada
        
        Args:
            record_id: ID del registro anómalo (rep_GLSourceID)
            year: Año de análisis
            anomaly_data: Diccionario con datos de la anomalía
            detected_at: Fecha de detección (opcional)
        
        Returns:
            ID único del tracking
        """
        if detected_at is None:
            detected_at = datetime.now()
        
        tracking_id = f"ANOM-{year}-{record_id}-{detected_at.strftime('%Y%m%d%H%M%S')}"
        
        anomaly_record = {
            'tracking_id': tracking_id,
            'record_id': int(record_id),
            'year': year,
            'detected_at': detected_at.isoformat(),
            'anomaly_score': float(anomaly_data.get('anomaly_score', 0)),
            'normalized_score': float(anomaly_data.get('normalized_score', 0)),
            'deviation_percentage': float(anomaly_data.get('deviation_percentage', 0)),
            'data': {
                'dtmDate': str(anomaly_data.get('dtmDate', '')),
                'curCredit': float(anomaly_data.get('curCredit', 0)),
                'curDebit': float(anomaly_data.get('curDebit', 0)),
                'accountNumber': str(anomaly_data.get('accountNumber', '')),
                'accountID': int(anomaly_data.get('accountID', 0)) if anomaly_data.get('accountID') else None,
                'strDescription': str(anomaly_data.get('strDescription', '')),
                'strTransactionID': str(anomaly_data.get('strTransactionID', '')),
                'officeId': int(anomaly_data.get('officeId', 0)) if anomaly_data.get('officeId') else None,
            },
            'status': 'new',
            'notified': False,
            'notified_at': None,
            'notified_to': []
        }
        
        # Verificar si ya existe
        existing = [a for a in self.db['anomalies'] if a['record_id'] == record_id and a['year'] == year]
        if existing:
            # Actualizar registro existente
            existing[0].update(anomaly_record)
            tracking_id = existing[0]['tracking_id']
        else:
            # Agregar nuevo registro
            self.db['anomalies'].append(anomaly_record)
        
        self._save_db()
        return tracking_id
    
    def get_anomaly(self, tracking_id: str) -> Optional[Dict]:
        """
        Obtiene una anomalía por su tracking_id
        
        Args:
            tracking_id: ID del tracking
        
        Returns:
            Diccionario con datos de la anomalía o None
        """
        for anomaly in self.db['anomalies']:
            if anomaly['tracking_id'] == tracking_id:
                return anomaly
        return None
    
    def get_anomalies_by_record(self, record_id: int, year: Optional[int] = None) -> List[Dict]:
        """
        Obtiene todas las anomalías de un registro específico
        
        Args:
            record_id: ID del registro
            year: Año opcional para filtrar
        
        Returns:
            Lista de anomalías
        """
        results = [a for a in self.db['anomalies'] if a['record_id'] == record_id]
        if year:
            results = [a for a in results if a['year'] == year]
        return results
    
    def get_all_anomalies(self, year: Optional[int] = None, status: Optional[str] = None) -> List[Dict]:
        """
        Obtiene todas las anomalías con filtros opcionales
        
        Args:
            year: Filtrar por año
            status: Filtrar por estado ('new', 'reviewed', 'resolved', etc.)
        
        Returns:
            Lista de anomalías
        """
        results = self.db['anomalies'].copy()
        
        if year:
            results = [a for a in results if a['year'] == year]
        
        if status:
            results = [a for a in results if a.get('status') == status]
        
        return results
    
    def mark_as_notified(self, tracking_id: str, notified_to: List[str]):
        """
        Marca una anomalía como notificada
        
        Args:
            tracking_id: ID del tracking
            notified_to: Lista de usuarios/emails notificados
        """
        anomaly = self.get_anomaly(tracking_id)
        if anomaly:
            anomaly['notified'] = True
            anomaly['notified_at'] = datetime.now().isoformat()
            anomaly['notified_to'] = notified_to
            self._save_db()
    
    def update_status(self, tracking_id: str, status: str):
        """
        Actualiza el estado de una anomalía
        
        Args:
            tracking_id: ID del tracking
            status: Nuevo estado ('new', 'reviewed', 'resolved', 'false_positive')
        """
        anomaly = self.get_anomaly(tracking_id)
        if anomaly:
            anomaly['status'] = status
            anomaly['status_updated_at'] = datetime.now().isoformat()
            self._save_db()
    
    def to_dataframe(self, year: Optional[int] = None) -> pd.DataFrame:
        """
        Convierte el tracking a DataFrame para análisis
        
        Args:
            year: Filtrar por año opcional
        
        Returns:
            DataFrame con anomalías
        """
        anomalies = self.get_all_anomalies(year=year)
        
        if not anomalies:
            return pd.DataFrame()
        
        # Aplanar estructura para DataFrame
        records = []
        for anomaly in anomalies:
            record = {
                'tracking_id': anomaly['tracking_id'],
                'record_id': anomaly['record_id'],
                'year': anomaly['year'],
                'detected_at': anomaly['detected_at'],
                'anomaly_score': anomaly['anomaly_score'],
                'normalized_score': anomaly['normalized_score'],
                'deviation_percentage': anomaly['deviation_percentage'],
                'status': anomaly['status'],
                'notified': anomaly['notified'],
                **anomaly['data']
            }
            records.append(record)
        
        return pd.DataFrame(records)

