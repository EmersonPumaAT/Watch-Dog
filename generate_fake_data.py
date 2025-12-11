"""
Script para generar datos falsos de rep_GLSource para pruebas
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os


def generate_fake_data(
    year: int = 2024,
    num_records: int = 10000,
    anomaly_rate: float = 0.05,  # 5% de anomalías
    output_path: str = "data/raw/rep_GLSource_2024.parquet"
):
    """
    Genera datos falsos simulando la tabla rep_GLSource
    
    Args:
        year: Año para las fechas
        num_records: Número total de registros a generar
        anomaly_rate: Proporción de registros anómalos (0-1)
        output_path: Ruta donde guardar los datos
    """
    print(f"🔧 Generando {num_records} registros falsos para el año {year}...")
    
    np.random.seed(42)
    random.seed(42)
    
    # Crear directorio si no existe
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Generar fechas distribuidas a lo largo del año
    start_date = datetime(year, 1, 1)
    end_date = datetime(year, 12, 31)
    date_range = (end_date - start_date).days
    
    dates = [
        start_date + timedelta(days=random.randint(0, date_range))
        for _ in range(num_records)
    ]
    dates.sort()
    
    # Generar datos base
    data = {
        'rep_GLSourceID': range(1, num_records + 1),
        'sourceID': np.random.randint(1, 50, num_records),
        'strDescription': [
            f"Transacción {i} - {random.choice(['Pago', 'Cobro', 'Ajuste', 'Transferencia', 'Factura'])}"
            for i in range(num_records)
        ],
        'accountNumber': [
            f"{random.randint(1000, 9999)}-{random.randint(100, 999)}"
            for _ in range(num_records)
        ],
        'accountID': np.random.randint(1, 100, num_records),
        'headerAccountNumber': [
            f"H{random.randint(100, 999)}"
            for _ in range(num_records)
        ],
        'headerAccountID': np.random.randint(1, 20, num_records),
        'headerAccountDescription': [
            random.choice(['Cuentas por Pagar', 'Cuentas por Cobrar', 'Gastos', 'Ingresos', 'Activos'])
            for _ in range(num_records)
        ],
        'strTransactionID': [
            f"TXN-{year}-{str(i).zfill(6)}"
            for i in range(num_records)
        ],
        'intTransactionID': range(1000, 1000 + num_records),
        'dtmDate': dates,
        'strOfficeName': [
            random.choice(['Oficina Central', 'Sucursal Norte', 'Sucursal Sur', 'Oficina Este', 'Oficina Oeste'])
            for _ in range(num_records)
        ],
        'officeId': np.random.randint(1, 10, num_records),
        'strCode': [random.choice(['01', '02', '03', '04', '05']) for _ in range(num_records)],
        'strReference': [
            f"REF-{random.randint(10000, 99999)}"
            for _ in range(num_records)
        ],
        'companyID': np.random.randint(1, 5, num_records),
        'source': [
            random.choice(['MANUAL', 'AUTO', 'IMPORT', 'API'])
            for _ in range(num_records)
        ],
        'jobId': np.random.randint(1, 100, num_records),
        'divisionID': np.random.randint(1, 10, num_records),
        'postedDate': dates,
        'block': [random.choice(['A', 'B', 'C', 'D', None]) for _ in range(num_records)],
    }
    
    # Generar montos normales (promedio mensual alrededor de $200)
    # La mayoría de transacciones estarán entre $50 y $500
    monthly_base = 200
    normal_credit = np.random.normal(monthly_base * 0.6, monthly_base * 0.3, num_records)
    normal_debit = np.random.normal(monthly_base * 0.4, monthly_base * 0.2, num_records)
    
    # Asegurar valores positivos
    normal_credit = np.maximum(normal_credit, 0)
    normal_debit = np.maximum(normal_debit, 0)
    
    # Identificar cuáles serán anomalías
    num_anomalies = int(num_records * anomaly_rate)
    anomaly_indices = np.random.choice(num_records, num_anomalies, replace=False)
    
    # Crear arrays de crédito y débito
    cur_credit = normal_credit.copy()
    cur_debit = normal_debit.copy()
    
    # Insertar anomalías (picos altos)
    print(f"   📊 Generando {num_anomalies} anomalías (picos altos)...")
    for idx in anomaly_indices:
        # Crear un pico alto (10x a 100x el promedio normal)
        multiplier = np.random.uniform(10, 100)
        
        if random.random() > 0.5:
            # Anomalía en crédito
            cur_credit[idx] = monthly_base * multiplier
            cur_debit[idx] = normal_debit[idx] * 0.1  # Débito bajo para destacar
        else:
            # Anomalía en débito
            cur_debit[idx] = monthly_base * multiplier
            cur_credit[idx] = normal_credit[idx] * 0.1  # Crédito bajo para destacar
    
    # Redondear a 2 decimales
    data['curCredit'] = np.round(cur_credit, 2)
    data['curDebit'] = np.round(cur_debit, 2)
    
    # Crear DataFrame
    df = pd.DataFrame(data)
    
    # Guardar (intentar parquet, si falla usar CSV)
    try:
        df.to_parquet(output_path, index=False)
        print(f"✅ Datos guardados en: {output_path}")
    except ImportError:
        # Si no hay soporte para parquet, guardar como CSV
        csv_path = output_path.replace('.parquet', '.csv')
        df.to_csv(csv_path, index=False, encoding='utf-8-sig')
        print(f"✅ Datos guardados en: {csv_path} (formato CSV)")
        output_path = csv_path
    
    # Guardar también un CSV para fácil inspección
    csv_path = output_path.replace('.parquet', '.csv')
    if csv_path != output_path:
        df.to_csv(csv_path, index=False, encoding='utf-8-sig')
        print(f"📄 CSV guardado en: {csv_path}")
    
    # Estadísticas
    print(f"\n📊 Estadísticas de los datos generados:")
    print(f"   Total de registros: {len(df)}")
    print(f"   Rango de fechas: {df['dtmDate'].min()} a {df['dtmDate'].max()}")
    print(f"   Promedio mensual de crédito: ${df.groupby(df['dtmDate'].dt.to_period('M'))['curCredit'].mean().mean():,.2f}")
    print(f"   Promedio mensual de débito: ${df.groupby(df['dtmDate'].dt.to_period('M'))['curDebit'].mean().mean():,.2f}")
    print(f"   Crédito máximo: ${df['curCredit'].max():,.2f}")
    print(f"   Débito máximo: ${df['curDebit'].max():,.2f}")
    print(f"   Crédito mínimo: ${df['curCredit'].min():,.2f}")
    print(f"   Débito mínimo: ${df['curDebit'].min():,.2f}")
    
    # Mostrar algunas anomalías generadas
    print(f"\n🔍 Ejemplos de anomalías generadas (picos altos):")
    df['abs_amount'] = (df['curCredit'] - df['curDebit']).abs()
    top_anomalies = df.nlargest(5, 'abs_amount')
    for _, row in top_anomalies.iterrows():
        print(f"   ID {row['rep_GLSourceID']}: Crédito ${row['curCredit']:,.2f}, Débito ${row['curDebit']:,.2f}, Fecha: {row['dtmDate'].strftime('%Y-%m-%d')}")
    
    return df


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Generar datos falsos de rep_GLSource")
    parser.add_argument(
        "--year",
        type=int,
        default=2024,
        help="Año para los datos (default: 2024)"
    )
    parser.add_argument(
        "--records",
        type=int,
        default=10000,
        help="Número de registros a generar (default: 10000)"
    )
    parser.add_argument(
        "--anomaly-rate",
        type=float,
        default=0.05,
        help="Proporción de anomalías (0-1, default: 0.05 = 5%%)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Ruta de salida (opcional)"
    )
    
    args = parser.parse_args()
    
    output_path = args.output or f"data/raw/rep_GLSource_{args.year}.parquet"
    
    df = generate_fake_data(
        year=args.year,
        num_records=args.records,
        anomaly_rate=args.anomaly_rate,
        output_path=output_path
    )

