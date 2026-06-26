# Analytical Requirements Specification (ARS)

**Proyecto:** Talent Passport Analytics
**Versión:** 1.1
**Estado:** Aprobado para Desarrollo
**Metodología:** CRISP-DM + Data Engineering Lifecycle
**Autor:** Mateo Rico
**Fecha:** Junio 2026

---

# Historial de Versiones

| Versión | Fecha      | Autor      | Descripción                                                                                                                                                |
| ------- | ---------- | ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1.0     | Junio 2026 | Mateo Rico | Versión inicial del documento.                                                                                                                             |
| 1.1     | Junio 2026 | Mateo Rico | Actualización del modelo analítico incorporando la dimensión Continuous Improvement y alineando los requerimientos con la arquitectura del Data Warehouse. |

---

# 1. Propósito

El presente documento define los requerimientos analíticos que deberá satisfacer la solución **Talent Passport Analytics**.

Estos requerimientos describen cómo la información operacional será transformada en conocimiento mediante procesos ETL, un Data Warehouse, Data Marts especializados y dashboards interactivos.

---

# 2. Objetivos

* Traducir los requerimientos del negocio en requerimientos analíticos.
* Definir la información que deberá generar la plataforma.
* Establecer las métricas, dimensiones y niveles de agregación.
* Servir como referencia para el diseño del modelo dimensional y el proceso ETL.

---

# 3. Objetivos Analíticos

La plataforma deberá permitir:

* Analizar el desempeño histórico de los estudiantes.
* Medir objetivamente la preparación profesional.
* Identificar tendencias de desempeño.
* Comparar cohortes, proyectos y sprints.
* Detectar oportunidades de mejora.
* Facilitar la toma de decisiones basada en evidencia.

---

# 4. Preguntas Analíticas

La solución deberá responder preguntas como:

### Desempeño Técnico

* ¿Cuál es el promedio técnico de cada estudiante?
* ¿Qué competencias representan sus fortalezas?
* ¿Qué criterios requieren mayor fortalecimiento?

---

### Productividad

* ¿Cuántas historias completa cada estudiante por sprint?
* ¿Cuál es el Lead Time promedio?
* ¿Cuál es el Cycle Time promedio?
* ¿Cuál es el porcentaje de cumplimiento de objetivos?

---

### Colaboración

* ¿En cuántos equipos diferentes ha participado?
* ¿Cómo ha sido evaluado por sus compañeros?
* ¿Cuál es su nivel de participación colaborativa?

---

### Profesionalismo

* ¿Qué tan constante ha sido su desempeño?
* ¿Presenta estabilidad durante el proceso formativo?
* ¿Cuál es su nivel de participación continua?

---

### Reconocimientos

* ¿Qué premios o insignias ha obtenido?
* ¿Qué logros fortalecen su perfil profesional?

---

### Mejora Continua

* ¿Cómo ha evolucionado su desempeño?
* ¿Existe una tendencia positiva en productividad?
* ¿Qué estudiantes presentan el mayor crecimiento?

---

# 5. Requerimientos Analíticos

## Integración

### AR-001

La plataforma deberá consolidar información proveniente de múltiples dominios del sistema operacional.

---

### AR-002

Toda la información deberá integrarse dentro de un Data Warehouse corporativo.

---

### AR-003

Los datos deberán conservar su trazabilidad desde la fuente hasta el dashboard.

---

## Modelo Histórico

### AR-004

El sistema deberá conservar el histórico completo de los indicadores.

---

### AR-005

Los cambios deberán poder analizarse por fecha, sprint, cohorte y proyecto.

---

## Technical Excellence

### AR-006

Calcular el promedio técnico por estudiante.

---

### AR-007

Calcular el desempeño por criterio de evaluación.

---

### AR-008

Identificar fortalezas y debilidades técnicas.

---

## Delivery Performance

### AR-009

Calcular Throughput.

---

### AR-010

Calcular Lead Time.

---

### AR-011

Calcular Cycle Time.

---

### AR-012

Calcular Sprint Completion Rate.

---

## Team Collaboration

### AR-013

Medir la diversidad de equipos.

---

### AR-014

Consolidar Peer Reviews.

---

### AR-015

Calcular Collaboration Score.

---

## Professional Behavior

### AR-016

Calcular indicadores de consistencia y estabilidad del desempeño.

---

## Continuous Improvement

### AR-017

Calcular la evolución técnica entre periodos.

---

### AR-018

Calcular la evolución de la productividad.

---

### AR-019

Generar el Continuous Improvement Score basado en tendencias históricas.

---

## Achievements

### AR-020

Consolidar premios, insignias y reconocimientos.

---

### AR-021

Generar un indicador de reconocimiento institucional.

---

## Employment Score

### AR-022

Calcular automáticamente el Employment Score utilizando las seis dimensiones definidas.

---

### AR-023

Normalizar cada dimensión en una escala de 0 a 100 antes de calcular el indicador compuesto.

---

### AR-024

