# B612 Talent Passport Analytics — AWS ETL Pipeline

Pipeline de datos que extrae el sistema operacional (OLTP) de B612, calcula 24 KPIs y el **Employment Score** de cada estudiante, y deposita los resultados como Parquet en Amazon S3.

---

## Flujo general de la información

```
PostgreSQL B612 (VPS)
         │
         │  TCP 5432 · SELECT only
         ▼
┌─────────────────────────────────────────────┐
│  EventBridge Scheduler                      │
│  cron(0 12 * * ? *)  →  12:00 UTC diario    │
└──────────────┬──────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────┐
│  Step Functions — b612-etl-pipeline         │
│                                             │
│  1. ExtractRawData (Lambda)                 │
│     └─ CheckIdempotency ──► AlreadyDone?    │
│                                    │ no     │
│  2. TransformKPIs (Glue .sync)     │        │
│                                    ▼        │
└────────────────────────────────────────────-┘
               │
       ┌───────┴────────────────────────┐
       ▼                                ▼
 S3 raw/                          S3 curated/
 CSV por tabla                    Parquet KPIs
 TTL 30 días                      permanente
```

---

## Estructura S3

```
s3://b612-talent-passport-{account-id}/
│
├── raw/                          ← Zona de aterrizaje (extracción cruda)
│   ├── users/
│   │   └── year=2026/month=06/day=26/data.csv
│   ├── coders/...
│   ├── sprints/...
│   ├── cell_assignments/...
│   ├── user_stories/...
│   ├── evaluations/...
│   ├── evaluation_scores/...
│   ├── evaluation_criteria/...
│   ├── ceremonies/...
│   ├── roses/...
│   ├── coder_roses/...
│   ├── projects/...
│   ├── backlogs/...
│   ├── clans/...
│   ├── cohorts/...
│   ├── campuses/...
│   ├── cells/...
│   ├── clan_tl/...
│   └── _control/
│       └── date=2026-06-26/.completed   ← marcador de idempotencia
│
├── curated/
│   ├── kpis/                     ← KPIs calculados (destino final)
│   │   ├── dimensions/
│   │   │   └── dim_student/exec_date=2026-06-26/
│   │   ├── technical_excellence/
│   │   │   ├── kpi_001_technical_score/exec_date=.../
│   │   │   ├── kpi_002_competency_score/exec_date=.../
│   │   │   ├── kpi_003_evaluation_consistency/exec_date=.../
│   │   │   ├── kpi_004_strength_index/exec_date=.../
│   │   │   └── kpi_005_weakness_index/exec_date=.../
│   │   ├── delivery_performance/
│   │   │   ├── kpi_006_throughput/exec_date=.../
│   │   │   ├── kpi_007_sprint_completion_rate/exec_date=.../
│   │   │   └── kpi_010_productivity_index/exec_date=.../
│   │   ├── team_collaboration/
│   │   │   ├── kpi_011_collaboration_score/exec_date=.../
│   │   │   ├── kpi_012_team_diversity_index/exec_date=.../
│   │   │   ├── kpi_013_participation_index/exec_date=.../
│   │   │   └── kpi_014_peer_recognition/exec_date=.../
│   │   ├── professional_behavior/
│   │   │   ├── kpi_016_participation_continuity/exec_date=.../
│   │   │   └── kpi_017_commitment_score/exec_date=.../
│   │   ├── achievements_recognition/
│   │   │   ├── kpi_018_019_achievement_count/exec_date=.../
│   │   │   └── kpi_020_recognition_index/exec_date=.../
│   │   ├── continuous_improvement/
│   │   │   ├── kpi_021_technical_growth_rate/exec_date=.../
│   │   │   ├── kpi_022_productivity_growth_rate/exec_date=.../
│   │   │   └── kpi_024_ci_score/exec_date=.../
│   │   └── employment_score/
│   │       └── fact_employment_score/exec_date=.../
│   │
│   └── kpi_lineage/              ← Catálogo de linaje (todos los KPIs + fuentes)
│       └── exec_date=2026-06-26/
│
├── scripts/
│   └── transform_kpis.py         ← Script Glue PySpark
│
└── spark-logs/                   ← Spark UI logs (debug)
```

### Columnas de metadatos en cada archivo KPI

Cada Parquet en `curated/kpis/` contiene las columnas propias del KPI más:

