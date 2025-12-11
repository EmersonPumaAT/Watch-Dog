# Guía Rápida de Inicio - WDog

## Configuración Inicial

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2. Configurar conexión a base de datos

Edita `config/database.yaml` con tus credenciales:

```yaml
database:
  type: "sqlserver"
  host: "tu_servidor"
  port: 1433
  database: "tu_base_de_datos"
  username: "tu_usuario"
  password: "tu_contraseña"
  driver: "ODBC Driver 17 for SQL Server"
```

O crea un archivo `.env`:

```bash
DATABASE_HOST=tu_servidor
DATABASE_PORT=1433
DATABASE_NAME=tu_base_de_datos
DATABASE_USER=tu_usuario
DATABASE_PASSWORD=tu_contraseña
```

### 3. Configurar usuarios para alertas

Edita `config/detection.yaml` y ajusta la sección `alert_users`:

```yaml
alert_users:
  - email: "tu_email@example.com"
    name: "Tu Nombre"
```

## Uso Básico

### Opción 1: Script de ejemplo completo

```bash
python example_usage.py
```

### Opción 2: Pasos individuales

#### 1. Extraer datos de un año específico

```bash
python src/database/extract_data.py --year 2024
```

#### 2. Detectar anomalías

```bash
python src/detection/detect_anomalies.py --year 2024 --threshold 0.15
```

Parámetros:
- `--year`: Año a analizar (requerido)
- `--threshold`: Umbral de alerta entre 0 y 1 (opcional, más bajo = más sensible)
- `--data-path`: Ruta a datos ya extraídos (opcional)
- `--skip-extraction`: Usar datos existentes sin extraer de nuevo

#### 3. Iniciar API para gestión

```bash
python api/app.py
```

La API estará disponible en `http://localhost:5000`

## Ajustar Umbral de Detección

El umbral determina qué tan sensible es la detección:
- **Valores más bajos (0.05-0.10)**: Más sensible, detecta más anomalías
- **Valores medios (0.15-0.25)**: Balanceado
- **Valores más altos (0.30+)**: Menos sensible, solo anomalías muy extremas

### Método 1: Editar configuración

Edita `config/detection.yaml`:

```yaml
detection:
  alert_threshold: 0.15  # Cambia este valor
```

### Método 2: Vía línea de comandos

```bash
python src/detection/detect_anomalies.py --year 2024 --threshold 0.10
```

### Método 3: Vía API

```bash
curl -X PUT http://localhost:5000/api/config/threshold \
  -H "Content-Type: application/json" \
  -d '{"threshold": 0.10}'
```

## Consultar Resultados

### Archivos generados

- `data/raw/rep_GLSource_YYYY.parquet` - Datos extraídos
- `data/anomalies/anomalies_YYYY.parquet` - Anomalías detectadas
- `data/anomalies/anomalies_YYYY.csv` - Reporte CSV
- `data/tracking/anomalies_db.json` - Base de datos de tracking
- `models/anomaly_detector_YYYY.pkl` - Modelo entrenado

### Vía API

```bash
# Obtener todas las anomalías
curl http://localhost:5000/api/anomalies?year=2024

# Obtener una anomalía específica
curl http://localhost:5000/api/anomalies/ANOM-2024-12345-20240101120000

# Obtener estadísticas
curl http://localhost:5000/api/anomalies/stats?year=2024

# Exportar a CSV
curl http://localhost:5000/api/anomalies/export?year=2024
```

## Ejemplo de Flujo Completo

```bash
# 1. Extraer datos
python src/database/extract_data.py --year 2024

# 2. Detectar anomalías con umbral inicial
python src/detection/detect_anomalies.py --year 2024 --threshold 0.20

# 3. Si detecta demasiadas anomalías, aumentar umbral
python src/detection/detect_anomalies.py --year 2024 --threshold 0.25

# 4. Si detecta muy pocas, disminuir umbral
python src/detection/detect_anomalies.py --year 2024 --threshold 0.10

# 5. Iniciar API para revisar resultados
python api/app.py
```

## Solución de Problemas

### Error de conexión a base de datos

- Verifica que el driver ODBC esté instalado
- Confirma las credenciales en `config/database.yaml` o `.env`
- Prueba la conexión manualmente

### No se detectan anomalías

- Reduce el umbral (`--threshold 0.05`)
- Verifica que haya suficientes datos
- Revisa que los campos en `config/detection.yaml` existan en la tabla

### Demasiadas anomalías detectadas

- Aumenta el umbral (`--threshold 0.30`)
- Ajusta el parámetro `contamination` en `config/detection.yaml`

## Próximos Pasos

1. Integrar sistema de alertas por email/Slack
2. Crear dashboard de visualización
3. Programar ejecución automática (cron/scheduler)
4. Ajustar características del modelo según tus necesidades

