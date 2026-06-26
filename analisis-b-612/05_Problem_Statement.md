# Business Requirements Specification (BRS)

**Proyecto:** Talent Passport Analytics
**Versión:** 1.1
**Estado:** Aprobado para Desarrollo
**Metodología:** CRISP-DM + Data Engineering Lifecycle
**Autor:** Mateo Rico
**Fecha:** Junio 2026

---

# Historial de Versiones

| Versión | Fecha      | Autor      | Descripción                                                                                                                              |
| ------- | ---------- | ---------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| 1.0     | Junio 2026 | Mateo Rico | Versión inicial del documento de requerimientos.                                                                                         |
| 1.1     | Junio 2026 | Mateo Rico | Actualización del modelo de empleabilidad y definición de requerimientos alineados con el Employment Score basado en evidencia objetiva. |

---

# 1. Propósito

El presente documento define los requerimientos funcionales y de negocio que deberá satisfacer la plataforma **Talent Passport Analytics**.

Estos requerimientos representan las necesidades de los stakeholders y constituyen la base para el diseño del modelo dimensional, el proceso ETL, el Data Warehouse y los dashboards analíticos.

---

# 2. Objetivos del Documento

* Definir los requerimientos del negocio.
* Establecer el alcance funcional del proyecto.
* Garantizar trazabilidad entre las necesidades del negocio y la solución técnica.
* Servir como referencia para las fases de diseño, desarrollo y validación.

---

# 3. Alcance Funcional

La solución deberá proporcionar:

* Integración automática de información proveniente del sistema operacional.
* Construcción de un Data Warehouse corporativo.
* Generación automática de indicadores.
* Construcción del Pasaporte Profesional por estudiante.
* Cálculo del Employment Score.
* Dashboards ejecutivos y operativos.
* Reportes históricos.
* Información consolidada para procesos de empleabilidad.

---

# 4. Actores del Negocio

| Actor               | Necesidad Principal                                       |
| ------------------- | --------------------------------------------------------- |
| Dirección Académica | Seguimiento institucional del desempeño.                  |
| Talent Team         | Identificación objetiva de candidatos para empleabilidad. |
| Coaches             | Seguimiento individual y acompañamiento.                  |
| Estudiantes         | Consulta de su Pasaporte Profesional.                     |
| Equipo de Datos     | Administración de la plataforma analítica.                |

---

# 5. Requerimientos Funcionales

## Gestión de Información

### BR-001

El sistema deberá consolidar la información proveniente del sistema operacional en una única plataforma analítica.

---

### BR-002

El sistema deberá mantener información histórica para todos los estudiantes.

---

### BR-003

Toda la información deberá ser trazable hasta su fuente original.

---

### BR-004

El proceso de integración deberá ejecutarse automáticamente mediante procesos ETL.

---

## Perfil Profesional

### BR-005

El sistema deberá construir un Pasaporte Profesional para cada estudiante.

---

### BR-006

Cada perfil deberá consolidar información académica, técnica y operativa.

---

### BR-007

El perfil deberá actualizarse automáticamente después de cada ejecución del ETL.

---

## Employment Score

### BR-008

El sistema deberá calcular automáticamente un Employment Score para cada estudiante.

---

### BR-009

El Employment Score deberá expresarse en una escala de 0 a 100.

---

### BR-010

El cálculo deberá basarse únicamente en datos verificables provenientes del sistema operacional.

---

### BR-011

La metodología de cálculo deberá estar completamente documentada y ser reproducible.

---

## Technical Excellence

### BR-012

El sistema deberá calcular el desempeño técnico promedio por estudiante.

---

### BR-013

El sistema deberá identificar fortalezas y debilidades por criterio de evaluación.

---

### BR-014

El sistema deberá mantener el histórico de evaluaciones técnicas.

---

## Delivery Performance

### BR-015

El sistema deberá calcular el throughput por sprint.

---

### BR-016

El sistema deberá calcular el Lead Time de las historias de usuario.

---

### BR-017

El sistema deberá medir el cumplimiento de objetivos definidos para cada sprint.

---

## Team Collaboration

### BR-018

El sistema deberá medir la participación del estudiante en equipos de trabajo.

---

### BR-019

El sistema deberá consolidar las evaluaciones entre pares.

---

### BR-020

El sistema deberá permitir analizar la diversidad de equipos en los que ha participado cada estudiante.

---

## Professional Behavior

### BR-021

El sistema deberá medir la consistencia del desempeño durante el proceso formativo.

---

### BR-022

