"""
Script de ejemplo para usar el sistema WDog
"""
import sys
import os

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.database.extract_data import extract_year_data
from src.preprocessing.preprocess import DataPreprocessor
from src.detection.anomaly_detector import AnomalyDetector
from src.tracking.tracker import AnomalyTracker
from src.alerts.alert_manager import AlertManager


def ejemplo_completo():
    """Ejemplo completo de uso del sistema"""
    
    print("=" * 60)
    print("🚀 Ejemplo de uso de WDog - Detección de Anomalías")
    print("=" * 60)
    
    # Configuración
    YEAR = 2024
    THRESHOLD = 0.15  # Umbral de alerta (ajustable)
    
    # 1. Extraer datos del año
    print(f"\n📥 Paso 1: Extrayendo datos del año {YEAR}...")
    try:
        df = extract_year_data(year=YEAR)
        print(f"✅ Datos extraídos: {len(df)} registros")
    except Exception as e:
        print(f"❌ Error al extraer datos: {e}")
        print("💡 Asegúrate de configurar las credenciales en config/database.yaml")
        return
    
    if len(df) == 0:
        print("⚠️  No hay datos para analizar")
        return
    
    # 2. Preprocesar datos
    print("\n🔧 Paso 2: Preprocesando datos...")
    preprocessor = DataPreprocessor()
    df_processed = preprocessor.enrich_with_stats(df)
    print("✅ Preprocesamiento completado")
    
    # 3. Entrenar modelo y detectar anomalías
    print("\n🎯 Paso 3: Entrenando modelo y detectando anomalías...")
    detector = AnomalyDetector()
    detector.set_alert_threshold(THRESHOLD)
    detector.train(df_processed)
    
    anomalies = detector.detect(df_processed)
    print(f"✅ Anomalías detectadas: {len(anomalies)}")
    
    # 4. Tracking de anomalías
    print("\n📝 Paso 4: Registrando anomalías...")
    tracker = AnomalyTracker()
    
    for _, anomaly_row in anomalies.iterrows():
        anomaly_dict = anomaly_row.to_dict()
        tracking_id = tracker.track_anomaly(
            record_id=anomaly_dict['rep_GLSourceID'],
            year=YEAR,
            anomaly_data=anomaly_dict
        )
        print(f"   ✓ Registrado: {tracking_id}")
    
    # 5. Enviar alertas
    print("\n🚨 Paso 5: Enviando alertas...")
    alert_manager = AlertManager()
    
    all_anomalies = tracker.get_all_anomalies(year=YEAR)
    for anomaly in all_anomalies[:5]:  # Enviar solo las primeras 5 como ejemplo
        alert_manager.send_alert(anomaly)
    
    # 6. Mostrar estadísticas
    print("\n📊 Paso 6: Estadísticas...")
    stats = tracker.to_dataframe(year=YEAR)
    if len(stats) > 0:
        print(f"\n   Total de anomalías: {len(stats)}")
        print(f"   Score promedio: {stats['normalized_score'].mean():.4f}")
        print(f"   Desviación promedio: {stats['deviation_percentage'].mean():.2f}%")
        print(f"\n   Top 5 anomalías más significativas:")
        top5 = stats.nsmallest(5, 'normalized_score')
        for idx, row in top5.iterrows():
            print(f"      - ID {row['record_id']}: Score {row['normalized_score']:.4f}, "
                  f"Desviación {row['deviation_percentage']:.2f}%")
    
    print("\n" + "=" * 60)
    print("✅ Proceso completado exitosamente")
    print("=" * 60)
    print("\n💡 Próximos pasos:")
    print("   - Revisa los archivos en data/anomalies/")
    print("   - Consulta el tracking en data/tracking/anomalies_db.json")
    print("   - Inicia la API con: python api/app.py")
    print("   - Ajusta el umbral en config/detection.yaml o vía API")


if __name__ == "__main__":
    ejemplo_completo()

