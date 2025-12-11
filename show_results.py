"""
Script para mostrar resultados de la detección de anomalías
"""
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def show_results(year=2024):
    """Muestra un resumen visual de los resultados"""
    
    anomalies_path = f"data/anomalies/anomalies_{year}.csv"
    
    if not os.path.exists(anomalies_path):
        print(f"❌ No se encontraron resultados para el año {year}")
        print(f"   Ejecuta primero: python3 src/detection/detect_anomalies.py --year {year}")
        return
    
    df = pd.read_csv(anomalies_path)
    
    print("=" * 80)
    print(f"📊 RESUMEN DE ANOMALÍAS DETECTADAS - AÑO {year}")
    print("=" * 80)
    
    print(f"\n✅ Total de anomalías detectadas: {len(df)}")
    print(f"📈 Score promedio de anomalía: {df['normalized_score'].mean():.4f}")
    print(f"📉 Score mínimo (más anómalo): {df['normalized_score'].min():.4f}")
    print(f"📊 Desviación promedio del promedio mensual: {df['deviation_percentage'].mean():.2f}%")
    
    print("\n" + "=" * 80)
    print("🔝 TOP 10 ANOMALÍAS MÁS SIGNIFICATIVAS (por score de anomalía)")
    print("=" * 80)
    
    top10 = df.nsmallest(10, 'normalized_score')
    
    for idx, row in top10.iterrows():
        print(f"\n📍 ID: {row['rep_GLSourceID']}")
        print(f"   📅 Fecha: {row['dtmDate']}")
        print(f"   💰 Crédito: ${row['curCredit']:,.2f}")
        print(f"   💸 Débito: ${row['curDebit']:,.2f}")
        print(f"   📊 Score: {row['normalized_score']:.4f} (más bajo = más anómalo)")
        print(f"   📈 Desviación: {row['deviation_percentage']:.2f}% del promedio mensual")
        print(f"   📝 Descripción: {row.get('strDescription', 'N/A')[:60]}...")
        print(f"   🏢 Cuenta: {row.get('accountNumber', 'N/A')}")
    
    print("\n" + "=" * 80)
    print("📈 DISTRIBUCIÓN POR MES")
    print("=" * 80)
    
    df['month'] = pd.to_datetime(df['dtmDate']).dt.strftime('%Y-%m')
    monthly = df.groupby('month').size().sort_values(ascending=False)
    
    for month, count in monthly.items():
        print(f"   {month}: {count} anomalías")
    
    print("\n" + "=" * 80)
    print("💡 INTERPRETACIÓN")
    print("=" * 80)
    print("""
   • Score más bajo = Anomalía más significativa
   • Desviación > 1000% = Pico muy alto comparado con el promedio mensual
   • El sistema detectó correctamente registros que desvían significativamente
     del patrón normal (promedio mensual ~$200-500)
   
   Ejemplo: Si el promedio mensual es $200 y se detecta un registro de $20,000,
   la desviación sería del 9,900% (100x el promedio).
    """)
    
    print("=" * 80)
    print(f"📁 Archivos generados:")
    print(f"   • Anomalías CSV: {anomalies_path}")
    print(f"   • Anomalías Parquet: {anomalies_path.replace('.csv', '.parquet')}")
    print(f"   • Tracking JSON: data/tracking/anomalies_db.json")
    print("=" * 80)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Mostrar resultados de detección")
    parser.add_argument("--year", type=int, default=2024, help="Año a mostrar")
    
    args = parser.parse_args()
    show_results(args.year)

