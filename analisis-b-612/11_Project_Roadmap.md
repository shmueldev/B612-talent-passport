# Project Roadmap

**Proyecto:** Talent Passport Analytics
**Documento:** Project Roadmap
**Versión:** 1.0
**Estado:** Aprobado para Desarrollo
**Metodología:** CRISP-DM + Data Engineering Lifecycle
**Autor:** Mateo Rico
**Fecha:** Junio 2026

---

# Historial de Versiones

| Versión | Fecha      | Autor      | Descripción                               |
| ------- | ---------- | ---------- | ----------------------------------------- |
| 1.0     | Junio 2026 | Mateo Rico | Versión inicial del roadmap del proyecto. |

---

# 1. Propósito

Este documento define la estrategia de implementación de **Talent Passport Analytics**, organizando el desarrollo en fases incrementales que abarcan desde el entendimiento del negocio hasta el despliegue de la solución analítica.

El roadmap proporciona una visión integral del proyecto, identifica los entregables de cada etapa y establece la trazabilidad entre la documentación, la arquitectura y la implementación técnica.

---

# 2. Objetivos

* Definir el plan de ejecución del proyecto.
* Organizar las actividades por fases.
* Identificar entregables y dependencias.
* Facilitar el seguimiento del avance.
* Reducir riesgos mediante una implementación incremental.

---

# 3. Metodología

El proyecto seguirá la metodología **CRISP-DM**, complementada con prácticas de **Data Engineering** y desarrollo iterativo.

Las fases son:

1. Business Understanding
2. Data Understanding
3. Data Preparation
4. Data Warehouse Design
5. ETL Development
6. Analytics & BI
7. Testing & Validation
8. Deployment
9. Documentation & Portfolio

---

# 4. Roadmap General

| Fase   | Estado       | Objetivo Principal                                 |
| ------ | ------------ | -------------------------------------------------- |
| Fase 1 | ✅ Completada | Comprender el negocio y definir la solución.       |
| Fase 2 | Pendiente    | Analizar y perfilar las fuentes de datos.          |
| Fase 3 | Pendiente    | Preparar los datos y diseñar las transformaciones. |
| Fase 4 | Pendiente    | Diseñar el modelo dimensional y el Data Warehouse. |
| Fase 5 | Pendiente    | Construir el pipeline ETL automatizado.            |
| Fase 6 | Pendiente    | Desarrollar el modelo semántico y los dashboards.  |
| Fase 7 | Pendiente    | Validar datos, KPIs y procesos ETL.                |
| Fase 8 | Pendiente    | Desplegar la solución y automatizar la ejecución.  |
| Fase 9 | Pendiente    | Documentar el proyecto y publicarlo en GitHub.     |

---

# 5. Detalle por Fase

## Fase 1 – Business Understanding

### Objetivo

Comprender el problema de negocio y definir la solución analítica.

### Entregables

* Project Charter
* Business Understanding
* Stakeholder Analysis
* Current System Analysis
* Problem Statement
* Business Requirements Specification
* Analytical Requirements Specification
* KPI Catalog
* Business Rules Catalog
* Analytical Solution Blueprint
* Project Roadmap

**Estado:** ✅ Finalizada.

---

## Fase 2 – Data Understanding

### Objetivo

Comprender las fuentes de datos y evaluar su calidad.

### Actividades

* Inventario de fuentes de datos.
* Data Source Catalog.
* Perfilamiento de tablas.
* Perfilamiento de columnas.
* Data Dictionary.
* Source-to-Target Mapping (borrador).
* Data Quality Assessment.
* Identificación de relaciones.
* Validación de reglas de negocio.

### Entregables

* Data Source Catalog
* Data Profiling Report
* Data Dictionary
* Data Quality Report
* Initial Source-to-Target Mapping

---

## Fase 3 – Data Preparation

### Objetivo

Diseñar las transformaciones necesarias para construir un modelo analítico consistente.

### Actividades

* Limpieza de datos.
* Normalización.
* Estandarización.
* Deduplicación.
* Definición de claves sustitutas.
* Tratamiento de valores nulos.
* Definición de métricas derivadas.
* Especificación técnica del ETL.

### Entregables

* ETL Specification
* Data Cleansing Rules
* Transformation Catalog
* Final Source-to-Target Mapping

---

## Fase 4 – Data Warehouse Design

### Objetivo

Diseñar la arquitectura analítica.

### Actividades

* Identificación de hechos y dimensiones.
* Diseño del Star Schema.
* Definición de claves.
* Diseño físico del Data Warehouse.
* Diseño de Data Marts.

### Entregables

* Dimensional Model
* Star Schema
* Physical Data Model
* Data Mart Design

---

## Fase 5 – ETL Development

### Objetivo

Implementar el pipeline de integración de datos.

### Actividades

* Desarrollo de procesos de extracción.
* Transformaciones.
* Carga de dimensiones.
* Carga de tablas de hechos.
* Registro de logs.
* Automatización del pipeline.