| Columna         | Ejemplo                                               |
|-----------------|-------------------------------------------------------|
| `kpi_id`        | `KPI-006`                                             |
| `kpi_name`      | `Throughput`                                          |
| `dimension`     | `Delivery Performance`                                |
| `source_tables` | `user_stories, backlogs, projects, cell_assignments`  |
| `formula`       | `AVG(done stories por sprint) por coder`              |

---

## Tablas OLTP extraídas y su rol

| Tabla                | Columnas relevantes                                         | Alimenta                          |
|----------------------|-------------------------------------------------------------|-----------------------------------|
| `users`              | id, first_name, last_name, email, status, role, campus_id  | Perfil del estudiante             |
| `coders`             | user_id, cohort_id, clan_id                                | Identificación del coder          |
| `campuses`           | id, name                                                   | Dimensión campus                  |
| `cohorts`            | id, campus_id, name                                        | Dimensión cohorte                 |
| `clans`              | id, cohort_id, name                                        | Dimensión clan                    |
| `cells`              | id, clan_id, name                                          | Dimensión célula                  |
| `clan_tl`            | clan_id, user_id, tl_type                                  | Referencia TL                     |
| `sprints`            | number, start_date, end_date, status                       | Delivery, CI, Professional Behav. |
| `cell_assignments`   | sprint_id, cell_id, coder_id, role_in_cell, status         | Collaboration, Professional Behav.|
| `projects`           | sprint_id, cell_id                                         | JOIN hacia user_stories           |
| `backlogs`           | project_id                                                 | JOIN hacia user_stories           |
| `user_stories`       | kanban_status, assignee_coder_id, estimate, priority        | Throughput, Completion Rate       |
| `ceremonies`         | project_id, ceremony_type, date, status                    | Proxy temporal para CI            |
| `evaluation_criteria`| id, name, scope, active                                    | Nombre de criterios               |
| `evaluations`        | ceremony_type, user_id, project_id, eval_type, weight      | Technical, Collaboration          |
| `evaluation_scores`  | evaluation_id, criterion_id, score (0–5)                   | Base de todos los scores          |
| `roses`              | sprint_id, cell_id                                         | Achievements                      |
| `coder_roses`        | coder_id, rose_id                                          | Achievements (conteo por coder)   |

---

## Transformaciones y limpieza aplicadas

### Extracción (Lambda)

- Solo se extraen las columnas necesarias para los KPIs (ninguna columna sensible innecesaria como `password_hash`).
- Valores `NULL` de la BD se convierten a cadena vacía `""` en el CSV para compatibilidad con Spark.
- Los datos se escriben con cabecera CSV estándar.
- **Idempotencia**: si `raw/_control/date=YYYY-MM-DD/.completed` existe, la extracción se omite completamente.

### Transformación (Glue PySpark)

#### Filtros de calidad aplicados

| Regla | Detalle |
|-------|---------|
| Solo evaluaciones finalizadas | `evaluations.ceremony_type = 'retrospective'` y `user_id IS NOT NULL` |
| Solo peer reviews válidos | `eval_type = 'peer'` |
| Solo asignaciones confirmadas | `cell_assignments.status = 'confirmed'` |
| Sprints activos | Se excluyen sprints con `status = 'cancelled'` o vacío |
| Sin fechas nulas en CI | `ceremonies.date IS NOT NULL` para ordenar evaluaciones temporalmente |
| Historias sin asignar | Se descartan (`assignee_coder_id IS NULL`) |
| Historias sin sprint | Se descartan (`sprint_id IS NULL` tras el JOIN) |

#### Normalización de scores

- Los scores de evaluación van de **0 a 5** en el OLTP.
- Se multiplican por **20** para convertirlos a escala **0–100** antes de cualquier cálculo.
- Los KPIs compuestos que mezclan métricas de diferente unidad usan **normalización min-max** a escala 0–100.

#### Tratamiento de valores nulos en el Employment Score

| Dimensión               | Si el coder no tiene datos |
|-------------------------|---------------------------|
| Technical Excellence    | `0.0` (sin evaluaciones)  |
| Delivery Performance    | `0.0` (sin historias)     |
| Team Collaboration      | `0.0` (sin peer reviews)  |
| Professional Behavior   | `50.0` (valor neutro)     |
| Achievements            | `0.0` (sin rosas)         |
| Continuous Improvement  | `50.0` (valor neutro)     |

---

## Formación de cada KPI

