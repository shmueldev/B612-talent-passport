# KPI Catalog

**Proyecto:** Talent Passport Analytics
**Documento:** KPI Catalog
**Versión:** 1.1
**Estado:** Aprobado para Desarrollo
**Metodología:** CRISP-DM + Data Engineering Lifecycle
**Autor:** Mateo Rico
**Fecha:** Junio 2026

---

# Historial de Versiones

| Versión | Fecha      | Descripción                                                                                   |
| ------- | ---------- | --------------------------------------------------------------------------------------------- |
| 1.0     | Junio 2026 | Catálogo inicial de KPIs.                                                                     |
| 1.1     | Junio 2026 | Actualización del modelo de empleabilidad reemplazando Leadership por Continuous Improvement. |

---

# 1. Propósito

Este documento define el catálogo oficial de indicadores (KPIs) utilizados en **Talent Passport Analytics**.

Cada KPI cuenta con:

* definición funcional
* objetivo
* fórmula
* granularidad
* frecuencia de actualización
* fuente de datos
* responsable
* visualizaciones sugeridas

Este documento constituye la referencia oficial para el proceso ETL, el Data Warehouse y el modelo semántico de Power BI.

---

# 2. Clasificación de KPIs

Los indicadores se agrupan en seis dominios analíticos.

| Dominio                    | Cantidad |
| -------------------------- | -------: |
| Technical Excellence       |        5 |
| Delivery Performance       |        5 |
| Team Collaboration         |        4 |
| Professional Behavior      |        3 |
| Achievements & Recognition |        3 |
| Continuous Improvement     |        4 |

Total KPIs: **24**

---

# 3. Technical Excellence

---

## KPI-001 Technical Score

### Objetivo

Medir el desempeño técnico global del estudiante.

### Fórmula

Promedio ponderado de todas las evaluaciones técnicas.

### Unidad

0–100

### Granularidad

Estudiante

### Frecuencia

Diaria

### Fuente

Evaluations

### Responsable

Academic Team

---

## KPI-002 Competency Score

Promedio por competencia.

Ejemplos

* Backend
* Frontend
* Bases de Datos
* Cloud
* DevOps

---

## KPI-003 Evaluation Consistency

Desviación estándar del desempeño técnico.

Entre menor variación:

Mayor consistencia.

---

## KPI-004 Technical Strength Index

Número de competencias donde el estudiante obtiene

≥ 85

---

## KPI-005 Technical Weakness Index

Número de competencias

<70

---

# 4. Delivery Performance

---

## KPI-006 Throughput

Historias completadas por sprint.

Unidad

Historias/Sprint

---

## KPI-007 Sprint Completion Rate

Historias completadas

÷

Historias planificadas

---

## KPI-008 Lead Time

Tiempo desde creación

↓

hasta DONE

Unidad

Días

---

## KPI-009 Cycle Time

Tiempo desde

IN PROGRESS

↓

DONE

---

## KPI-010 Productivity Index

Indicador compuesto basado en

* Throughput

* Lead Time

* Sprint Completion

Escala

0–100

---

# 5. Team Collaboration

---

## KPI-011 Collaboration Score

Promedio de Peer Reviews.

Escala

0–100

---

## KPI-012 Team Diversity Index

Número de equipos distintos

en los que participó.

---

## KPI-013 Participation Index

Cantidad de ceremonias

o actividades registradas.

---

## KPI-014 Peer Recognition

Cantidad de reconocimientos

otorgados por compañeros.

---

# 6. Professional Behavior

---

## KPI-015 Performance Stability

Evalúa la estabilidad del rendimiento.

Se calcula utilizando

la desviación estándar

de las evaluaciones.

---

## KPI-016 Participation Continuity

Cantidad de sprints

con participación continua.

---

## KPI-017 Commitment Score

Indicador compuesto basado en

* asistencia (si existe)

* cumplimiento

* participación

---

# 7. Achievements & Recognition

---

## KPI-018 Achievement Count

Cantidad de premios.

---

## KPI-019 Badge Score