### Tecnologías

* Python
* SQL
* PostgreSQL
* Docker
* Apache Airflow (opcional)

### Entregables

* Código ETL
* Scripts SQL
* Jobs automatizados
* Logs y monitoreo

---

## Fase 6 – Analytics & BI

### Objetivo

Construir la capa de consumo para los usuarios finales.

### Actividades

* Modelo semántico.
* Medidas DAX.
* KPIs certificados.
* Dashboards.
* Talent Passport.
* Employment Score.

### Dashboards

* Executive Dashboard
* Employability Dashboard
* Talent Passport Dashboard
* Productivity Dashboard
* Technical Dashboard
* Data Quality Dashboard

---

## Fase 7 – Testing & Validation

### Objetivo

Garantizar la calidad de la solución.

### Actividades

* Validación del ETL.
* Validación de KPIs.
* Pruebas funcionales.
* Pruebas de rendimiento.
* Validación con stakeholders.

### Entregables

* Test Report
* Data Validation Report
* KPI Validation Report

---

## Fase 8 – Deployment

### Objetivo

Publicar la solución en un entorno productivo o demostrativo.

### Actividades

* Configuración del entorno.
* Automatización de cargas.
* Programación de ejecuciones.
* Configuración de Power BI Service (opcional).
* Monitoreo.

### Entregables

* Solución desplegada.
* Manual de despliegue.
* Configuración de automatización.

---

## Fase 9 – Documentation & Portfolio

### Objetivo

Presentar el proyecto como un caso de estudio profesional.

### Actividades

* Organización del repositorio GitHub.
* Elaboración del README.
* Diagramas de arquitectura.
* Manual técnico.
* Manual funcional.
* Capturas de dashboards.
* Evidencias del pipeline ETL.

### Entregables

* Repositorio GitHub.
* Documentación completa.
* Portafolio listo para presentación.

---

# 6. Dependencias

| Fase                      | Depende de                 |
| ------------------------- | -------------------------- |
| Data Understanding        | Business Understanding     |
| Data Preparation          | Data Understanding         |
| Data Warehouse Design     | Data Preparation           |
| ETL Development           | Data Warehouse Design      |
| Analytics & BI            | ETL Development            |
| Testing & Validation      | Analytics & BI             |
| Deployment                | Testing & Validation       |
| Documentation & Portfolio | Todas las fases anteriores |

---

# 7. Riesgos del Proyecto

| Riesgo                          | Impacto | Mitigación                                                           |
| ------------------------------- | ------- | -------------------------------------------------------------------- |
| Cambios en el modelo OLTP       | Alto    | Versionar el Source-to-Target Mapping y mantener el ETL desacoplado. |
| Datos de baja calidad           | Alto    | Implementar validaciones automáticas y reportes de calidad.          |
| Cambios en los KPIs             | Medio   | Mantener actualizado el KPI Catalog y el Business Rules Catalog.     |
| Incremento del volumen de datos | Medio   | Diseñar un Data Warehouse escalable y optimizar consultas.           |
| Retrasos en el desarrollo       | Medio   | Implementar entregas incrementales y revisiones periódicas.          |

---

# 8. Criterios de Éxito

El proyecto se considerará exitoso cuando:

* El pipeline ETL procese correctamente los datos del sistema operacional.
* El Data Warehouse sea la única fuente oficial para el análisis.
* Todos los KPIs definidos se calculen automáticamente.
* El Employment Score sea reproducible y trazable.
* Los dashboards respondan a las necesidades de los stakeholders.
* La documentación técnica y funcional esté completa.
* El repositorio GitHub pueda ser utilizado como proyecto de referencia profesional.

---

# 9. Próximos Pasos

Con la finalización de la Fase 1, el proyecto está preparado para iniciar la **Fase 2 – Data Understanding**, donde se analizarán en detalle las fuentes de datos.

Las primeras actividades serán:

1. Elaborar el **Data Source Catalog**.
2. Realizar el **Data Profiling** de todas las tablas.
3. Construir el **Data Dictionary**.
4. Evaluar la calidad de los datos.
5. Diseñar el **Source-to-Target Mapping** inicial.

---

# 10. Conclusiones

El **Project Roadmap** establece una estrategia clara para transformar una base de datos operacional en una plataforma analítica moderna mediante procesos ETL, un Enterprise Data Warehouse, Data Marts especializados y dashboards interactivos.

La planificación por fases reduce riesgos, facilita el control del proyecto y garantiza la trazabilidad entre los objetivos de negocio, los requerimientos funcionales, la arquitectura de datos y la implementación técnica.

Con este documento concluye formalmente la **Fase 1 – Business Understanding**. La organización dispone ahora de una base documental sólida para iniciar la **Fase 2 – Data Understanding**, donde comenzará el análisis detallado de las fuentes de datos y el diseño técnico de la solución.
