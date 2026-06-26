# Business Rules Catalog

**Proyecto:** Talent Passport Analytics
**Documento:** Business Rules Catalog
**Versión:** 1.0
**Estado:** Aprobado para Desarrollo
**Metodología:** CRISP-DM + Data Engineering Lifecycle
**Autor:** Mateo Rico
**Fecha:** Junio 2026

---

# Historial de Versiones

| Versión | Fecha      | Autor      | Descripción                                        |
| ------- | ---------- | ---------- | -------------------------------------------------- |
| 1.0     | Junio 2026 | Mateo Rico | Versión inicial del catálogo de reglas de negocio. |

---

# 1. Propósito

Este documento define las reglas de negocio que deberán aplicarse durante el proceso de integración, transformación y análisis de datos en **Talent Passport Analytics**.

Cada regla representa una condición funcional acordada con el negocio y será implementada dentro del proceso ETL para garantizar que los indicadores, métricas y dashboards sean consistentes, reproducibles y trazables.

---

# 2. Objetivos

* Documentar todas las reglas de negocio del proyecto.
* Garantizar consistencia en el cálculo de indicadores.
* Centralizar la lógica utilizada por el ETL.
* Evitar interpretaciones diferentes entre áreas.
* Facilitar el mantenimiento y evolución del sistema.

---

# 3. Clasificación de Reglas

Las reglas se agrupan según el dominio analítico.

| Dominio                    | Cantidad aproximada |
| -------------------------- | ------------------: |
| Integración de datos       |                   8 |
| Technical Excellence       |                   6 |
| Delivery Performance       |                   8 |
| Team Collaboration         |                   5 |
| Professional Behavior      |                   5 |
| Achievements & Recognition |                   4 |
| Continuous Improvement     |                   6 |
| Employment Score           |                   5 |

---

# 4. Reglas de Integración

## BR-001

Cada estudiante deberá poseer un identificador único durante todo el proceso ETL.

---

## BR-002

Los registros duplicados deberán eliminarse antes de cargar el Data Warehouse.

---

## BR-003

Todos los registros deberán mantener integridad referencial.

---

## BR-004

Las fechas deberán almacenarse utilizando el mismo formato y zona horaria definida para el proyecto.

---

## BR-005

Los registros inválidos no serán cargados al Data Warehouse y deberán almacenarse en una tabla de rechazos (Rejected Records).

---

## BR-006

Las claves sustitutas (Surrogate Keys) serán generadas únicamente durante la carga de dimensiones.

---

## BR-007

Los valores nulos deberán tratarse según las reglas definidas para cada atributo.

---

## BR-008

Todo proceso ETL deberá registrar logs de ejecución, errores y cantidad de registros procesados.

---

# 5. Reglas de Technical Excellence

## BR-009

El Technical Score se calculará utilizando únicamente evaluaciones válidas y finalizadas.

---

## BR-010

Las evaluaciones incompletas no participarán en el cálculo de indicadores.

---

## BR-011

Cada competencia técnica deberá normalizarse en una escala de 0 a 100 antes de agregarse.

---

## BR-012

El Competency Score corresponderá al promedio de las evaluaciones asociadas a una competencia específica.

---

## BR-013

El Technical Strength Index contabilizará únicamente competencias con puntaje igual o superior a 85.

---

## BR-014

El Technical Weakness Index contabilizará únicamente competencias con puntaje inferior a 70.

---

# 6. Reglas de Delivery Performance

## BR-015

Solo las historias con estado **Done** serán consideradas para el Throughput.

---

## BR-016

El Lead Time se calculará desde la fecha de creación hasta la fecha de finalización.

---

## BR-017

El Cycle Time se calculará desde el inicio del trabajo (**In Progress**) hasta la finalización (**Done**).

---

## BR-018

El Sprint Completion Rate utilizará únicamente historias planificadas dentro del sprint.

---

## BR-019

Las historias canceladas serán excluidas de los indicadores de productividad.

---

## BR-020

Los tiempos negativos o inconsistentes serán descartados y registrados como anomalías.

---

## BR-021

Las historias sin fecha de cierre no participarán en el cálculo de Lead Time ni Cycle Time.

---

## BR-022

El Productivity Index será un indicador compuesto basado en Throughput, Lead Time y Sprint Completion Rate, previa normalización de las métricas.

---

# 7. Reglas de Team Collaboration

## BR-023

El Collaboration Score se calculará únicamente con evaluaciones entre pares válidas.

---

## BR-024

Cada estudiante contabilizará una sola participación por equipo dentro de un mismo proyecto.

---

## BR-025

El Team Diversity Index corresponderá al número de equipos distintos en los que participó el estudiante.

---

## BR-026

Las evaluaciones anónimas deberán conservar su anonimato durante todo el proceso analítico.

---

## BR-027