Cantidad de insignias.

---

## KPI-020 Recognition Index

Indicador ponderado

basado en

premios

*

insignias

*

reconocimientos.

---

# 8. Continuous Improvement

---

## KPI-021 Technical Growth Rate

Variación del promedio técnico

entre el primer y último periodo.

---

## KPI-022 Productivity Growth Rate

Variación de productividad

entre periodos.

---

## KPI-023 Trend Score

Pendiente de la tendencia

del desempeño.

Calculada mediante regresión lineal.

---

## KPI-024 Continuous Improvement Score

Indicador compuesto

basado en

* crecimiento técnico

* crecimiento productividad

* estabilidad

* tendencia

Escala

0–100

---

# 9. Employment Score

El principal indicador del proyecto.

## Fórmula

Employment Score

=

30%

Technical Excellence

*

20%

Delivery Performance

*

15%

Team Collaboration

*

10%

Professional Behavior

*

10%

Achievements & Recognition

*

15%

Continuous Improvement

---

## Escala

0–100

---

## Clasificación

| Puntaje | Nivel             |
| ------- | ----------------- |
| 90–100  | Excellent         |
| 80–89   | Highly Employable |
| 70–79   | Employable        |
| 60–69   | Developing        |
| 0–59    | Needs Improvement |

---

# 10. Dimensiones Analíticas

| Dimensión                  | KPIs |
| -------------------------- | ---- |
| Technical Excellence       | 5    |
| Delivery Performance       | 5    |
| Team Collaboration         | 4    |
| Professional Behavior      | 3    |
| Achievements & Recognition | 3    |
| Continuous Improvement     | 4    |

---

# 11. Reglas Generales

Todos los KPIs deberán:

* ser reproducibles

* documentarse

* ser trazables

* derivarse únicamente del sistema operacional

* mantenerse históricamente

* calcularse durante el ETL

---

# 12. Normalización

Todos los indicadores compuestos deberán normalizarse

en una escala

0–100

antes de ser utilizados.

Esto evita sesgos

entre métricas

con diferentes unidades.

---

# 13. Frecuencia de Actualización

| Indicador          | Frecuencia                    |
| ------------------ | ----------------------------- |
| Technical KPIs     | Diaria                        |
| Productivity KPIs  | Diaria                        |
| Collaboration KPIs | Diaria                        |
| Recognition KPIs   | Diaria                        |
| Employment Score   | Después de cada ejecución ETL |

---

# 14. Trazabilidad

Cada KPI deberá documentarse posteriormente en:

* Source-to-Target Mapping

* Data Dictionary

* ETL Specification

* Semantic Model

* Power BI Measures

---

# 15. Riesgos

Los siguientes riesgos afectan la calidad de los KPIs:

* Datos incompletos.
* Evaluaciones faltantes.
* Historias sin fecha de cierre.
* Cambios en reglas de negocio.
* Cambios del modelo OLTP.

Todos estos riesgos serán tratados durante la fase de **Data Quality Assessment**.

---

# 16. Relación con la Arquitectura

```text
Sistema OLTP
      │
      ▼
Extract
      │
      ▼
Data Quality
      │
      ▼
Business Rules
      │
      ▼
KPI Calculation
      │
      ▼
Data Warehouse
      │
      ▼
Data Marts
      │
      ▼
Power BI
```

---

# 17. Conclusiones

El **KPI Catalog** constituye el estándar oficial para el cálculo de métricas dentro de **Talent Passport Analytics**.

Todos los indicadores definidos en este documento serán implementados durante el proceso ETL, almacenados en el Data Warehouse y expuestos mediante el modelo semántico de Power BI.

La existencia de un catálogo único garantiza consistencia, trazabilidad y gobernanza de las métricas, evitando interpretaciones diferentes entre áreas del negocio.

Este documento servirá como referencia principal para el diseño del **Source-to-Target Mapping**, las transformaciones ETL, el modelo dimensional y la construcción del **Employment Score**, considerado el principal activo analítico del proyecto.
