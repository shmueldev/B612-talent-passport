# ⬡ B612 Talent Passport Analytics

> Pipeline de datos en AWS que transforma la actividad de los coders de B612 en KPIs de empleabilidad listos para dashboards y match con vacantes.

[![AWS](https://img.shields.io/badge/AWS-S3%20%7C%20Lambda%20%7C%20Glue%20%7C%20Step%20Functions-FF9900?logo=amazonaws)](https://aws.amazon.com)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python)](https://python.org)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-412991?logo=openai)](https://openai.com)
[![License](https://img.shields.io/badge/License-Internal-334155)]()

---

## ¿Qué es esto?

**B612** es una plataforma Scrum + gamificación para desarrolladores en formación (Riwi). Este repositorio contiene el sistema de Analytics construido sobre ella: extrae datos del OLTP de B612, calcula **24 KPIs de empleabilidad** agrupados en 6 dimensiones, y los entrega en S3 como Parquet listos para dashboards o sistemas de match laboral.

---

## Arquitectura del Pipeline

```mermaid
flowchart TD
    A([⏰ EventBridge Scheduler\n12:00 UTC diario]) --> B

    B([🔄 Step Functions\nOrquestador]) --> C

    C{📋 Idempotencia\n¿Ya corrió hoy?}
    C -- Sí --> D([⏭ Skip\nalreadyRan])
    C -- No --> E

    E([λ Lambda\nextract.py]) -->|pg8000| F

    F[(🗄 PostgreSQL\nB612 VPS\n17 tablas)] -->|CSV| G

    G([🪣 S3 raw/\nexec_date=YYYY-MM-DD]) --> H

    H([⚡ AWS Glue Job\ntransform_kpis.py\nPySpark 4.0]) -->|24 KPIs + lineage| I

    I([🪣 S3 curated/\nParquet por KPI\nexec_date=YYYY-MM-DD]) --> J

    J([🐍 dashboard_generator.py\nLocal / AWS Lambda]) -->|análisis| K
    J -->|HTML standalone| L

    K([🤖 OpenAI\nGPT-4o-mini\nInsights IA])
    L([📊 b612_dashboard.html\nChart.js + Filtros + PDF])

    style A fill:#1e293b,color:#f59e0b,stroke:#334155
    style B fill:#1e293b,color:#818cf8,stroke:#334155
    style C fill:#273549,color:#f1f5f9,stroke:#6366f1
    style D fill:#1e293b,color:#64748b,stroke:#334155
    style E fill:#1e293b,color:#22c55e,stroke:#334155
    style F fill:#1e293b,color:#818cf8,stroke:#334155
    style G fill:#1e293b,color:#f59e0b,stroke:#334155
    style H fill:#1e293b,color:#6366f1,stroke:#334155
    style I fill:#1e293b,color:#f59e0b,stroke:#334155
    style J fill:#1e293b,color:#22c55e,stroke:#334155
    style K fill:#1e293b,color:#a78bfa,stroke:#334155
    style L fill:#1e293b,color:#22c55e,stroke:#334155
```

---

## Vista Previa del Dashboard

![Dashboard Preview](docs/img/dashboard_preview.svg)

El dashboard es un **HTML standalone** (sin servidor) generado por `dashboard_generator.py`. Incluye:

- 🏆 **Ranking de empleabilidad** — todos los coders ordenados por Employment Score, coloreados por tier
- 🎯 **Radar chart por estudiante** — perfil de 6 dimensiones, se actualiza al seleccionar en tabla
- 🏢 **Ranking por célula** — score promedio de cada equipo
- 📊 **Distribución de scores** — histograma con bins de 10 puntos
- 💡 **Insights IA** — análisis generado por GPT-4o-mini: fortalezas, áreas de mejora, top performers
- **Filtros dinámicos** — por célula, score mínimo, tier y búsqueda libre
- **Exportación a PDF** — con `window.print()` y CSS optimizado para impresión

---

## Estructura del Repositorio

```
b612-talent-passport/
│
├── aws-pipeline/                      # ETL pipeline en AWS
│   ├── deploy.sh                      # Script de despliegue (1 comando)
│   ├── lambda/
│   │   ├── extract.py                 # Lambda: extrae 17 tablas del OLTP → S3 CSV
│   │   └── requirements.txt           # pg8000, scramp
│   ├── glue/
│   │   └── transform_kpis.py          # Glue PySpark: calcula 24 KPIs → S3 Parquet
│   ├── README.md                      # Documentación del pipeline (flujo, KPIs, S3 tree)
│   ├── Deployment_Guide_B612.docx     # Guía de despliegue paso a paso
│   └── por-que-no-consultar-el-oltp.md  # Justificación arquitectónica OLAP vs OLTP
│
├── dashboard/                         # Dashboard generator
│   ├── dashboard_generator.py         # Script Python: S3 → OpenAI → HTML
│   ├── requirements.txt               # boto3, pandas, pyarrow, s3fs, openai
│   ├── README.md                      # Documentación del dashboard
│   └── Dashboard_Deployment_Guide.docx  # Guía de despliegue del dashboard
│
├── analisis-b-612/                    # Documentación analítica del proyecto
│   ├── 01_Project_Charter.md
│   ├── 02_Business_Understanding.md
│   ├── 03_Stakeholder_Analysis.md
│   ├── 04_Current_System_Analysis_(OLTP_Assessment).md
│   ├── 05_Problem_Statement.md
│   ├── 06_Business_Requirements_Specification_(BRS).md
│   ├── 07_Analytical_Requirements_Specification_(ARS).md
│   ├── 08_KPI_Catalog.md              # 24 KPIs con fórmulas y fuentes
│   ├── 09_Business_Rules_Catalog.md
│   ├── 10_Analytical_Solution_Blueprint.md
│   └── 11_Project_Roadmap.md
│
├── docs/
│   └── img/
│       └── dashboard_preview.svg      # Vista previa del dashboard
│
├── context.txt                        # Contexto completo para herramientas de IA
└── README.md                          # Este archivo
```

---

## Los 24 KPIs — 6 Dimensiones

| # | KPI | Dimensión | Peso en Employment Score |
|---|-----|-----------|--------------------------|
| KPI-001 | Technical Score | Excelencia Técnica | 30% |
| KPI-002 | Retrospective Score | Excelencia Técnica | 30% |
| KPI-003 | Code Review Participation | Excelencia Técnica | 30% |
| KPI-004 | Acceptance Rate | Excelencia Técnica | 30% |
| KPI-005 | Story Completion Rate | Desempeño en Entrega | 20% |
| KPI-006 | Sprint Velocity | Desempeño en Entrega | 20% |
| KPI-007 | Commitment Reliability | Desempeño en Entrega | 20% |
| KPI-008 | Lead Time *(gap — sin timestamps)* | Desempeño en Entrega | 20% |
| KPI-009 | Cycle Time *(gap — sin timestamps)* | Desempeño en Entrega | 20% |
| KPI-010 | Peer Review Score | Colaboración de Equipo | 15% |
| KPI-011 | Team Participation Rate | Colaboración de Equipo | 15% |
| KPI-012 | Mentoring Activity | Colaboración de Equipo | 15% |
| KPI-013 | Collaboration Score | Colaboración de Equipo | 15% |
| KPI-014 | Attendance Rate | Comportamiento Profesional | 10% |
| KPI-015 | Punctuality Rate | Comportamiento Profesional | 10% |
| KPI-016 | Commitment Fulfillment | Comportamiento Profesional | 10% |
| KPI-017 | Professional Behavior Score | Comportamiento Profesional | 10% |
| KPI-018 | Roses Received | Logros y Reconocimientos | 10% |
| KPI-019 | Badges Earned | Logros y Reconocimientos | 10% |
| KPI-020 | Medals Count | Logros y Reconocimientos | 10% |
| KPI-021 | Recognition Score | Logros y Reconocimientos | 10% |
| KPI-022 | Self-Assessment Score | Mejora Continua | 15% |
| KPI-023 | Trend Score *(gap — necesita ≥3 períodos)* | Mejora Continua | 15% |
| KPI-024 | Learning Velocity | Mejora Continua | 15% |

### Employment Score (composite)

```
Employment Score = (dim_technical × 0.30) + (dim_delivery × 0.20)
                + (dim_collaboration × 0.15) + (dim_professional × 0.10)
                + (dim_achievements × 0.10) + (dim_continuous × 0.15)
```

Escala 0–100. Todos los KPIs normalizados con min-max antes de ponderar.

**Tiers:** Alto ≥ 75 · Medio 50–74 · Bajo < 50

---

## Quickstart

### 1. Desplegar el pipeline ETL en AWS

```bash
# Requisitos: AWS CLI configurado, jq instalado
cd aws-pipeline/

# Editar credenciales de la BD en deploy.sh
vim deploy.sh   # DB_HOST, DB_NAME, DB_USER, DB_PASS

# Desplegar todo en un comando (~5 minutos)
chmod +x deploy.sh && ./deploy.sh
```

El script crea en orden: S3 bucket → Secrets Manager → IAM → Lambda Layer → Lambda → Glue Job → Step Functions → EventBridge Scheduler.

### 2. Verificar ejecución

```bash
# Trigger manual del pipeline
aws stepfunctions start-execution \
  --state-machine-arn arn:aws:states:us-east-1:$(aws sts get-caller-identity --query Account --output text):stateMachine:b612-etl-pipeline \
  --input "{\"execution_date\": \"$(date +%Y-%m-%d)\"}"

# Ver KPIs generados en S3
aws s3 ls s3://b612-data-lake/curated/employment/employment_score/ --recursive
```

### 3. Generar el dashboard

```bash
cd dashboard/
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export OPENAI_API_KEY="sk-..."
python dashboard_generator.py   # genera b612_dashboard.html
open b612_dashboard.html        # abre en el navegador
```

---

## Stack Técnico

| Componente | Tecnología |
|------------|------------|
| Orquestación | AWS Step Functions + EventBridge Scheduler |
| Extracción | AWS Lambda (Python 3.12) + pg8000 |
| Almacenamiento raw | S3 CSV particionado por `exec_date` |
| Transformación | AWS Glue 4.0 (PySpark) |
| Almacenamiento curated | S3 Parquet con lineage embebido |
| Dashboard | Python + pandas + s3fs + OpenAI API |
| Visualización | HTML/CSS/JS + Chart.js (standalone) |
| BD fuente | PostgreSQL (VPS B612, 24 tablas) |

---

## Costos Estimados

| Servicio | Estimado / mes |
|----------|----------------|
| S3 (storage + requests) | ~$0.10 |
| Lambda (30 ejecuciones/mes) | ~$0.01 |
| Glue Job (~5 min/día) | ~$1.54 |
| Step Functions | ~$0.21 |
| OpenAI GPT-4o-mini (dashboard) | ~$0.06 |
| **Total** | **~$1.92/mes** |

---

## Documentación

| Documento | Descripción |
|-----------|-------------|
| [aws-pipeline/README.md](aws-pipeline/README.md) | Flujo del pipeline, S3 tree, fórmulas completas de los 24 KPIs, reglas de limpieza |
| [aws-pipeline/Deployment_Guide_B612.docx](aws-pipeline/Deployment_Guide_B612.docx) | Guía de despliegue del ETL (prerequisitos, comandos, troubleshooting) |
| [aws-pipeline/por-que-no-consultar-el-oltp.md](aws-pipeline/por-que-no-consultar-el-oltp.md) | Justificación arquitectónica: por qué OLAP en lugar de queries directas al OLTP |
| [dashboard/README.md](dashboard/README.md) | Secciones del dashboard, filtros, exportación PDF, troubleshooting |
| [dashboard/Dashboard_Deployment_Guide.docx](dashboard/Dashboard_Deployment_Guide.docx) | Guía de instalación y ejecución del dashboard generator |
| [analisis-b-612/08_KPI_Catalog.md](analisis-b-612/08_KPI_Catalog.md) | Catálogo completo de los 24 KPIs con fórmulas, fuentes y reglas de negocio |
| [context.txt](context.txt) | Contexto completo del proyecto para otras herramientas de IA |

---

## Gaps conocidos

| KPI | Motivo del gap | Estado |
|-----|----------------|--------|
| KPI-008 Lead Time | `user_stories` sin timestamps de cambio de estado | `gap_pending` |
| KPI-009 Cycle Time | Mismo motivo que Lead Time | `gap_pending` |
| KPI-023 Trend Score | Requiere ≥ 3 períodos históricos de datos | `gap_pending` |

---

*Talent Passport Analytics · Equipo de Datos B612 · Junio 2026*
