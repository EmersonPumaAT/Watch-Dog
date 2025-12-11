"""
Script para extraer datos de la tabla rep_GLSource filtrados por año
"""
import pandas as pd
import os
from pathlib import Path
from tqdm import tqdm
from typing import Optional
from datetime import datetime
try:
    from .connection import DatabaseConnection
except ImportError:
    from src.database.connection import DatabaseConnection


def extract_year_data(
    year: int,
    output_path: Optional[str] = None,
    batch_size: int = 10000
) -> pd.DataFrame:
    """
    Extrae datos de la tabla rep_GLSource para un año específico
    
    Args:
        year: Año a extraer (ej: 2024)
        output_path: Ruta donde guardar los datos (opcional)
        batch_size: Tamaño del lote para procesamiento
    
    Returns:
        DataFrame con los datos del año especificado
    """
    db = DatabaseConnection()
    engine = db.get_engine()
    
    config = db.config
    table_name = config['database']['table_name']
    
    if output_path is None:
        output_path = f"data/raw/rep_GLSource_{year}.parquet"
    
    # Crear directorio si no existe
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    print(f"Extrayendo datos de {table_name} para el año {year}...")
    
    # Construir query con filtro por año
    # Usar esquema dbo si no está especificado en el nombre de la tabla
    if '.' not in table_name and '[' not in table_name:
        full_table_name = f"[dbo].[{table_name}]"
    else:
        full_table_name = table_name
    
    query = f"""
    SELECT 
        [rep_GLSourceID],
        [sourceID],
        [strDescription],
        [curCredit],
        [curDebit],
        [accountNumber],
        [accountID],
        [headerAccountNumber],
        [headerAccountID],
        [headerAccountDescription],
        [strTransactionID],
        [intTransactionID],
        [dtmDate],
        [strOfficeName],
        [officeId],
        [strCode],
        [strReference],
        [companyID],
        [source],
        [jobId],
        [divisionID],
        [postedDate],
        [block]
    FROM {full_table_name}
    WHERE YEAR([dtmDate]) = {year}
    ORDER BY [dtmDate]
    """
    
    # Extraer datos en lotes
    chunks = []
    total_rows = 0
    
    try:
        for chunk in tqdm(
            pd.read_sql(query, engine, chunksize=batch_size),
            desc="Extrayendo datos"
        ):
            chunks.append(chunk)
            total_rows += len(chunk)
        
        # Combinar todos los chunks
        if chunks:
            df = pd.concat(chunks, ignore_index=True)
        else:
            print(f"⚠️  No se encontraron datos para el año {year}")
            df = pd.DataFrame()
        
        print(f"✅ Total de registros extraídos: {len(df)}")
        
        if len(df) > 0:
            # Convertir fecha a datetime si no lo está
            if 'dtmDate' in df.columns:
                df['dtmDate'] = pd.to_datetime(df['dtmDate'])
            
            # Guardar datos
            df.to_parquet(output_path, index=False)
            print(f"💾 Datos guardados en: {output_path}")
            
            # Guardar también información sobre la estructura
            schema_path = output_path.replace('.parquet', '_schema.txt')
            with open(schema_path, 'w', encoding='utf-8') as f:
                f.write(f"Estructura de la tabla rep_GLSource - Año {year}\n")
                f.write("=" * 60 + "\n")
                f.write(f"Total de columnas: {len(df.columns)}\n")
                f.write(f"Total de filas: {len(df)}\n\n")
                f.write(f"Rango de fechas: {df['dtmDate'].min()} a {df['dtmDate'].max()}\n\n")
                f.write("Columnas y tipos:\n")
                f.write("-" * 60 + "\n")
                for col, dtype in df.dtypes.items():
                    f.write(f"{col}: {dtype}\n")
                f.write("\nEstadísticas descriptivas:\n")
                f.write("-" * 60 + "\n")
                f.write(df.describe().to_string())
                f.write("\n\nPrimeras 10 filas:\n")
                f.write("-" * 60 + "\n")
                f.write(df.head(10).to_string())
            
            print(f"📄 Esquema guardado en: {schema_path}")
        
    except Exception as e:
        print(f"❌ Error al extraer datos: {str(e)}")
        raise
    
    finally:
        db.disconnect()
    
    return df


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Extraer datos de rep_GLSource por año")
    parser.add_argument(
        "--year",
        type=int,
        required=True,
        help="Año a extraer (ej: 2024)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Ruta de salida para los datos (opcional)"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=10000,
        help="Tamaño del lote para extracción"
    )
    
    args = parser.parse_args()
    
    df = extract_year_data(
        year=args.year,
        output_path=args.output,
        batch_size=args.batch_size
    )
    
    if len(df) > 0:
        print("\n📊 Resumen de datos:")
        print(df.info())
        print("\n📈 Estadísticas descriptivas:")
        print(df.describe())

