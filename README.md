# WDog - Sistema de Detección de Anomalías en rep_GLSource

Sistema para detectar picos altos y anomalías en la tabla `rep_GLSource` usando Isolation Forest, con sistema de alertas configurable y tracking de registros.

## Características

- 🔍 Detección de anomalías usando Isolation Forest
- 📊 Análisis de patrones mensuales y promedios
- 🚨 Sistema de alertas configurable con umbrales
- 📝 Tracking completo de registros anómalos
- 👥 Alertas a usuarios específicos
- 🎛️ Configuración flexible de umbrales de detección

## Estructura del Proyecto

```
WDog/
├── data/              # Datos extraídos y procesados
│   ├── raw/           # Datos crudos de la BD
│   ├── processed/     # Datos preprocesados
│   └── anomalies/     # Registros anómalos detectados
├── models/            # Modelos entrenados guardados
├── config/            # Archivos de configuración
│   ├── database.yaml  # Configuración de BD
│   └── detection.yaml # Configuración de detección
├── src/
│   ├── database/      # Conexión y extracción de datos
│   ├── preprocessing/ # Preprocesamiento y análisis
│   ├── detection/     # Detección de anomalías
│   ├── alerts/        # Sistema de alertas
│   └── tracking/      # Tracking de registros
└── api/               # API REST para gestión
```

## Instalación

```bash
pip install -r requirements.txt
```

## Configuración

1. Copia `.env.example` a `.env` y completa tus credenciales de base de datos
2. Ajusta `config/database.yaml` según tu entorno
3. Configura los umbrales en `config/detection.yaml`

## Uso

### Extraer datos
```bash
python src/database/extract_data.py --year 2024
```

### Entrenar modelo y detectar anomalías
```bash
python src/detection/detect_anomalies.py --year 2024 --threshold 0.15
```

### Iniciar API para gestión
```bash
python api/app.py
```

## Estructura de la Tabla rep_GLSource

La tabla contiene información financiera con campos de crédito (`curCredit`), débito (`curDebit`), fechas (`dtmDate`), cuentas contables y referencias de transacciones.

