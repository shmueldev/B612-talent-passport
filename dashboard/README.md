# B612 Talent Passport — Dashboard Generator

Script Python que lee los KPIs de empleabilidad desde S3, genera análisis con OpenAI GPT y produce un dashboard HTML interactivo standalone.

---

## Flujo de datos

```
S3 curated/employment/employment_score/exec_date=YYYY-MM-DD/
S3 raw/coders/exec_date=YYYY-MM-DD/
S3 raw/users/exec_date=YYYY-MM-DD/
S3 raw/clans/exec_date=YYYY-MM-DD/
        │
        ▼
dashboard_generator.py
        │
        ├── pandas + pyarrow → merge y procesamiento
        ├── OpenAI GPT-4o-mini → insights en HTML
        │
        ▼
b612_dashboard.html   ← archivo standalone, abre en cualquier navegador
```

El script no requiere servidor. Todo el estado (datos, filtros, gráficas) vive en el HTML generado.

---

## Prerrequisitos

| Requisito | Detalle |
|-----------|---------|
| Python | 3.10 o superior |
| AWS credentials | `aws configure` o variables `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` |
| IAM permissions | `s3:GetObject`, `s3:ListBucket` sobre el bucket `b612-data-lake` |
| OpenAI API Key | Variable de entorno `OPENAI_API_KEY` |
| Pipeline ETL corrido | Al menos una ejecución de `deploy.sh` y Step Functions exitosa |

---

## Instalación

```bash
cd dashboard/
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**requirements.txt**
```
boto3>=1.34.0
pandas>=2.1.0
pyarrow>=14.0.0
s3fs>=2024.1.0
openai>=1.30.0
```

---

## Configuración

### Variables de entorno

```bash
export OPENAI_API_KEY="sk-..."          # Requerido para insights de IA
export AWS_DEFAULT_REGION="us-east-1"   # Opcional si ya está en aws configure
```

### Bucket y paths (editar en dashboard_generator.py si cambian)

```python
BUCKET   = "b612-data-lake"     # Nombre del bucket S3
REGION   = "us-east-1"
CURATED  = "curated"
RAW      = "raw"
```

---

## Uso

```bash
# Última partición disponible (recomendado)
python dashboard_generator.py

# Fecha específica
python dashboard_generator.py --exec-date 2025-06-15

# Nombre de archivo de salida personalizado
python dashboard_generator.py --output reporte_junio.html

# Sin llamada a OpenAI (pruebas o sin API key)
python dashboard_generator.py --no-ai

# Combinado
python dashboard_generator.py --exec-date 2025-06-15 --output dashboard_junio.html --no-ai
```

El archivo HTML generado se abre directamente en el navegador:

```bash
# macOS
open b612_dashboard.html

# Linux
xdg-open b612_dashboard.html