El sistema deberá calcular indicadores relacionados con el cumplimiento continuo de actividades y participación.

---

## Continuous Improvement

### BR-023

El sistema deberá calcular la evolución del desempeño técnico entre periodos.

---

### BR-024

El sistema deberá medir el crecimiento de la productividad del estudiante durante su formación.

---

### BR-025

El sistema deberá generar un indicador de mejora continua basado en la evolución histórica del estudiante.

---

## Achievements & Recognition

### BR-026

El sistema deberá consolidar todos los premios, reconocimientos e insignias obtenidos.

---

### BR-027

El sistema deberá reflejar estos logros dentro del Pasaporte Profesional.

---

## Dashboards

### BR-028

El sistema deberá proporcionar dashboards específicos para cada tipo de stakeholder.

---

### BR-029

Los dashboards deberán permitir filtros por cohorte, proyecto, sprint, estudiante y periodo.

---

### BR-030

Los dashboards deberán mostrar tendencias históricas e indicadores comparativos.

---

# 6. Requerimientos No Funcionales

| Código  | Requerimiento                                                                       |
| ------- | ----------------------------------------------------------------------------------- |
| NFR-001 | La solución deberá ser escalable para soportar el crecimiento del volumen de datos. |
| NFR-002 | Los procesos ETL deberán ser reutilizables y desacoplados del sistema OLTP.         |
| NFR-003 | La plataforma deberá garantizar integridad y consistencia de los datos.             |
| NFR-004 | Toda regla de negocio deberá estar documentada.                                     |
| NFR-005 | La solución deberá ser fácilmente mantenible y extensible.                          |

---

# 7. Criterios de Aceptación

El proyecto será aceptado cuando:

* Todos los KPIs se calculen automáticamente.
* El Employment Score esté disponible para todos los estudiantes.
* El Pasaporte Profesional consolide la información de cada estudiante.
* Los dashboards respondan a las preguntas de negocio identificadas.
* La información sea consistente y trazable.

---

# 8. Dependencias

El cumplimiento de estos requerimientos depende de:

* Disponibilidad de la base de datos operacional.
* Calidad de la información fuente.
* Definición estable de las reglas de negocio.
* Validación de los KPIs por parte de los stakeholders.

---

# 9. Trazabilidad

| Objetivo de Negocio             | Requerimientos Relacionados |
| ------------------------------- | --------------------------- |
| Automatizar indicadores         | BR-001, BR-004, BR-008      |
| Construir Pasaporte Profesional | BR-005, BR-006, BR-007      |
| Medir empleabilidad             | BR-008 a BR-027             |
| Apoyar decisiones               | BR-028, BR-029, BR-030      |

---

# 10. Riesgos

| Riesgo                           | Impacto | Mitigación                                                                |
| -------------------------------- | ------- | ------------------------------------------------------------------------- |
| Cambios en el modelo operacional | Alto    | Versionamiento del Source-to-Target Mapping y diseño desacoplado del ETL. |
| Datos incompletos                | Alto    | Implementar validaciones y controles de calidad.                          |
| Cambios en las reglas de negocio | Medio   | Mantener documentación versionada y gobernanza de KPIs.                   |
| Incremento del volumen de datos  | Medio   | Modelo dimensional optimizado y procesos ETL escalables.                  |

---

# 11. Relación con la Arquitectura

Cada requerimiento será implementado mediante los siguientes componentes:

| Componente       | Responsabilidad                                         |
| ---------------- | ------------------------------------------------------- |
| ETL              | Extracción, limpieza, transformación y carga de datos.  |
| Data Warehouse   | Almacenamiento histórico y fuente única de verdad.      |
| Data Marts       | Optimización por dominio analítico.                     |
| Modelo Semántico | Exposición de métricas y dimensiones.                   |
| Power BI         | Visualización y análisis por parte de los stakeholders. |

---

# 12. Conclusiones

El **Business Requirements Specification** traduce las necesidades estratégicas de la organización en requerimientos concretos que guiarán el desarrollo de **Talent Passport Analytics**.

La definición de estos requerimientos garantiza que la arquitectura de datos, el proceso ETL, el modelo dimensional y los dashboards respondan a un objetivo común: construir un **Pasaporte Profesional** sustentado en evidencia objetiva y un **Employment Score** confiable que apoye la toma de decisiones académicas y los procesos de empleabilidad.

Este documento servirá como referencia para la siguiente etapa del proyecto, donde los requerimientos de negocio se transformarán en **requerimientos analíticos y técnicos**, definiendo con precisión cómo serán implementados dentro de la arquitectura de Data Engineering.
