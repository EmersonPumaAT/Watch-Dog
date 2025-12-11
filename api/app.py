"""
API REST para gestión de anomalías y configuración
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import os
from datetime import datetime
from typing import Dict, List

from src.tracking.tracker import AnomalyTracker
from src.alerts.alert_manager import AlertManager
from src.detection.anomaly_detector import AnomalyDetector
import yaml

app = Flask(__name__)
CORS(app)

tracker = AnomalyTracker()
alert_manager = AlertManager()


@app.route('/api/health', methods=['GET'])
def health():
    """Endpoint de salud"""
    return jsonify({'status': 'ok', 'message': 'WDog API está funcionando'})


@app.route('/api/anomalies', methods=['GET'])
def get_anomalies():
    """Obtiene todas las anomalías con filtros opcionales"""
    year = request.args.get('year', type=int)
    status = request.args.get('status')
    
    anomalies = tracker.get_all_anomalies(year=year, status=status)
    return jsonify({
        'count': len(anomalies),
        'anomalies': anomalies
    })


@app.route('/api/anomalies/<tracking_id>', methods=['GET'])
def get_anomaly(tracking_id: str):
    """Obtiene una anomalía específica por tracking_id"""
    anomaly = tracker.get_anomaly(tracking_id)
    
    if anomaly:
        return jsonify(anomaly)
    else:
        return jsonify({'error': 'Anomalía no encontrada'}), 404


@app.route('/api/anomalies/record/<int:record_id>', methods=['GET'])
def get_anomalies_by_record(record_id: int):
    """Obtiene todas las anomalías de un registro específico"""
    year = request.args.get('year', type=int)
    anomalies = tracker.get_anomalies_by_record(record_id, year=year)
    
    return jsonify({
        'record_id': record_id,
        'count': len(anomalies),
        'anomalies': anomalies
    })


@app.route('/api/anomalies/<tracking_id>/status', methods=['PUT'])
def update_anomaly_status(tracking_id: str):
    """Actualiza el estado de una anomalía"""
    data = request.get_json()
    status = data.get('status')
    
    if not status:
        return jsonify({'error': 'Status es requerido'}), 400
    
    tracker.update_status(tracking_id, status)
    
    anomaly = tracker.get_anomaly(tracking_id)
    return jsonify(anomaly)


@app.route('/api/anomalies/<tracking_id>/notify', methods=['POST'])
def notify_anomaly(tracking_id: str):
    """Envía una alerta para una anomalía específica"""
    anomaly = tracker.get_anomaly(tracking_id)
    
    if not anomaly:
        return jsonify({'error': 'Anomalía no encontrada'}), 404
    
    data = request.get_json() or {}
    users = data.get('users')  # Opcional, usa config por defecto
    
    result = alert_manager.send_alert(anomaly, users)
    
    # Marcar como notificada en el tracker
    notified_to = [u.get('email', '') for u in (users or alert_manager.alert_users)]
    tracker.mark_as_notified(tracking_id, notified_to)
    
    return jsonify(result)


@app.route('/api/anomalies/stats', methods=['GET'])
def get_stats():
    """Obtiene estadísticas de anomalías"""
    year = request.args.get('year', type=int)
    
    df = tracker.to_dataframe(year=year)
    
    if len(df) == 0:
        return jsonify({
            'total': 0,
            'by_status': {},
            'by_year': {}
        })
    
    stats = {
        'total': len(df),
        'by_status': df['status'].value_counts().to_dict(),
        'by_year': df['year'].value_counts().to_dict() if 'year' in df.columns else {},
        'avg_score': float(df['normalized_score'].mean()),
        'min_score': float(df['normalized_score'].min()),
        'max_score': float(df['normalized_score'].max())
    }
    
    return jsonify(stats)


@app.route('/api/config/threshold', methods=['GET', 'PUT'])
def manage_threshold():
    """Obtiene o actualiza el umbral de detección"""
    config_path = "config/detection.yaml"
    
    if request.method == 'GET':
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        return jsonify({
            'alert_threshold': config['detection']['alert_threshold']
        })
    
    elif request.method == 'PUT':
        data = request.get_json()
        new_threshold = data.get('threshold')
        
        if new_threshold is None or not 0 <= new_threshold <= 1:
            return jsonify({'error': 'Threshold debe estar entre 0 y 1'}), 400
        
        # Cargar y actualizar config
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        config['detection']['alert_threshold'] = new_threshold
        
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
        
        return jsonify({
            'message': 'Umbral actualizado exitosamente',
            'alert_threshold': new_threshold
        })


@app.route('/api/anomalies/export', methods=['GET'])
def export_anomalies():
    """Exporta anomalías a CSV"""
    year = request.args.get('year', type=int)
    status = request.args.get('status')
    
    df = tracker.to_dataframe(year=year)
    
    if len(df) == 0:
        return jsonify({'error': 'No hay anomalías para exportar'}), 404
    
    if status:
        df = df[df['status'] == status]
    
    csv_path = f"data/anomalies/export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    df.to_csv(csv_path, index=False, encoding='utf-8-sig')
    
    return jsonify({
        'message': 'Exportación completada',
        'file': csv_path,
        'count': len(df)
    })


if __name__ == '__main__':
    print("🚀 Iniciando WDog API...")
    print("📡 API disponible en http://localhost:5000")
    print("📚 Documentación de endpoints:")
    print("   GET  /api/health - Estado del servicio")
    print("   GET  /api/anomalies - Listar anomalías")
    print("   GET  /api/anomalies/<tracking_id> - Obtener anomalía específica")
    print("   PUT  /api/anomalies/<tracking_id>/status - Actualizar estado")
    print("   POST /api/anomalies/<tracking_id>/notify - Enviar alerta")
    print("   GET  /api/anomalies/stats - Estadísticas")
    print("   GET  /api/config/threshold - Obtener umbral")
    print("   PUT  /api/config/threshold - Actualizar umbral")
    print("   GET  /api/anomalies/export - Exportar a CSV")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