# Windows
start b612_dashboard.html
```

---

## Dashboard — Secciones

### Summary Cards
Seis métricas de resumen actualizadas en tiempo real al aplicar filtros:

| Card | Descripción |
|------|-------------|
| Total Estudiantes | Coders visibles con el filtro actual |
| Score Promedio | Promedio del Employment Score del grupo filtrado |
| Top Performer | Nombre y score del estudiante #1 |
| Célula Líder | Célula con mayor score promedio |
| Tier Alto | Cantidad de coders con score ≥ 75 |
| Tier Bajo | Cantidad de coders con score < 50 |

### Gráficas

| Gráfica | Descripción |
|---------|-------------|
| Ranking de Empleabilidad | Barra horizontal, todos los estudiantes ordenados por score. Click en una barra → actualiza el radar |
| Perfil por Dimensiones | Radar/spider de 6 dimensiones del estudiante seleccionado |
| Ranking por Célula | Score promedio por célula (bar chart, color por tier) |
| Distribución de Scores | Histograma en bins de 10 puntos (rojo < 50, ámbar 50-79, verde ≥ 80) |

### Filtros (sidebar)

| Filtro | Función |
|--------|---------|
| Célula | Filtra por célula específica |
| Score mínimo | Slider 0-100, excluye coders por debajo del umbral |
| Tier | Alto / Medio / Bajo |
| Búsqueda | Texto libre sobre nombre o célula |

Todos los filtros aplican simultáneamente y actualizan todas las gráficas y la tabla en tiempo real. Botón "Resetear filtros" vuelve al estado inicial.

### Tabla detallada

- Columnas: Rank, Nombre, Célula, Employment Score, Tier, y las 6 dimensiones
- Click en encabezado de columna → ordena ascendente/descendente
- Click en fila → selecciona el estudiante y actualiza el radar chart
- Barra de progreso visual por dimensión con el color de esa dimensión

### Insights IA (OpenAI)

El system prompt instruye a GPT-4o-mini a actuar como analista de talento de B612. El modelo recibe un resumen JSON del grupo (top 3, bottom 3, promedios por dimensión, ranking de células) y genera en HTML:

1. Resumen ejecutivo del grupo
2. Fortalezas identificadas
3. Áreas de mejora prioritarias
4. Reconocimiento a top 3 performers
5. Una recomendación concreta

---

## Estructura de datos consumidos desde S3

### curated/employment/employment_score/

Columnas principales del Parquet:

| Columna | Tipo | Descripción |
|---------|------|-------------|
| coder_id | int | ID del coder en OLTP |
| employment_score | float | Score compuesto 0-100 |
| dim_technical | float | Excelencia Técnica (peso 30%) |
| dim_delivery | float | Desempeño en Entrega (peso 20%) |
| dim_collaboration | float | Colaboración de Equipo (peso 15%) |
| dim_professional | float | Comportamiento Profesional (peso 10%) |
| dim_achievements | float | Logros y Reconocimientos (peso 10%) |
| dim_continuous | float | Mejora Continua (peso 15%) |

### raw/coders/ y raw/users/

Usados para enriquecer con nombre, email y célula del coder. Si no están disponibles, el dashboard usa `"Coder #<id>"` como nombre y `"Sin célula"`.

---

## Tiers de empleabilidad

| Tier | Rango | Color |
|------|-------|-------|
| Alto | ≥ 75 | Verde |
| Medio | 50 – 74 | Ámbar |
| Bajo | < 50 | Rojo |

---

## Exportación a PDF

El botón **⬇ Descargar PDF** llama a `window.print()`. El CSS `@media print` oculta automáticamente el sidebar de filtros, los botones y el campo de búsqueda, dejando solo las gráficas, la tabla y los insights. Para mejor resultado usar **Chrome → Imprimir → Guardar como PDF** con orientación horizontal y márgenes mínimos.

---

## Troubleshooting

| Error | Causa probable | Solución |
|-------|----------------|----------|
| `No se encontraron particiones en S3` | El pipeline ETL no ha corrido | Ejecutar `deploy.sh` y disparar Step Functions manualmente |
| `OPENAI_API_KEY no configurada` | Variable de entorno ausente | `export OPENAI_API_KEY=sk-...` o usar `--no-ai` |
| `NoCredentialsError` | AWS credentials no configuradas | `aws configure` o exportar variables de entorno |
| `ModuleNotFoundError` | Dependencias no instaladas | `pip install -r requirements.txt` |
| `Sin datos en employment_score` | Glue job falló o la fecha no existe | Revisar CloudWatch Logs del Glue Job |
| Dashboard en blanco (HTML abre pero sin datos) | Problema con el JSON embebido | Revisar consola del navegador (F12) |

---

## Despliegue futuro en AWS

Para correr el generador automáticamente después del pipeline ETL:

**Opción A — Lambda**
Empaquetar `dashboard_generator.py` + dependencias en una Lambda Layer, agregar un step al Step Function que invoque la Lambda tras el Glue Job exitoso. La Lambda sube el HTML generado a S3 y opcionalmente invalida una distribución CloudFront.

**Opción B — Glue Python Shell**
Agregar un job Python Shell en Glue que corra `dashboard_generator.py`. Más simple que Lambda para scripts con dependencias pesadas como pandas.

**Opción C — EC2 / ECS (cron)**
Cron job en EC2 o tarea ECS Scheduled que corra el script diariamente tras el horario del pipeline (12:10 UTC).

---

## Archivos del componente

```
dashboard/
├── dashboard_generator.py   # Script principal (1041 líneas)
├── requirements.txt         # Dependencias Python
└── README.md                # Este archivo
```

---

*Talent Passport Analytics · Equipo de Datos B612 · Junio 2026*