### DIMENSIÓN 1: Technical Excellence (peso 30%)

---

#### KPI-001 — Technical Score
**Tablas:** `evaluations`, `evaluation_scores`

```
1. Filtrar evaluations WHERE ceremony_type = 'retrospective' AND user_id IS NOT NULL
2. JOIN evaluation_scores ON evaluation_id = evaluations.id
3. score_100 = score * 20          (0-5 → 0-100)
4. technical_score = AVG(score_100) GROUP BY coder_id
```

**Columnas de salida:** `coder_id`, `technical_score`, `total_evaluations`, + metadatos KPI

---

#### KPI-002 — Competency Score
**Tablas:** `evaluations`, `evaluation_scores`, `evaluation_criteria`

```
1. Mismo filtro que KPI-001
2. JOIN evaluation_criteria ON criterion_id = evaluation_criteria.id
3. competency_score = AVG(score_100) GROUP BY coder_id, criterion_name
```

**Columnas de salida:** `coder_id`, `criterion`, `competency_score`, + metadatos KPI

---

#### KPI-003 — Evaluation Consistency
**Tablas:** `evaluations`, `evaluation_scores`

```
1. Mismo filtro que KPI-001
2. score_stddev = STDDEV(score_100) GROUP BY coder_id
3. evaluation_consistency = MAX(0, 100 - score_stddev)
   → Menor desviación = mayor consistencia
```

**Columnas de salida:** `coder_id`, `score_stddev`, `evaluation_consistency`, + metadatos KPI

---

#### KPI-004 — Technical Strength Index
**Tablas:** `evaluations`, `evaluation_scores`, `evaluation_criteria`

```
1. Calcular AVG(score_100) por coder + criterio
2. strength_index = COUNT(criterios con avg_score >= 85) GROUP BY coder_id
```

**Columnas de salida:** `coder_id`, `strength_index`, + metadatos KPI

---

#### KPI-005 — Technical Weakness Index
**Tablas:** `evaluations`, `evaluation_scores`, `evaluation_criteria`

```
1. Calcular AVG(score_100) por coder + criterio
2. weakness_index = COUNT(criterios con avg_score < 70) GROUP BY coder_id
```

**Columnas de salida:** `coder_id`, `weakness_index`, + metadatos KPI

---

### DIMENSIÓN 2: Delivery Performance (peso 20%)

---

#### KPI-006 — Throughput
**Tablas:** `user_stories`, `backlogs`, `projects`, `cell_assignments`, `sprints`

```
1. JOIN: user_stories → backlogs → projects → cell_assignments (status='confirmed')
2. Filtrar por assignee_coder_id IS NOT NULL y sprint_id IS NOT NULL
3. done_per_sprint = COUNT(kanban_status = 'done') GROUP BY coder_id, sprint_id
4. avg_throughput = AVG(done_per_sprint) GROUP BY coder_id
```

**Columnas de salida:** `coder_id`, `avg_throughput`, `total_done`, `sprints_count`, + metadatos KPI

---

#### KPI-007 — Sprint Completion Rate
**Tablas:** `user_stories`, `backlogs`, `projects`, `cell_assignments`

```
1. Mismo JOIN que KPI-006
2. completion_rate = (done / total_stories) * 100 por sprint
3. sprint_completion_rate = AVG(completion_rate) GROUP BY coder_id
```

**Columnas de salida:** `coder_id`, `sprint_completion_rate`, + metadatos KPI

---

#### KPI-008 / KPI-009 — Lead Time / Cycle Time ⚠ GAP

> **No computable** con el esquema actual. `user_stories` no tiene columnas de timestamp para los cambios de estado (`created_at`, `in_progress_at`, `done_at`).
>
> **Acción requerida:** agregar estas columnas al OLTP. Quedan documentados en `kpi_lineage` con `status = 'gap_pending'`.

---

#### KPI-010 — Productivity Index
**Tablas:** mismas que KPI-006 y KPI-007

```
1. throughput_norm = MIN-MAX normalization de avg_throughput (0-100)
2. productivity_index = 0.5 * throughput_norm + 0.5 * sprint_completion_rate
```

**Columnas de salida:** `coder_id`, `avg_throughput`, `sprint_completion_rate`, `throughput_norm`, `productivity_index`, + metadatos KPI

---

### DIMENSIÓN 3: Team Collaboration (peso 15%)

---

