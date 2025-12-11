"""
Módulo para gestión de alertas a usuarios
"""
import yaml
from typing import List, Dict
from datetime import datetime
import json
import os


class AlertManager:
    """Clase para gestionar alertas a usuarios"""
    
    def __init__(self, config_path: str = "config/detection.yaml"):
        """
        Inicializa el gestor de alertas
        
        Args:
            config_path: Ruta al archivo de configuración
        """
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        self.alert_users = self.config['detection']['alert_users']
        self.alert_history_path = "data/alerts/alert_history.json"
        self._ensure_alert_history()
    
    def _ensure_alert_history(self):
        """Asegura que existe el archivo de historial de alertas"""
        os.makedirs(os.path.dirname(self.alert_history_path), exist_ok=True)
        if not os.path.exists(self.alert_history_path):
            with open(self.alert_history_path, 'w', encoding='utf-8') as f:
                json.dump({'alerts': []}, f, indent=2)
    
    def _load_alert_history(self) -> Dict:
        """Carga el historial de alertas"""
        with open(self.alert_history_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _save_alert_history(self, history: Dict):
        """Guarda el historial de alertas"""
        with open(self.alert_history_path, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2, ensure_ascii=False, default=str)
    
    def format_anomaly_message(self, anomaly_data: Dict) -> str:
        """
        Formatea un mensaje de alerta para una anomalía
        
        Args:
            anomaly_data: Diccionario con datos de la anomalía
        
        Returns:
            Mensaje formateado
        """
        record_id = anomaly_data.get('record_id', 'N/A')
        score = anomaly_data.get('normalized_score', 0)
        deviation = anomaly_data.get('deviation_percentage', 0)
        
        dtm_date = anomaly_data.get('data', {}).get('dtmDate', 'N/A')
        cur_credit = anomaly_data.get('data', {}).get('curCredit', 0)
        cur_debit = anomaly_data.get('data', {}).get('curDebit', 0)
        account_number = anomaly_data.get('data', {}).get('accountNumber', 'N/A')
        description = anomaly_data.get('data', {}).get('strDescription', 'N/A')
        
        message = f"""
🚨 ALERTA DE ANOMALÍA DETECTADA

ID de Registro: {record_id}
Fecha de Transacción: {dtm_date}
Fecha de Detección: {anomaly_data.get('detected_at', 'N/A')}

📊 Detalles de la Anomalía:
   - Score de Anomalía: {score:.4f}
   - Desviación del Promedio: {deviation:.2f}%

💰 Información Financiera:
   - Crédito: ${cur_credit:,.2f}
   - Débito: ${cur_debit:,.2f}
   - Cuenta: {account_number}

📝 Descripción: {description}

🔗 Tracking ID: {anomaly_data.get('tracking_id', 'N/A')}

---
Este es un mensaje automático del sistema WDog de detección de anomalías.
        """
        
        return message.strip()
    
    def send_alert(self, anomaly_data: Dict, users: List[Dict] = None) -> Dict:
        """
        Envía una alerta sobre una anomalía
        
        Args:
            anomaly_data: Datos de la anomalía
            users: Lista de usuarios a notificar (opcional, usa config por defecto)
        
        Returns:
            Diccionario con resultado del envío
        """
        if users is None:
            users = self.alert_users
        
        message = self.format_anomaly_message(anomaly_data)
        
        # Aquí puedes integrar con tu sistema de notificaciones
        # Por ejemplo: email, Slack, Teams, etc.
        
        alert_result = {
            'tracking_id': anomaly_data.get('tracking_id'),
            'sent_at': datetime.now().isoformat(),
            'users_notified': [u['email'] for u in users],
            'message': message,
            'status': 'sent'
        }
        
        # Guardar en historial
        history = self._load_alert_history()
        history['alerts'].append(alert_result)
        self._save_alert_history(history)
        
        # Por ahora solo imprime (puedes integrar con email/Slack/etc)
        print("\n" + "=" * 60)
        print("🚨 ALERTA ENVIADA")
        print("=" * 60)
        print(message)
        print("=" * 60)
        print(f"📧 Usuarios notificados: {', '.join([u['email'] for u in users])}")
        print("=" * 60 + "\n")
        
        return alert_result
    
    def send_batch_alerts(self, anomalies: List[Dict]) -> List[Dict]:
        """
        Envía alertas en lote para múltiples anomalías
        
        Args:
            anomalies: Lista de anomalías
        
        Returns:
            Lista de resultados de envío
        """
        results = []
        for anomaly in anomalies:
            result = self.send_alert(anomaly)
            results.append(result)
        
        return results

