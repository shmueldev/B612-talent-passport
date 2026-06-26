# Business Requirements Specification (BRS)

**Proyecto:** Talent Passport Analytics

**Versión:** 1.0

**Estado:** Draft

---

# Historial de Versiones

| Versión | Fecha      | Autor      | Descripción                          |
| ------- | ---------- | ---------- | ------------------------------------ |
| 1.0     | Junio 2026 | Mateo Rico | Definición de requisitos de negocio. |

---

# 1. Propósito

Este documento define los requisitos funcionales y de negocio que deberá satisfacer la solución Talent Passport Analytics. Estos requisitos constituyen la base para el diseño del ETL, el modelo dimensional, los Data Marts y los dashboards.

---

# 2. Alcance Funcional

La solución deberá:

* Integrar información del sistema operacional.
* Consolidar un perfil único por estudiante.
* Calcular indicadores de desempeño.
* Generar un Employment Score.
* Proveer dashboards ejecutivos e individuales.
* Mantener trazabilidad histórica.

---

# 3. Requisitos Funcionales

## Gestión de Datos

**BR-001** El sistema deberá extraer automáticamente la información desde la base de datos operacional.

**BR-002** El proceso ETL deberá ejecutarse de forma programada.

**BR-003** Los datos deberán almacenarse en un Data Warehouse independiente.

**BR-004** Todas las transformaciones deberán ser reproducibles y documentadas.

**BR-005** El sistema deberá conservar histórico de los datos analíticos.

---

## Perfil del Estudiante

**BR-006** El sistema deberá construir un perfil único para cada estudiante.

**BR-007** El perfil deberá consolidar información académica, técnica y operativa.

**BR-008** Cada estudiante deberá tener un identificador único dentro del modelo analítico.

**BR-009** El perfil deberá actualizarse automáticamente tras cada carga ETL.

---

## Competencia Técnica

**BR-010** Calcular el promedio histórico de evaluaciones.

**BR-011** Identificar fortalezas y debilidades por criterio.

**BR-012** Calcular la evolución del desempeño técnico.

**BR-013** Medir la consistencia del rendimiento.

---

## Productividad

**BR-014** Calcular throughput por sprint.

**BR-015** Calcular Lead Time.

**BR-016** Calcular Cycle Time.

**BR-017** Calcular porcentaje de historias completadas.

**BR-018** Medir cumplimiento de objetivos por sprint.

---

## Colaboración

**BR-019** Medir diversidad de equipos.

**BR-020** Calcular participación en células.

**BR-021** Consolidar evaluaciones entre pares.

**BR-022** Medir participación en proyectos colaborativos.

---

## Liderazgo

**BR-023** Registrar ocasiones en las que un estudiante actuó como líder.

**BR-024** Medir el desempeño de los equipos liderados.

**BR-025** Calcular un indicador de liderazgo.

---

## Profesionalismo

**BR-026** Medir estabilidad del desempeño.

**BR-027** Calcular continuidad de participación.

**BR-028** Medir cumplimiento de compromisos durante los sprints.

---

## Reconocimientos

**BR-029** Consolidar premios e insignias.

**BR-030** Calcular un indicador de reconocimiento.

---

## Employment Score

**BR-031** Calcular un índice compuesto de empleabilidad entre 0 y 100.

**BR-032** Clasificar estudiantes según niveles de empleabilidad.

**BR-033** Registrar el histórico del Employment Score.

---

## Dashboards

**BR-034** Proveer un dashboard ejecutivo.

**BR-035** Proveer un dashboard individual por estudiante.

**BR-036** Permitir filtros por cohorte, clase, proyecto y periodo.

**BR-037** Visualizar tendencias históricas.

---

# 4. Requisitos No Funcionales

| Código  | Requisito                                                                        |
| ------- | -------------------------------------------------------------------------------- |
| NFR-001 | El Data Warehouse deberá estar desacoplado del sistema operacional.              |
| NFR-002 | Los procesos ETL deberán ser automatizables.                                     |
| NFR-003 | La solución deberá ser escalable para incorporar nuevos indicadores.             |
| NFR-004 | Toda regla de negocio deberá estar documentada.                                  |
| NFR-005 | Los dashboards deberán responder en tiempos adecuados para análisis interactivo. |

---

# 5. Criterios de Aceptación

La solución será aceptada cuando:

* Todos los requisitos funcionales estén implementados.
* Los KPIs sean calculados automáticamente.
* El Employment Score esté disponible para todos los estudiantes.
* Los dashboards reflejen información consistente con el Data Warehouse.
* La documentación técnica y funcional esté completa.

---

# 6. Trazabilidad

Cada requisito será trazable hacia:

* Fuente de datos.
* Proceso ETL.
* Tabla del Data Warehouse.
* Data Mart correspondiente.
* Dashboard donde se visualiza.
* KPI asociado.

Esta trazabilidad garantizará que cualquier cambio en las reglas de negocio pueda gestionarse de manera controlada y auditable.

---

# 7. Conclusión

Los requisitos definidos en este documento establecen el alcance funcional de Talent Passport Analytics y servirán como contrato entre las necesidades del negocio y la implementación técnica. Constituyen la base para el diseño del modelo dimensional, la construcción de los procesos ETL y el desarrollo de los dashboards que se abordarán en las siguientes fases del proyecto.