#### KPI-011 — Collaboration Score
**Tablas:** `evaluations`, `evaluation_scores`

```
1. Filtrar evaluations WHERE ceremony_type='retrospective' AND eval_type='peer' AND user_id IS NOT NULL
2. score_100 = score * 20
3. collaboration_score = AVG(score_100) GROUP BY user_id (coder evaluado)
```

**Columnas de salida:** `coder_id`, `collaboration_score`, `peer_reviews_received`, + metadatos KPI

---

#### KPI-012 — Team Diversity Index
**Tablas:** `cell_assignments`

```
1. Filtrar WHERE status = 'confirmed'
2. team_diversity_index = COUNT DISTINCT(cell_id) GROUP BY coder_id
```

**Columnas de salida:** `coder_id`, `team_diversity_index`, + metadatos KPI

---

#### KPI-013 — Participation Index
**Tablas:** `cell_assignments`

```
1. Filtrar WHERE status = 'confirmed'
2. participation_index = COUNT DISTINCT(sprint_id) GROUP BY coder_id
```

**Columnas de salida:** `coder_id`, `participation_index`, + metadatos KPI

---

#### KPI-014 — Peer Recognition
**Tablas:** `evaluations`, `evaluation_scores`

```
1. Mismo filtro peer que KPI-011
2. peer_recognition = COUNT(score_100 >= 80) GROUP BY coder_id
```

**Columnas de salida:** `coder_id`, `peer_recognition`, + metadatos KPI

---

### DIMENSIÓN 4: Professional Behavior (peso 10%)

---

#### KPI-015 — Performance Stability
> Derivado de KPI-003 (`evaluation_consistency`). No genera archivo propio.

---

#### KPI-016 — Participation Continuity
**Tablas:** `cell_assignments`, `sprints`

```
1. total_active_sprints = COUNT(sprints WHERE status NOT IN ('cancelled', ''))
2. sprints_active = COUNT DISTINCT(sprint_id) por coder (cell_assignments confirmados)
3. participation_continuity = (sprints_active / total_active_sprints) * 100
```

**Columnas de salida:** `coder_id`, `sprints_active`, `participation_continuity`, + metadatos KPI

---

#### KPI-017 — Commitment Score
**Tablas:** `evaluations`, `evaluation_scores`, `cell_assignments`, `sprints`

```
1. professional_behavior_score = 0.5 * evaluation_consistency  (KPI-003)
                                + 0.5 * participation_continuity (KPI-016)
```

**Columnas de salida:** `coder_id`, `professional_behavior_score`, + metadatos KPI

---

### DIMENSIÓN 5: Achievements & Recognition (peso 10%)

---

#### KPI-018/019 — Achievement & Badge Count
**Tablas:** `coder_roses`, `roses`

```
1. JOIN coder_roses → roses ON rose_id = roses.id
2. achievement_count = COUNT(*) GROUP BY coder_id
   (NULL → 0 para coders sin rosas)
```

**Columnas de salida:** `coder_id`, `achievement_count`, + metadatos KPI

---

#### KPI-020 — Recognition Index
**Tablas:** `coder_roses`, `roses`

```
1. recognition_index = MIN-MAX normalization de achievement_count (0-100)
```

**Columnas de salida:** `coder_id`, `recognition_index`, + metadatos KPI

---

### DIMENSIÓN 6: Continuous Improvement (peso 15%)

---

#### KPI-021 — Technical Growth Rate
**Tablas:** `evaluations`, `evaluation_scores`, `ceremonies`

```
1. JOIN evaluaciones peer/retro con ceremonies para obtener fecha
2. Ordenar evaluaciones por ceremonies.date ASC / DESC
3. first_score = score_100 del primer registro temporal
4. last_score  = score_100 del último registro temporal
5. technical_growth_rate = ((last_score - first_score) / first_score) * 100
```

**Columnas de salida:** `coder_id`, `first_score`, `last_score`, `technical_growth_rate`, + metadatos KPI

---

#### KPI-022 — Productivity Growth Rate
**Tablas:** `user_stories`, `backlogs`, `projects`, `cell_assignments`, `sprints`

```
1. Calcular throughput por sprint (done stories)
2. Dividir sprints en primera y segunda mitad (por sprint.number)
3. avg_first_half  = AVG(done) en primera mitad
4. avg_second_half = AVG(done) en segunda mitad
5. productivity_growth_rate = ((second - first) / first) * 100
```