Persistir el Employment Score en la tabla de hechos correspondiente para análisis histórico.

---

# 6. Requerimientos del Modelo Dimensional

La solución deberá construirse utilizando un modelo dimensional tipo **Star Schema**.

Dimensiones previstas:

* DimStudent
* DimDate
* DimProject
* DimSprint
* DimTeam
* DimEvaluation
* DimAchievement

Tablas de hechos previstas:

* FactEvaluation
* FactStory
* FactSprint
* FactRecognition
* FactEmploymentScore

---

# 7. Requerimientos del ETL

El proceso ETL deberá:

* Extraer información del sistema operacional.
* Validar calidad de datos.
* Eliminar duplicados.
* Aplicar reglas de negocio.
* Calcular métricas derivadas.
* Generar claves sustitutas.
* Cargar dimensiones antes de las tablas de hechos.
* Registrar logs y errores de ejecución.

---

# 8. Requerimientos del Data Warehouse

El Data Warehouse deberá:

* Ser la única fuente oficial para el análisis.
* Mantener información histórica.
* Soportar consultas analíticas de alto rendimiento.
* Permitir crecimiento futuro sin afectar el OLTP.

---

# 9. Requerimientos de los Data Marts

Se construirán Data Marts especializados:

| Data Mart                  | Objetivo                                                   |
| -------------------------- | ---------------------------------------------------------- |
| Employability Mart         | Consolidar el Employment Score y el Pasaporte Profesional. |
| Technical Performance Mart | Analizar competencias técnicas y evaluaciones.             |
| Productivity Mart          | Analizar desempeño en proyectos y sprints.                 |
| Collaboration Mart         | Analizar participación y trabajo en equipo.                |
| Recognition Mart           | Gestionar logros y reconocimientos.                        |

---

# 10. Requerimientos de Visualización

Los dashboards deberán permitir:

* Navegación interactiva.
* Filtros por estudiante, cohorte, proyecto y sprint.
* Comparaciones temporales.
* Drill-down y drill-through.
* Visualización de tendencias.
* Exportación de resultados.

---

# 11. Requerimientos de Calidad

Los indicadores deberán cumplir con los siguientes criterios:

| Dimensión    | Requisito                                                                                                              |
| ------------ | ---------------------------------------------------------------------------------------------------------------------- |
| Exactitud    | Los cálculos deben reproducirse utilizando las mismas reglas de negocio.                                               |
| Consistencia | Un mismo indicador debe producir siempre el mismo resultado para el mismo conjunto de datos.                           |
| Integridad   | No deben existir registros huérfanos ni inconsistencias referenciales.                                                 |
| Completitud  | Todos los estudiantes deben disponer de información suficiente para el cálculo de indicadores cuando exista evidencia. |
| Trazabilidad | Cada KPI debe poder relacionarse con su información de origen.                                                         |

---

# 12. Trazabilidad

| Requerimiento de Negocio      | Requerimiento Analítico |
| ----------------------------- | ----------------------- |
| BR-008 Employment Score       | AR-022, AR-023, AR-024  |
| BR-015 Throughput             | AR-009                  |
| BR-016 Lead Time              | AR-010                  |
| BR-018 Team Collaboration     | AR-013, AR-014, AR-015  |
| BR-023 Continuous Improvement | AR-017, AR-018, AR-019  |

---

# 13. Riesgos

| Riesgo                          | Impacto | Mitigación                                                             |
| ------------------------------- | ------- | ---------------------------------------------------------------------- |
| Datos inconsistentes            | Alto    | Implementar reglas de calidad y validación durante el ETL.             |
| Cambios en el modelo OLTP       | Alto    | Versionamiento del Source-to-Target Mapping y desacoplamiento del ETL. |
| Incremento del volumen de datos | Medio   | Diseñar un modelo dimensional escalable.                               |
| Cambios en KPIs                 | Medio   | Centralizar las reglas de cálculo y documentar las versiones.          |

---

# 14. Criterios de Aceptación

Los requerimientos analíticos se considerarán cumplidos cuando:

* Todos los KPIs puedan calcularse automáticamente.
* El Employment Score sea reproducible y trazable.
* Los Data Marts respondan a las necesidades identificadas.
* Los dashboards reflejen información consistente con el Data Warehouse.
* Los procesos ETL finalicen correctamente y registren su ejecución.

---

# 15. Conclusiones

El **Analytical Requirements Specification** constituye el enlace entre las necesidades del negocio y la implementación técnica de **Talent Passport Analytics**.

Los requerimientos definidos en este documento establecen las bases para diseñar el modelo dimensional, construir el Data Warehouse, desarrollar el proceso ETL y crear los Data Marts y dashboards que soportarán el **Pasaporte Profesional** y el **Employment Score**.

Este documento servirá como referencia principal para el inicio de la **Fase 2 – Data Understanding**, donde se realizará el análisis detallado de las fuentes de datos, el perfilamiento de la información y el diseño del modelo analítico definitivo.
