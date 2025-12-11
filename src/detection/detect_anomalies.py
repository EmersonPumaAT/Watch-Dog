"""
Script principal para detectar anomalías en rep_GLSource
"""
import pandas as pd
import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.database.extract_data import extract_year_data
from src.preprocessing.preprocess import DataPreprocessor
from src.detection.anomaly_detector import AnomalyDetector
from src.tracking.tracker import AnomalyTracker


def main():
    parser = argparse.ArgumentParser(
        description="Detectar anomalías en rep_GLSource usando Isolation Forest"
    )
    parser.add_argument(
        "--year",
        type=int,
        required=True,
        help="Año a analizar (ej: 2024)"
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=None,
        help="Umbral de alerta (0-1, más bajo = más sensible). Si no se especifica, usa el de config"
    )
    parser.add_argument(
        "--data-path",
        type=str,
        default=None,
        help="Ruta a datos ya extraídos (opcional, si no se proporciona se extraerán)"
    )
    parser.add_argument(
        "--skip-extraction",
        action="store_true",
        help="Saltar extracción de datos (usar datos existentes)"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🔍 WDog - Detección de Anomalías en rep_GLSource")
    print("=" * 60)
    
    # 1. Extraer datos
    if args.data_path and os.path.exists(args.data_path):
        print(f"\n📂 Cargando datos desde: {args.data_path}")
        df = pd.read_parquet(args.data_path)
    elif args.skip_extraction:
        data_path = f"data/raw/rep_GLSource_{args.year}.parquet"
        if os.path.exists(data_path):
            print(f"\n📂 Cargando datos existentes desde: {data_path}")
            df = pd.read_parquet(data_path)
        else:
            print(f"❌ No se encontraron datos en {data_path}")
            return
    else:
        print(f"\n📥 Extrayendo datos del año {args.year}...")
        df = extract_year_data(year=args.year)
    
    if len(df) == 0:
        print("❌ No hay datos para analizar")
        return
    
    print(f"✅ Datos cargados: {len(df)} registros")
    
    # 2. Preprocesar datos
    print("\n🔧 Preprocesando datos...")
    preprocessor = DataPreprocessor()
    df_processed = preprocessor.enrich_with_stats(df)
    print("✅ Preprocesamiento completado")
    
    # 3. Preparar características
    print("\n📊 Preparando características...")
    detector = AnomalyDetector()
    
    # Ajustar umbral si se especifica
    if args.threshold is not None:
        detector.set_alert_threshold(args.threshold)
    
    # 4. Entrenar modelo
    print("\n🎯 Entrenando modelo...")
    detector.train(df_processed)
    
    # Guardar modelo
    model_path = f"models/anomaly_detector_{args.year}.pkl"
    detector.save_model(model_path)
    
    # 5. Detectar anomalías
    print("\n🔍 Detectando anomalías...")
    anomalies = detector.detect(df_processed)
    
    print(f"\n📊 Resultados:")
    print(f"   Total de registros analizados: {len(df_processed)}")
    print(f"   Anomalías detectadas: {len(anomalies)}")
    print(f"   Porcentaje de anomalías: {len(anomalies)/len(df_processed)*100:.2f}%")
    
    if len(anomalies) > 0:
        # Guardar anomalías
        anomalies_path = f"data/anomalies/anomalies_{args.year}.parquet"
        os.makedirs(os.path.dirname(anomalies_path), exist_ok=True)
        anomalies.to_parquet(anomalies_path, index=False)
        print(f"\n💾 Anomalías guardadas en: {anomalies_path}")
        
        # Guardar reporte CSV para fácil visualización
        csv_path = f"data/anomalies/anomalies_{args.year}.csv"
        anomalies.to_csv(csv_path, index=False, encoding='utf-8-sig')
        print(f"📄 Reporte CSV guardado en: {csv_path}")
        
        # Tracking de anomalías
        print("\n📝 Registrando anomalías en sistema de tracking...")
        tracker = AnomalyTracker()
        for _, anomaly in anomalies.iterrows():
            tracker.track_anomaly(
                record_id=anomaly['rep_GLSourceID'],
                year=args.year,
                anomaly_data=anomaly.to_dict()
            )
        
        print("\n📋 Top 10 anomalías más significativas:")
        top_anomalies = anomalies.nsmallest(10, 'normalized_score')
        print(top_anomalies[['rep_GLSourceID', 'dtmDate', 'curCredit', 'curDebit', 
                             'normalized_score', 'deviation_percentage']].to_string())
        
        print("\n✅ Proceso completado exitosamente")
    else:
        print("\n✅ No se detectaron anomalías con el umbral configurado")


if __name__ == "__main__":
    main()