**Columnas de salida:** `coder_id`, `productivity_growth_rate`, + metadatos KPI

---

#### KPI-023 — Trend Score ⚠ GAP

> Requiere al menos 3 periodos acumulados en el Data Warehouse para calcular la regresión lineal. Se activa automáticamente en ejecuciones futuras cuando el historial sea suficiente.

---

#### KPI-024 — Continuous Improvement Score
**Tablas:** todas las de KPI-021 y KPI-022

```
1. tech_growth_norm = MIN-MAX norm de technical_growth_rate (0-100)
2. prod_growth_norm = MIN-MAX norm de productivity_growth_rate (0-100)
3. continuous_improvement_score = 0.6 * tech_growth_norm + 0.4 * prod_growth_norm
   (NULL → 50.0 valor neutro)
```

**Columnas de salida:** `coder_id`, `continuous_improvement_score`, + metadatos KPI

---

### Employment Score Final

```
employment_score =
  0.30 * technical_excellence_score     (KPI-001 × 0.7 + KPI-003 × 0.3)
+ 0.20 * delivery_performance_score     (KPI-010 productivity_index)
+ 0.15 * team_collaboration_score       (KPI-011 × 0.5 + KPI-012_norm × 0.25 + KPI-013_norm × 0.25)
+ 0.10 * professional_behavior_score    (KPI-003 × 0.5 + KPI-016 × 0.5)
+ 0.10 * achievements_score             (KPI-020 recognition_index)
+ 0.15 * continuous_improvement_score   (KPI-024)
```

| Rango | Nivel              |
|-------|--------------------|
| 90–100 | Excellent         |
| 80–89  | Highly Employable |
| 70–79  | Employable        |
| 60–69  | Developing        |
| 0–59   | Needs Improvement |

**Columnas de salida del fact_employment_score:**
`coder_id`, `first_name`, `last_name`, `email`, `cohort_name`, `campus_name`,
`d_technical`, `d_delivery`, `d_collab`, `d_professional`, `d_achievement`, `d_ci`,
`employment_score`, `employability_level`,
`kpi_id`, `kpi_name`, `dimension`, `source_tables`, `formula`

---

## Catálogo de Linaje (kpi_lineage)

El archivo `curated/kpi_lineage/exec_date=YYYY-MM-DD/` contiene una fila por cada KPI:

| Columna         | Descripción                                    |
|-----------------|------------------------------------------------|
| `kpi_id`        | Identificador oficial (KPI-001 … ES-001)       |
| `kpi_name`      | Nombre del indicador                           |
| `dimension`     | Dimensión del Employment Score                 |
| `source_tables` | Tablas OLTP de origen (linaje completo)        |
| `formula`       | Descripción de la transformación aplicada      |
| `exec_date`     | Fecha de la ejecución que lo generó            |
| `status`        | `computed` o `gap_pending`                     |

Consulta rápida con pandas:

```python
import pandas as pd

lineage = pd.read_parquet(
    "s3://b612-talent-passport-{account}/curated/kpi_lineage/exec_date=2026-06-26/"
)
print(lineage[["kpi_id", "kpi_name", "source_tables", "status"]])
```

---

## Idempotencia

El pipeline garantiza que ejecutarse múltiples veces el mismo día produce el mismo resultado:

1. **Lambda** verifica si `raw/_control/date=YYYY-MM-DD/.completed` existe en S3.
2. Si existe → retorna `status: skipped` → Step Functions va a `AlreadyProcessedToday` (Succeed).
3. Si no existe → extrae todas las tablas → marca el control al finalizar.
4. **Glue** usa `write.mode("overwrite")` en todas las particiones → re-ejecutar sobreescribe de forma segura.

---

## Gaps conocidos

| KPI | Motivo | Acción requerida en el OLTP |
|-----|--------|-----------------------------|
| KPI-008 Lead Time  | `user_stories` sin `created_at` / `done_at`     | Agregar columnas de timestamp de estado |
| KPI-009 Cycle Time | `user_stories` sin `in_progress_at` / `done_at` | Agregar columnas de timestamp de estado |
| KPI-023 Trend Score | Requiere ≥ 3 periodos en el DW                 | Se activa automáticamente con el tiempo |

---

*Proyecto: Talent Passport Analytics · Autor: Equipo de Datos B612 · Junio 2026*
