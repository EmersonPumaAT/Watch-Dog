# Verificación: Lectura de la Tabla rep_GLSource

## ✅ Confirmación

Sí, el sistema **SÍ lee datos directamente de la tabla `rep_GLSource`** que proporcionaste.

### Estructura de la Tabla Leída

El código está configurado para leer exactamente la estructura que me diste:

```sql
CREATE TABLE [dbo].[rep_GLSource](
    [rep_GLSourceID] [bigint] IDENTITY(1,1) NOT NULL,
    [sourceID] [int] NULL,
    [strDescription] [nvarchar](2000) NULL,
    [curCredit] [decimal](38, 2) NULL,
    [curDebit] [decimal](38, 2] NULL,
    [accountNumber] [varchar](20) NULL,
    [accountID] [int] NULL,
    [headerAccountNumber] [varchar](20] NULL,
    [headerAccountID] [int] NULL,
    [headerAccountDescription] [varchar](200] NULL,
    [strTransactionID] [nvarchar](100] NULL,
    [intTransactionID] [int] NULL,
    [dtmDate] [datetime] NULL,
    [strOfficeName] [varchar](100] NULL,
    [officeId] [int] NULL,
    [strCode] [varchar](2] NULL,
    [strReference] [varchar](202] NULL,
    [companyID] [int] NULL,
    [source] [varchar](20] NULL,
    [jobId] [int] NULL,
    [divisionID] [int] NULL,
    [postedDate] [datetime] NULL,
    [block] [varchar](50] NULL,
)
```

### Query SQL Utilizada

El script `src/database/extract_data.py` ejecuta esta query:

```sql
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
FROM [dbo].[rep_GLSource]
WHERE YEAR([dtmDate]) = {año}
ORDER BY [dtmDate]
```

### Configuración

La tabla está configurada en `config/database.yaml`:

```yaml
database:
  table_name: "[dbo].[rep_GLSource]"
```

### Campos Utilizados para Detección

El sistema analiza específicamente estos campos para detectar anomalías:

- **curCredit** - Montos de crédito (para detectar picos altos)
- **curDebit** - Montos de débito (para detectar picos altos)
- **accountID** - ID de cuenta (para análisis por cuenta)
- **officeId** - ID de oficina (para análisis por oficina)
- **dtmDate** - Fecha (para agrupación mensual y análisis temporal)

### Cómo Funciona

1. **Extracción**: Lee directamente de `[dbo].[rep_GLSource]` filtrando por año
2. **Preprocesamiento**: Calcula promedios mensuales usando `dtmDate`
3. **Detección**: Identifica registros donde `curCredit` o `curDebit` desvían significativamente del promedio mensual
4. **Tracking**: Guarda el `rep_GLSourceID` y todos los datos del registro anómalo

### Ejemplo Real

Si en tu tabla tienes:
- Promedio mensual de enero 2024: $200
- Un registro con `curCredit = $20,000` el 15 de enero

El sistema detectará este registro como anomalía porque:
- Desviación = (20,000 - 200) / 200 * 100 = 9,900%
- Score de anomalía bajo (más anómalo)
- Se guardará con su `rep_GLSourceID` para tracking

### Para Probar con Datos Reales

```bash
# 1. Configura tus credenciales en config/database.yaml
# 2. Ejecuta la extracción
python3 src/database/extract_data.py --year 2024

# 3. El sistema leerá directamente de tu tabla rep_GLSource
```

### Nota Importante

- El sistema lee **directamente de la base de datos**, no de archivos intermedios
- Los datos falsos (`generate_fake_data.py`) son solo para pruebas
- Cuando uses datos reales, se conectará a tu SQL Server y leerá de `rep_GLSource`