El Peer Recognition corresponderá únicamente a reconocimientos otorgados por otros estudiantes.

---

# 8. Reglas de Professional Behavior

## BR-028

El Performance Stability utilizará la desviación estándar del desempeño técnico.

---

## BR-029

El Commitment Score combinará métricas de participación y cumplimiento utilizando ponderaciones definidas por el negocio.

---

## BR-030

Los periodos sin actividad no deberán interpretarse automáticamente como bajo desempeño.

---

## BR-031

La continuidad se evaluará únicamente sobre sprints activos para el estudiante.

---

## BR-032

Los indicadores de comportamiento deberán mantenerse de forma histórica.

---

# 9. Reglas de Achievements & Recognition

## BR-033

Los reconocimientos duplicados deberán eliminarse.

---

## BR-034

Cada insignia contará una única vez dentro del mismo periodo.

---

## BR-035

Los premios institucionales tendrán mayor ponderación que las insignias generales.

---

## BR-036

Todos los logros deberán asociarse a un estudiante y a una fecha.

---

# 10. Reglas de Continuous Improvement

## BR-037

El crecimiento técnico comparará el primer y el último periodo disponible.

---

## BR-038

El crecimiento de productividad utilizará periodos consecutivos comparables.

---

## BR-039

El Trend Score se calculará mediante una regresión lineal sobre la serie histórica del indicador.

---

## BR-040

Solo se calculará el Continuous Improvement Score cuando exista suficiente información histórica.

---

## BR-041

Los estudiantes sin histórico suficiente recibirán el estado **Insufficient Data** y no una calificación arbitraria.

---

## BR-042

Todas las métricas de mejora continua deberán recalcularse en cada ejecución completa del ETL.

---

# 11. Reglas del Employment Score

## BR-043

Todas las dimensiones deberán normalizarse previamente en una escala de 0 a 100.

---

## BR-044

El Employment Score se calculará utilizando la siguiente ponderación:

| Dimensión                  | Peso |
| -------------------------- | ---: |
| Technical Excellence       |  30% |
| Delivery Performance       |  20% |
| Team Collaboration         |  15% |
| Professional Behavior      |  10% |
| Achievements & Recognition |  10% |
| Continuous Improvement     |  15% |

---

## BR-045

El Employment Score será recalculado automáticamente después de cada carga del Data Warehouse.

---

## BR-046

La clasificación del nivel de empleabilidad se determinará según los rangos definidos en el KPI Catalog.

---

## BR-047

No se permitirá la modificación manual del Employment Score dentro del Data Warehouse.

---

# 12. Reglas de Calidad de Datos

* No se aceptarán claves primarias duplicadas.
* Las claves foráneas deberán existir previamente.
* No podrán existir fechas futuras en eventos históricos.
* Los registros huérfanos serán rechazados.
* Todos los campos obligatorios deberán estar completos antes de la carga.

---

# 13. Implementación en el ETL

Cada regla será implementada en la etapa correspondiente del pipeline:

| Etapa ETL | Tipo de regla                                                              |
| --------- | -------------------------------------------------------------------------- |
| Extract   | Validación de estructura y tipos de datos.                                 |
| Transform | Aplicación de reglas de negocio, cálculos y normalización.                 |
| Load      | Validación referencial, generación de claves y carga en el Data Warehouse. |

---

# 14. Trazabilidad

Todas las reglas de negocio deberán estar vinculadas con:

* Business Requirements Specification (Documento 6).
* Analytical Requirements Specification (Documento 7).
* KPI Catalog (Documento 8).
* Source-to-Target Mapping.
* ETL Specification.
* Data Dictionary.

---

# 15. Riesgos

| Riesgo                                            | Impacto | Mitigación                                      |
| ------------------------------------------------- | ------- | ----------------------------------------------- |
| Cambios en las reglas de negocio                  | Alto    | Versionamiento y control de cambios.            |
| Interpretaciones inconsistentes                   | Alto    | Catálogo único de reglas.                       |
| Implementaciones diferentes en distintos procesos | Medio   | Centralizar la lógica en el ETL.                |
| Nuevos KPIs                                       | Medio   | Actualizar el catálogo y mantener trazabilidad. |

---

# 16. Conclusiones

El **Business Rules Catalog** constituye la referencia oficial para toda la lógica de transformación del proyecto **Talent Passport Analytics**.

Cada regla documentada en este catálogo será implementada dentro del pipeline ETL y utilizada por el Data Warehouse, los Data Marts y el modelo semántico de Power BI. Esto garantiza que todas las métricas, incluyendo el **Employment Score**, se calculen de manera uniforme, auditable y reproducible.

Este documento será la base para las siguientes fases del proyecto, especialmente para el **Source-to-Target Mapping**, la **ETL Specification** y la **Data Quality Assessment**, donde las reglas aquí definidas se convertirán en transformaciones técnicas concretas.
